"""Normalize raw ERCOT files into tidy tables.

Outputs (data/processed/):
  hourly.parquet   one row per local hour: load by zone, generation by fuel,
                   operating reserves (mean/min within hour), price adders
  sced.parquet     one row per SCED interval (~5 min) of reserve data
  prices.parquet   hourly day-ahead and real-time prices by hub / load zone

Time convention: `ts` is the naive Central Prevailing Time *hour beginning*.
The repeated fall-back hour is averaged into one row; the skipped spring-forward
hour is simply absent.  That costs one hour a year and keeps every source on
the same key.

Run:  python -m headroom.ingest
"""
from __future__ import annotations

import io
import re
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
YEARS = range(2015, 2027)

ZONES = ["COAST", "EAST", "FWEST", "NORTH", "NCENT", "SOUTH", "SCENT", "WEST"]
ZONE_ALIASES = {"FAR_WEST": "FWEST", "NORTH_C": "NCENT", "SOUTHERN": "SOUTH", "SOUTH_C": "SCENT"}
FUELS = ["Biomass", "Coal", "Gas", "Gas-CC", "Hydro", "Nuclear", "Other", "Solar", "WSL", "Wind"]

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")


def _first_member(path: Path) -> io.BytesIO:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as zf:
            return io.BytesIO(zf.read(zf.namelist()[0]))
    return io.BytesIO(path.read_bytes())


# ---------------------------------------------------------------- load

def parse_hour_ending(col: pd.Series) -> pd.Series:
    """Turn ERCOT 'hour ending' labels into naive local hour-beginning stamps.

    Handles the three layouts ERCOT has used: datetimes with millisecond jitter,
    'MM/DD/YYYY HH:00' strings with hour 24, and the ' DST' suffix on the
    repeated fall-back hour.
    """
    if pd.api.types.is_datetime64_any_dtype(col):
        return col.dt.round("h") - pd.Timedelta(hours=1)
    out = pd.Series(pd.NaT, index=col.index, dtype="datetime64[ns]")
    s = col.astype(str).str.replace(" DST", "", regex=False).str.strip()
    is_label = s.str.match(r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}")
    lab = s[is_label]
    date = pd.to_datetime(lab.str.slice(0, 10), format="%m/%d/%Y")
    hour = lab.str.slice(11, 13).astype(int)
    out[is_label] = date + pd.to_timedelta(hour - 1, unit="h")
    # some files mix in real datetime cells; they are hour-ending stamps too
    rest = pd.to_datetime(col[~is_label], errors="coerce")
    out[~is_label] = rest.dt.round("h") - pd.Timedelta(hours=1)
    return out


def read_load(year: int) -> pd.DataFrame:
    path = next(RAW.glob(f"load_{year}.*"))
    df = pd.read_excel(_first_member(path))
    df = df.rename(columns=ZONE_ALIASES)
    df = df.dropna(subset=[df.columns[0]])
    ts = parse_hour_ending(df.iloc[:, 0])
    out = df[ZONES + ["ERCOT"]].astype(float)
    out.columns = [f"load_{z.lower()}" for z in ZONES] + ["load"]
    out.insert(0, "ts", ts.values)
    out = out.dropna(subset=["ts"])
    return out.groupby("ts", as_index=False).mean()


# ---------------------------------------------------------------- fuel mix

def _interval_hour(label) -> tuple[int, bool] | None:
    """Map a 15-minute interval-ending column label to (hour beginning, is_dst_repeat)."""
    dst = False
    if hasattr(label, "hour") and not isinstance(label, str):
        h, m = label.hour, label.minute
    else:
        s = str(label)
        if s.startswith("DST"):  # 2015-16: DST1..DST4 = repeated 01:15..02:00
            return 1, True
        dst = "DST" in s
        mt = re.match(r"\s*(\d{1,2}):(\d{2})", s)
        if not mt:
            return None
        h, m = int(mt.group(1)), int(mt.group(2))
    # interval ending h:m belongs to the hour beginning at the previous quarter
    minutes = (h * 60 + m - 15) % 1440
    return minutes // 60, dst


