"""Download the site-level inputs: node prices and unit-by-unit output.

  DAM disclosure   hourly day-ahead price at every generator and battery node
                   (60-Day DAM Disclosure, report 13051)
  SCED disclosure  output, limit and status of every generator, one dispatch run
                   per quarter hour (60-Day SCED Disclosure, report 13052)

Both are published 60 days after the operating day.  Each archive is reduced and
cached per day, then discarded.  Resumable.

Run:  python -m headroom.sites_fetch
"""
from __future__ import annotations

import datetime as dt
import io
import json
import sys
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np
import pandas as pd

from .composition import ROOT, UA, _fetch

CACHE = ROOT / "data" / "processed" / "cache"
NODES, UNITS = CACHE / "node_prices", CACHE / "gen_units"
LAST = dt.date(2026, 10, 25)
FIRST_PRICE = dt.date(2024, 10, 26)     # two full years, to test whether a site's position repeats
FIRST_UNIT = dt.date(2025, 10, 26)      # the latest full year


def doclist(report: int) -> dict[dt.date, str]:
    url = f"https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={report}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        docs = json.load(r)["ListDocsByRptTypeRes"]["DocumentList"]
    return {dt.date.fromisoformat(d["Document"]["PublishDate"][:10]) - dt.timedelta(days=60): d["Document"]["DocID"] for d in docs}


def reduce_prices(zf: zipfile.ZipFile) -> pd.DataFrame:
    """Hour x settlement point day-ahead price from the generator and battery files."""
    parts = []
    for name in zf.namelist():
        if "DAM_Gen_Resource_Data" in name or "DAM_ESR_Data" in name:
            d = pd.read_csv(zf.open(name), usecols=["Delivery Date", "Hour Ending", "Settlement Point Name", "Energy Settlement Point Price"])
            parts.append(d)
    d = pd.concat(parts)
    d.columns = ["date", "he", "node", "price"]
    d = d.dropna(subset=["node", "price"])
    d["ts"] = pd.to_datetime(d["date"], format="%m/%d/%Y") + pd.to_timedelta(d["he"].astype(int) - 1, unit="h")
    out = d.groupby(["ts", "node"], as_index=False)["price"].mean()
    out["price"] = out["price"].astype("float32")
    out["node"] = out["node"].astype("category")
    return out


def reduce_units(zf: zipfile.ZipFile) -> pd.DataFrame:
    """Per generator, first dispatch run of each quarter hour: limit, base point, output, status."""
    name = next(n for n in zf.namelist() if "SCED_Gen_Resource_Data" in n)
    want = ["SCED Time Stamp", "Resource Name", "Resource Type", "HSL", "Base Point", "Telemetered Net Output", "Telemetered Resource Status"]
    cols = pd.read_csv(zf.open(name), nrows=0).columns
    d = pd.read_csv(zf.open(name), usecols=[c for c in cols if c.strip() in want], low_memory=False)
    d.columns = [c.strip() for c in d.columns]
    stamps = d["SCED Time Stamp"].drop_duplicates()
    ts = pd.to_datetime(stamps, format="%m/%d/%Y %H:%M:%S")
    keep = stamps[~ts.dt.floor("15min").duplicated().values]
    d = d[d["SCED Time Stamp"].isin(keep)]
    out = pd.DataFrame({
        "ts": pd.to_datetime(d["SCED Time Stamp"], format="%m/%d/%Y %H:%M:%S"),
        "unit": d["Resource Name"].astype("category"), "type": d["Resource Type"].astype("category"),
        "status": d["Telemetered Resource Status"].astype(str).str.strip().astype("category"),
        "hsl": pd.to_numeric(d["HSL"], errors="coerce").astype("float32"),
        "bp": pd.to_numeric(d["Base Point"], errors="coerce").astype("float32"),
        "out": pd.to_numeric(d["Telemetered Net Output"], errors="coerce").astype("float32"),
    })
    return out.reset_index(drop=True)


def job(kind: str, day: dt.date, doc: str) -> str:
    folder, fn = (NODES, reduce_prices) if kind == "price" else (UNITS, reduce_units)
    path = folder / f"{day}.parquet"
    try:
        out = fn(zipfile.ZipFile(io.BytesIO(_fetch(doc))))
        tmp = path.with_suffix(".tmp")
        out.to_parquet(tmp, index=False, compression="zstd")
        tmp.rename(path)
        return f"{kind} {day} {len(out)}"
    except Exception as e:  # noqa: BLE001 - report and move on; a rerun retries
        return f"FAILED {kind} {day} {e!r}"


def build(workers: int = 4) -> None:
    for f in (NODES, UNITS):
        f.mkdir(parents=True, exist_ok=True)
    todo = []
    for kind, report, first, folder in (("price", 13051, FIRST_PRICE, NODES), ("unit", 13052, FIRST_UNIT, UNITS)):
        docs = doclist(report)
        todo += [(kind, d, i) for d, i in docs.items() if first <= d <= LAST and not (folder / f"{d}.parquet").exists()]
    # alternate the two kinds, newest first, so partial runs are useful
    todo.sort(key=lambda t: t[1], reverse=True)
    print(len(todo), "archives to fetch", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        futs = [ex.submit(job, *t) for t in todo]
        for k, f in enumerate(as_completed(futs), 1):
            r = f.result()
            if r.startswith("FAILED") or k % 50 == 0:
                print(k, r, flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    build()
