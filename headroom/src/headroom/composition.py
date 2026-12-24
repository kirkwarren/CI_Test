"""What ERCOT's on-line reserves are made of, from the 60-Day SCED Disclosure.

The reserve workbooks give one total.  The unit-level disclosure (published 60
days after each operating day, available from late January 2024) lets us split
on-line headroom into batteries, thermal plants and curtailed wind and solar.

Each day's archive is ~10-15 MB; this module downloads one, reduces it to a
few numbers per dispatch run, caches that, and discards the archive.

Run:  python -m headroom.composition            (resumable; ~7 GB of downloads in total)
"""
from __future__ import annotations

import datetime as dt
import io
import json
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "processed" / "cache" / "composition"
UNITS = ROOT / "data" / "processed" / "cache" / "battery_units"   # one row per battery per quarter hour
OUT = ROOT / "data" / "processed" / "composition.parquet"
UA = {"User-Agent": "Mozilla/5.0 (research; headroom-model)"}
REPORT_TYPE = 13052
RTC_START = dt.date(2025, 12, 5)  # real-time co-optimization went live; file layout changes

# Statuses that count as on line and dispatchable.  The unit sum runs a median 1.0 GW
# below RTOLHSL over the whole period (2 GW early 2024, 0.4 GW in the tightest runs);
# base points match.  Excluded: ONTEST, ONRUC, STARTUP, SHUTDOWN, EMR.
ONLINE = {"ON", "ONREG", "ONOS", "ONOSREG", "ONFFRRRS", "ONEMR", "ONDSR", "ONDSRREG", "ONHOLD",
          "ONOPTOUT", "ONECRS", "FRRSUP", "ONRR"}
OFFLINE_AVAILABLE = {"OFF", "OFFNS", "OFFQS"}
CLASS = {"PWRSTR": "storage", "NUC": "nuclear", "WIND": "irr", "PVGR": "irr"}  # everything else: thermal
WANT = {"SCED Time Stamp", "Resource Type", "HSL", "LSL", "Base Point", "Telemetered Net Output",
        "Telemetered Resource Status", "Ancillary Service REGUP", "Ancillary Service RRS",
        "Ancillary Service RRSFFR", "Ancillary Service NSRS", "Ancillary Service ECRS"}


# ---- layout from December 5, 2025 (real-time co-optimization) -------------------
# Batteries move to their own file with state of charge; ancillary services are
# awarded every dispatch run instead of carried as a standing responsibility.
RTC_ONLINE = {"ON", "ONOS", "ONEMR", "ONHOLD"}
UP_AWARDS = ["AS Awards REGUP", "AS Awards RRSPFR", "AS Awards RRSFFR", "AS Awards RRSUFR",
             "AS Awards ECRS", "AS Awards NSPIN"]
RTC_BASE = ["SCED Time Stamp", "Resource Type", "HSL", "LSL", "Base Point", "Telemetered Net Output",
            "Telemetered Resource Status"]


def _read(zf: zipfile.ZipFile, part: str, want: list[str]) -> pd.DataFrame:
    name = next(n for n in zf.namelist() if part in n)
    cols = pd.read_csv(zf.open(name), nrows=0).columns
    d = pd.read_csv(zf.open(name), usecols=[c for c in cols if c.strip() in want], low_memory=False)
    d.columns = [c.strip() for c in d.columns]
    d["ts"] = pd.to_datetime(d["SCED Time Stamp"], format="%m/%d/%Y %H:%M:%S")
    d["status"] = d["Telemetered Resource Status"].astype(str).str.strip()
    num = [c for c in d.columns if c not in ("SCED Time Stamp", "Resource Type", "Telemetered Resource Status", "ts", "status")]
    d[num] = d[num].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    d["as_up"] = d[[c for c in UP_AWARDS if c in d.columns]].sum(axis=1)
    for c in want:   # columns ERCOT added later (state of charge) are simply missing early on
        if c not in d.columns:
            d[c] = np.nan
    return d