def _read_fuel_sheet(df: pd.DataFrame) -> pd.DataFrame:
    df = df.dropna(how="all")
    df = df.rename(columns={c: str(c).strip() for c in df.columns if isinstance(c, str)})
    df = df.rename(columns={"Fuel Type": "Fuel"})
    if df.empty:
        return pd.DataFrame(columns=["ts", "fuel", "mw"])
    if "Date-Fuel" in df.columns:  # 2015-2016 layout
        parts = df["Date-Fuel"].astype(str).str.split("_", n=1, expand=True)
        date = pd.to_datetime(parts[0], format="%m/%d/%y", errors="coerce")
        fuel = parts[1]
    else:
        date = pd.to_datetime(df["Date"], errors="coerce")
        fuel = df["Fuel"].astype(str)
    keep = date.notna() & fuel.notna()
    df, date, fuel = df[keep], date[keep], fuel[keep].str.strip()

    hours: dict[int, list] = {}
    dst_cols = []
    for c in df.columns:
        if c in ("Date-Fuel", "Date", "Fuel", "Settlement Type", "Total"):
            continue
        r = _interval_hour(c)
        if r is None:
            continue
        h, dst = r
        (dst_cols if dst else hours.setdefault(h, [])).append(c)

    recs = []
    for h, cols in hours.items():
        vals = df[cols].apply(pd.to_numeric, errors="coerce")
        mwh = vals.sum(axis=1, min_count=1)  # MWh in the hour = average MW
        n = vals.notna().sum(axis=1)
        if h == 1 and dst_cols:  # fold the repeated hour in as an average
            extra = df[dst_cols].apply(pd.to_numeric, errors="coerce")
            has = extra.notna().any(axis=1) & (extra.abs().sum(axis=1) > 0)
            mwh = np.where(has, (mwh + extra.sum(axis=1)) / 2, mwh)
        mw = pd.Series(mwh, index=df.index).where(n > 0) * (4 / n.clip(lower=1))
        recs.append(pd.DataFrame({"ts": date + pd.Timedelta(hours=h), "fuel": fuel, "mw": mw}))
    out = pd.concat(recs).dropna(subset=["mw"])
    return out


def read_fuel(year: int) -> pd.DataFrame:
    if year <= 2024:
        with zipfile.ZipFile(RAW / "fuel_prev.zip") as zf:
            name = next(n for n in zf.namelist() if str(year) in n)
            buf = io.BytesIO(zf.read(name))
    else:
        buf = io.BytesIO((RAW / f"fuel_{year}.xlsx").read_bytes())
    xl = pd.ExcelFile(buf)
    months = [s for s in xl.sheet_names if re.match(r"(?i)^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", s)]
    sheets = [_read_fuel_sheet(xl.parse(s)) for s in months]
    long = pd.concat([s for s in sheets if not s.empty])
    long = long[long.ts.dt.year == year]
    # spring-forward: the 02:00 local hour does not exist; drop zero-filled rows
    wide = long.pivot_table(index="ts", columns="fuel", values="mw", aggfunc="mean")
    wide = wide.reindex(columns=FUELS)
    wide.columns = ["gen_" + c.lower().replace("-", "") for c in FUELS]
    wide = wide[wide.drop(columns=["gen_wsl"]).abs().sum(axis=1) > 0]
    return wide.reset_index()


# ---------------------------------------------------------------- reserves

ORDC_COLS = ["System Lamda", "PRC", "RTOLCAP", "RTOFFCAP", "RTORPA", "RTOFFPA", "RTORDPA",
             "RTOLHSL", "RTBP", "RTCLRCAP", "RTNCLRRRS", "RTDNCLR", "RTDERS", "RTRDPA", "RTOLLSL"]


