"""Download the public ERCOT source files this project is built on.

Everything comes from www.ercot.com (no API key needed).  Files land in
data/raw/ and are never modified; ingest.py reads them in place.

Run:  python -m headroom.fetch
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0 (research; headroom-model)"}

# Hourly native load by weather zone ("Hourly Load Data Archives").
LOAD = {
    2015: "2016/01/07/native_load_2015.xls",
    2016: "2017/01/10/native_Load_2016.zip",
    2017: "2018/01/09/native_load_2017.zip",
    2018: "2019/01/07/native_load_2018.zip",
    2019: "2020/01/09/Native_Load_2019.zip",
    2020: "2021/01/12/Native_Load_2020.zip",
    2021: "2021/11/12/Native_Load_2021.zip",
    2022: "2022/02/08/Native_Load_2022.zip",
    2023: "2023/02/09/Native_Load_2023.zip",
    2024: "2024/02/06/Native_Load_2024.zip",
    2025: "2025/02/11/Native_Load_2025.zip",
    2026: "2026/02/10/Native_Load_2026.zip",
}

# 15-minute generation by fuel ("Fuel Mix Report").
FUEL = {
    "fuel_prev.zip": "2021/03/10/FuelMixReport_PreviousYears.zip",  # 2007-2024
    "fuel_2025.xlsx": "2025/02/07/IntGenbyFuel2025.xlsx",
    "fuel_2026.xlsx": "2026/02/09/IntGenbyFuel2026.xlsx",
}

# MIS report type ids (document lists are discovered at run time).
REPORT_TYPES = {
    "ordc": 13231,  # Historical RT ORDC & reliability deployment price adders and reserves
    "dam": 13060,   # Historical DAM load zone and hub prices
    "rtm": 13061,   # Historical RTM load zone and hub prices
}


def _get(url: str, dest: Path, tries: int = 5) -> None:
    """Fetch url to dest, retrying when the CDN hands back its bot-check page."""
    if dest.exists() and dest.stat().st_size > 10_000:
        return
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            if len(data) > 10_000 and not data.lstrip().startswith(b"<html"):
                dest.write_bytes(data)
                print(f"  {dest.name:28s} {len(data)/1e6:6.1f} MB")
                return
        except Exception as e:  # noqa: BLE001 - retry on anything
            print(f"  retry {dest.name}: {e}", file=sys.stderr)
        time.sleep(3 + 4 * attempt)
    raise RuntimeError(f"could not download {url}")


def _doclist(report_type: int) -> list[dict]:
    url = f"https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId={report_type}"
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r:
        docs = json.load(r)["ListDocsByRptTypeRes"]["DocumentList"]
    return [d["Document"] for d in docs]


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    base = "https://www.ercot.com/files/docs/"
    print("load")
    for year, path in LOAD.items():
        _get(base + path, RAW / f"load_{year}{Path(path).suffix}")
        time.sleep(1)
    print("fuel mix")
    for name, path in FUEL.items():
        _get(base + path, RAW / name)
        time.sleep(1)
    for key, rtid in REPORT_TYPES.items():
        print(key)
        for d in _doclist(rtid):
            name = d["FriendlyName"]
            year = name[-4:]
            if not year.isdigit() or int(year) < 2015:
                continue
            # 2025 has two reserve files: ORDC era (Jan-Dec 4) and RTC+B era (Dec 5 on).
            suffix = "b" if (key == "ordc" and name.startswith("HIST_RT_SCED") and year == "2025") else ""
            url = f"https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={d['DocID']}"
            _get(url, RAW / f"{key}_{year}{suffix}.zip")
            time.sleep(1)


if __name__ == "__main__":
    main()