def reduce_day_rtc(zf: zipfile.ZipFile) -> pd.DataFrame:
    """Same outputs as the earlier layout, plus battery energy and interruptible-load awards."""
    g = _read(zf, "SCED_Gen_Resource_Data", RTC_BASE + UP_AWARDS)
    g["cls"] = g["Resource Type"].map(CLASS).fillna("thermal")
    g["head"] = (g["HSL"] - g["Base Point"]).clip(lower=0)
    g["free"] = (g["HSL"] - g["Base Point"] - g["as_up"]).clip(lower=0)
    on = g[g["status"].isin(RTC_ONLINE)]
    agg = dict(hsl=("HSL", "sum"), bp=("Base Point", "sum"), head=("head", "sum"),
               out=("Telemetered Net Output", "sum"), as_up=("as_up", "sum"), free=("free", "sum"), n=("HSL", "size"))
    wide = on.groupby(["ts", "cls"]).agg(**agg).unstack("cls")
    wide.columns = [f"{cls}_{k}" for k, cls in wide.columns]
    th = g[g["cls"] == "thermal"]
    avail = th[th["status"].isin(OFFLINE_AVAILABLE)].groupby("ts").agg(
        thermal_off_hsl=("HSL", "sum"), thermal_off_free=("free", "sum"))
    qs = th[th["status"] == "OFFQS"].groupby("ts")["HSL"].sum().rename("thermal_offqs_hsl")
    outage = th[th["status"] == "OUT"].groupby("ts")["HSL"].sum().rename("thermal_outage_hsl")

    # batteries: discharge-side headroom only, so the figures line up with the
    # earlier layout, where charging was a separate load resource
    e = _read(zf, "ESR_Data_in_SCED", RTC_BASE + UP_AWARDS + ["State of Charge", "Minimum SOC", "Maximum SOC"])
    e = e[e["status"].isin(RTC_ONLINE)].copy()
    e["discharge"] = e["Base Point"].clip(lower=0)
    e["head"] = (e["HSL"] - e["discharge"]).clip(lower=0)
    e["free"] = (e["HSL"] - e["discharge"] - e["as_up"]).clip(lower=0)
    e["stored"] = (e["State of Charge"] - e["Minimum SOC"]).clip(lower=0)   # NaN before SOC was published
    st = e.groupby("ts").agg(storage_hsl=("HSL", "sum"), storage_bp=("discharge", "sum"), storage_head=("head", "sum"),
                             storage_out=("Telemetered Net Output", "sum"), storage_as_up=("as_up", "sum"),
                             storage_free=("free", "sum"), storage_n=("HSL", "size"),
                             storage_stored_mwh=("stored", lambda x: x.sum(min_count=1)),
                             storage_max_mwh=("Maximum SOC", lambda x: x.sum(min_count=1)),
                             storage_charging=("Base Point", lambda x: float((-x.clip(upper=0)).sum())))

    lr = _read(zf, "Load_Resource_Data_in_SCED", ["SCED Time Stamp", "Telemetered Resource Status"] + UP_AWARDS)
    load = lr.groupby("ts")["as_up"].sum().rename("load_as_up")
    out = wide.join([avail, qs, outage, st, load], how="left")
    energy = ["storage_stored_mwh", "storage_max_mwh"]
    out[[c for c in out.columns if c not in energy]] = out[[c for c in out.columns if c not in energy]].fillna(0.0)
    return out.reset_index()


def battery_units(zf: zipfile.ZipFile) -> pd.DataFrame:
    """Per-battery state once per quarter hour (first dispatch run in it), all statuses kept."""
    name = next(n for n in zf.namelist() if "ESR_Data_in_SCED" in n)
    names = pd.read_csv(zf.open(name), usecols=["Resource Name"])["Resource Name"]
    e = _read(zf, "ESR_Data_in_SCED", RTC_BASE + UP_AWARDS + ["State of Charge", "Minimum SOC", "Maximum SOC"])
    e["unit"] = names.values
    runs = pd.Series(np.sort(e["ts"].unique()))
    keep = runs[~runs.dt.floor("15min").duplicated()]
    e = e[e["ts"].isin(keep)]
    out = pd.DataFrame({
        "ts": e["ts"], "unit": e["unit"].astype("category"), "status": e["status"].astype("category"),
        "hsl": e["HSL"], "bp": e["Base Point"], "out": e["Telemetered Net Output"], "as_up": e["as_up"],
        "soc": e["State of Charge"], "soc_min": e["Minimum SOC"], "soc_max": e["Maximum SOC"],
    })
    num = ["hsl", "bp", "out", "as_up", "soc", "soc_min", "soc_max"]
    out[num] = out[num].astype("float32")
    return out.reset_index(drop=True)