def read_ordc(name: str) -> pd.DataFrame:
    """Read one yearly reserve workbook into SCED-interval rows."""
    xl = pd.ExcelFile(_first_member(RAW / name))
    frames = []
    for sheet in xl.sheet_names:
        raw = xl.parse(sheet, header=None)
        def is_header(r):
            cells = r.astype(str)
            return cells.str.contains("SCED Timestamp").any() and cells.str.contains("System Lam").any()
        head = raw.head(40)
        hdr = head.index[head.apply(is_header, axis=1)]
        if len(hdr) == 0:
            continue
        cols = [str(c).strip() for c in raw.loc[hdr[0]]]
        body = raw.loc[hdr[0] + 1:].copy()
        body.columns = cols
        body["sced_ts"] = pd.to_datetime(body["SCED Timestamp"], errors="coerce")
        body = body.dropna(subset=["sced_ts"])
        keep = {c: pd.to_numeric(body[c], errors="coerce") for c in ORDC_COLS if c in body.columns}
        f = pd.DataFrame(keep)
        f.insert(0, "sced_ts", body["sced_ts"].values)
        frames.append(f)
    out = pd.concat(frames, ignore_index=True)
    out = out.rename(columns={"System Lamda": "lambda"})
    out.columns = [c.lower() for c in out.columns]
    return out.sort_values("sced_ts").reset_index(drop=True)


def clean_sced(sced: pd.DataFrame, window: int = 9, drop_mw: float = 4000.0) -> pd.DataFrame:
    """Blank out telemetry glitches in the reserve columns.

    The source has a handful of intervals where a reserve value is zero, wildly
    negative, or collapses for one or two SCED runs and snaps straight back
    (e.g. 2025-06-30 15:40, when online reserves read 1,719 MW between two
    readings above 16,000).  A value is treated as a glitch when it is not
    positive-and-plausible, or sits more than `drop_mw` below the rolling median
    of its neighbours, or when on-line capability in the same snapshot drops by
    more than twice that.  Sustained scarcity is never removed: a real event
    moves the median with it.
    """
    out = sced.copy()
    if "rtolhsl" in out:
        # a snapshot in which on-line capability itself collapses (2016-07-07 11:42:
        # 43.8 GW between readings of 59 GW) is a bad snapshot, whatever PRC says
        hsl = out["rtolhsl"]
        bad_snap = hsl < hsl.rolling(window, center=True, min_periods=3).median() - 2 * drop_mw
        for c in ("prc", "rtolcap", "rtoffcap"):
            if c in out:
                out.loc[bad_snap, c] = np.nan
    for c in ["prc", "rtolcap"]:
        if c not in out:
            continue
        x = out[c]
        med = x.rolling(window, center=True, min_periods=3).median()
        bad = (x <= 0) | (x > 150_000) | (x < med - drop_mw)
        out.loc[bad, c] = np.nan
    if "rtoffcap" in out:
        # offline capacity is tied to the same snapshot as online capacity
        out.loc[out["rtolcap"].isna() | (out["rtoffcap"] < 0), "rtoffcap"] = np.nan
    return out


def hourly_reserves(sced: pd.DataFrame) -> pd.DataFrame:
    g = sced.assign(ts=sced.sced_ts.dt.floor("h")).groupby("ts")
    out = pd.DataFrame({
        "n_sced": g.size(),
        "lambda": g["lambda"].mean(),
        "lambda_max": g["lambda"].max(),
    })
    for c in ["prc", "rtolcap", "rtoffcap", "rtolhsl", "rtbp", "rtollsl"]:
        if c in sced:
            out[c] = g[c].mean()
            out[c + "_min"] = g[c].min()
    for c in ["rtorpa", "rtoffpa", "rtordpa", "rtrdpa", "rtdnclr", "rtders", "rtclrcap", "rtnclrrrs"]:
        if c in sced:
            out[c] = g[c].mean()
    if "rtolcap" in sced and "rtoffcap" in sced:
        tot = (sced.rtolcap + sced.rtoffcap).groupby(sced.sced_ts.dt.floor("h"))
        out["rtotcap"] = tot.mean()
        out["rtotcap_min"] = tot.min()
    return out.reset_index()


# ---------------------------------------------------------------- prices

def read_prices(kind: str, year: int) -> pd.DataFrame:
    """Hourly average price by settlement point (hubs and load zones)."""
    xl = pd.ExcelFile(_first_member(RAW / f"{kind}_{year}.zip"))
    frames = []
    for sheet in xl.sheet_names:
        df = xl.parse(sheet)
        if "Settlement Point Price" not in df.columns:
            continue
        date = pd.to_datetime(df["Delivery Date"], errors="coerce")
        if kind == "dam":
            hour = df["Hour Ending"].astype(str).str.slice(0, 2).astype(int)
            point = df["Settlement Point"]
        else:
            hour = pd.to_numeric(df["Delivery Hour"], errors="coerce")
            point = df["Settlement Point Name"]
        frames.append(pd.DataFrame({
            "ts": date + pd.to_timedelta(hour - 1, unit="h"),
            "point": point.astype(str),
            "price": pd.to_numeric(df["Settlement Point Price"], errors="coerce"),
        }))
    long = pd.concat(frames).dropna()
    wide = long.pivot_table(index="ts", columns="point", values="price", aggfunc="mean")
    wide.columns = [f"{kind}_{c.lower()}" for c in wide.columns]
    return wide.reset_index()


# ---------------------------------------------------------------- driver

def _cached(kind: str, key, fn, *args) -> pd.DataFrame:
    """Parse once; raw spreadsheets are slow to read."""
    cache = OUT / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"{kind}_{key}.parquet"
    if path.exists():
        return pd.read_parquet(path)
    df = fn(*args)
    df.to_parquet(path, index=False)
    return df


def _compact(df: pd.DataFrame) -> pd.DataFrame:
    """Round to 0.01 and store as float32 so the committed files stay small."""
    return df.round(2).astype("float32")


def _ordc_files() -> list[str]:
    return sorted(p.name for p in RAW.glob("ordc_*.zip"))


def build(workers: int = 4) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as ex:
        f_ordc = [ex.submit(_cached, "sced", n[5:-4], read_ordc, n) for n in _ordc_files()]
        f_load = [ex.submit(_cached, "load", y, read_load, y) for y in YEARS]
        f_fuel = [ex.submit(_cached, "fuel", y, read_fuel, y) for y in YEARS]
        f_dam = [ex.submit(_cached, "dam", y, read_prices, "dam", y) for y in YEARS]
        f_rtm = [ex.submit(_cached, "rtm", y, read_prices, "rtm", y) for y in YEARS]
        load = pd.concat([f.result() for f in f_load]).drop_duplicates("ts").set_index("ts").sort_index()
        print("load", load.shape)
        fuel = pd.concat([f.result() for f in f_fuel]).drop_duplicates("ts").set_index("ts").sort_index()
        print("fuel", fuel.shape)
        dam = pd.concat([f.result() for f in f_dam]).groupby("ts").mean()
        rtm = pd.concat([f.result() for f in f_rtm]).groupby("ts").mean()
        print("prices", dam.shape, rtm.shape)
        sced = pd.concat([f.result() for f in f_ordc], ignore_index=True)
        sced = sced.drop_duplicates("sced_ts").sort_values("sced_ts").reset_index(drop=True)
        print("sced", sced.shape)

    sced.to_parquet(OUT / "sced.parquet", index=False, compression="zstd")
    prices = dam.join(rtm, how="outer").sort_index()
    _compact(prices).reset_index().to_parquet(OUT / "prices.parquet", index=False, compression="zstd")

    res = hourly_reserves(clean_sced(sced)).set_index("ts")
    hourly = load.join(fuel, how="left").join(res, how="left")
    hourly["gen_wsl"] = hourly["gen_wsl"].fillna(0.0)
    _compact(hourly).reset_index().to_parquet(OUT / "hourly.parquet", index=False, compression="zstd")
    print("hourly", hourly.shape, hourly.index.min(), hourly.index.max())


if __name__ == "__main__":
    build()