def reduce_day(zip_bytes: bytes) -> pd.DataFrame:
    """One row per SCED run: headroom, output and capability by resource class."""
    zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    if any("ESR_Data_in_SCED" in n for n in zf.namelist()):
        return reduce_day_rtc(zf)
    name = next(n for n in zf.namelist() if "SCED_Gen_Resource_Data" in n)
    cols = pd.read_csv(zf.open(name), nrows=0).columns
    d = pd.read_csv(zf.open(name), usecols=[c for c in cols if c.strip() in WANT], low_memory=False)
    d.columns = [c.strip() for c in d.columns]
    d["ts"] = pd.to_datetime(d["SCED Time Stamp"], format="%m/%d/%Y %H:%M:%S")
    d["cls"] = d["Resource Type"].map(CLASS).fillna("thermal")
    status = d["Telemetered Resource Status"].astype(str).str.strip()
    for c in ("HSL", "LSL", "Base Point", "Telemetered Net Output"):
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0.0)
    as_cols = [c for c in d.columns if c.startswith("Ancillary Service") and "REGDN" not in c]
    d["as_up"] = d[as_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0).sum(axis=1)
    d["head"] = (d["HSL"] - d["Base Point"]).clip(lower=0)
    # headroom the unit has NOT promised to an ancillary service: genuinely spare
    d["free"] = (d["HSL"] - d["Base Point"] - d["as_up"]).clip(lower=0)

    on = d[status.isin(ONLINE)]
    g = on.groupby(["ts", "cls"]).agg(hsl=("HSL", "sum"), bp=("Base Point", "sum"), head=("head", "sum"),
                                      out=("Telemetered Net Output", "sum"), as_up=("as_up", "sum"), free=("free", "sum"),
                                      n=("HSL", "size"))
    wide = g.unstack("cls")
    wide.columns = [f"{cls}_{k}" for k, cls in wide.columns]
    # thermal plant that is not running: available (could be committed for a load
    # that is known in advance) versus on outage
    th = d[d["cls"] == "thermal"]
    avail = th[status[th.index].isin(OFFLINE_AVAILABLE)].groupby("ts").agg(
        thermal_off_hsl=("HSL", "sum"), thermal_off_free=("free", "sum"))
    out = th[status[th.index].isin({"OUT"})].groupby("ts")["HSL"].sum().rename("thermal_outage_hsl")
    return wide.join(avail, how="left").join(out, how="left").fillna(0.0).reset_index()


def _doclist() -> dict[dt.date, str]:
    """Map operating day -> document id (archives are published 60 days after the day)."""
    url = f"https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={REPORT_TYPE}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        docs = json.load(r)["ListDocsByRptTypeRes"]["DocumentList"]
    out = {}
    for x in docs:
        x = x["Document"]
        out[dt.date.fromisoformat(x["PublishDate"][:10]) - dt.timedelta(days=60)] = x["DocID"]
    return out


def _fetch(doc_id: str, tries: int = 6) -> bytes:
    url = f"https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={doc_id}"
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                data = r.read()
            if data[:2] == b"PK":
                return data
        except Exception as e:  # noqa: BLE001
            print(f"  retry {doc_id}: {e}", file=sys.stderr)
        time.sleep(5 + 10 * attempt)
    raise RuntimeError(f"could not download {doc_id}")


def _needed(day: dt.date) -> bool:
    if not (CACHE / f"{day}.parquet").exists():
        return True
    return day >= RTC_START and not (UNITS / f"{day}.parquet").exists()


def _one(day: dt.date, doc_id: str) -> str:
    data = _fetch(doc_id)
    msg = []
    path = CACHE / f"{day}.parquet"
    if not path.exists():
        df = reduce_day(data)
        # the archive's operating day is authoritative; keep only its rows
        df = df[df["ts"].dt.date == day] if (df["ts"].dt.date == day).any() else df
        df.to_parquet(path, index=False)
        msg.append(f"{len(df)} runs")
    if day >= RTC_START:
        u = battery_units(zipfile.ZipFile(io.BytesIO(data)))
        u.to_parquet(UNITS / f"{day}.parquet", index=False, compression="zstd")
        msg.append(f"{len(u)} battery rows")
    return ", ".join(msg)


def build(workers: int = 3) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    UNITS.mkdir(parents=True, exist_ok=True)
    docs = _doclist()
    todo = sorted((d for d in docs if _needed(d)), reverse=True)   # newest first
    print(f"{len(docs)} days available, {len(todo)} to fetch", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        for k, (day, res) in enumerate(zip(todo, ex.map(lambda d: _safe(d, docs[d]), todo))):
            if k % 25 == 0 or res.startswith("FAILED"):
                print(f"  {day} {res} ({k + 1}/{len(todo)})", flush=True)
    frames = [pd.read_parquet(p) for p in sorted(CACHE.glob("*.parquet"))]
    allc = pd.concat(frames, ignore_index=True).drop_duplicates("ts").sort_values("ts")
    allc.round(1).to_parquet(OUT, index=False, compression="zstd")
    print("composition", allc.shape, allc.ts.min(), allc.ts.max())


def _safe(day: dt.date, doc_id: str) -> str:
    try:
        return _one(day, doc_id)
    except Exception as e:  # noqa: BLE001 - one bad day should not stop the run
        return f"FAILED {e}"


if __name__ == "__main__":
    build()
