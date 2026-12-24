"""Build data/reference/: which county and load zone each price node and generator is in.

Sources (ercot.com): Settlement Points List and Electrical Buses Mapping (report
10008), and the unit tables with counties in the December 2026 generation
forecast and the January 2027 MORA.  Units are matched to counties by substation
because ERCOT renamed battery units in December 2025.

Run:  python -m headroom.sites_reference
"""
from __future__ import annotations

import io
import json
import time
import urllib.request
import zipfile

import pandas as pd

from .composition import ROOT, UA

REF = ROOT / "data" / "reference"
UNIT_TABLES = (
    ("https://www.ercot.com/files/MarketNotice/2026/12/375241/Generation_Resource_Forecast_December2026.xlsx", "Unit Details", 2),
    ("https://www.ercot.com/files/docs/2026/11/06/MORA_January_2027.xlsx", "Resource Details", 1),
)


def _open(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


def _first_zip(ids: list[str]) -> zipfile.ZipFile:
    """Newest listing that downloads; ERCOT sometimes answers with an error page instead of the file."""
    for doc in ids:
        for wait in (0, 3, 8):
            time.sleep(wait)
            raw = _open(f"https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId={doc}")
            if raw[:2] == b"PK":
                print("node listing", doc)
                return zipfile.ZipFile(io.BytesIO(raw))
    raise RuntimeError("no settlement point listing could be downloaded")


def substation_of(code: str, substations: set[str]) -> str | None:
    """Longest leading part of a unit code that is a known substation (names contain underscores)."""
    parts = code.split("_")
    for k in range(len(parts) - 1, 0, -1):
        s = "_".join(parts[:k])
        if s in substations:
            return s
    return None


def build() -> None:
    REF.mkdir(parents=True, exist_ok=True)
    docs = json.loads(_open("https://www.ercot.com/misapp/servlets/IceDocListJsonWS?reportTypeId=10008"))
    z = _first_zip([d["Document"]["DocID"] for d in docs["ListDocsByRptTypeRes"]["DocumentList"]])
    table = lambda k: pd.read_csv(z.open(next(n for n in z.namelist() if k in n)))
    points, r2u = table("Settlement_Points"), table("Resource_Node_to_Unit")
    subs = set(points["SUBSTATION"].dropna()) | set(r2u["UNIT_SUBSTATION"].dropna())

    units = []
    for url, sheet, header in UNIT_TABLES:
        d = pd.read_excel(io.BytesIO(_open(url)), sheet_name=sheet, header=header)
        d.columns = [" ".join(str(c).split()).upper() for c in d.columns]
        code = next(c for c in d.columns if c.startswith("UNIT CODE"))
        units.append(d.rename(columns={code: "code"})[["code", "COUNTY"]].dropna())
    u = pd.concat(units)
    u["county"] = u["COUNTY"].astype(str).str.split("&").str[0].str.strip().str.title()   # one plant spans two counties
    u["sub"] = u["code"].astype(str).str.strip().map(lambda c: substation_of(c, subs))
    mode = lambda x: x.mode().iloc[0]
    s2c = u.dropna(subset=["sub"]).groupby("sub")["county"].agg(mode)

    n = points.dropna(subset=["RESOURCE_NODE"]).groupby("RESOURCE_NODE").agg(
        zone=("SETTLEMENT_LOAD_ZONE", mode), connects_at=("SUBSTATION", "first"), kv=("VOLTAGE_LEVEL", "max"))
    n = n.join(r2u.groupby("RESOURCE_NODE")["UNIT_SUBSTATION"].agg(mode).rename("unit_sub"), how="outer")
    n["county"] = n["unit_sub"].map(s2c).fillna(n["connects_at"].map(s2c))
    # a plant with no county of its own shares one with others that connect at the same substation
    n["county"] = n["county"].fillna(n["connects_at"].map(n.dropna(subset=["county"]).groupby("connects_at")["county"].agg(mode)))
    s2z = points.groupby("SUBSTATION")["SETTLEMENT_LOAD_ZONE"].agg(mode)
    n["zone"] = n["zone"].fillna(n["unit_sub"].map(s2z)).str.replace("LZ_", "", regex=False).str.title()
    # combined-cycle plants are priced at logical nodes (e.g. BASTEN_CC1) that the unit
    # table does not list; their names start with the substation
    logical = table("CCP_Resource").iloc[:, 1].dropna().unique()
    for node in logical:
        if node not in n.index or pd.isna(n.at[node, "county"]):
            sub = substation_of(node, subs)
            if sub:
                n.loc[node, ["unit_sub", "county", "zone"]] = [sub, s2c.get(sub), str(s2z.get(sub, "")).replace("LZ_", "").title() or None]
    # Horse Hollow's private line carries Taylor County wind to a substation in Kendall
    # County.  The price is the price at the far end.
    n.loc["HHGT_KENDAL", "county"] = "Kendall"
    n.index.name = "node"
    n.reset_index().to_csv(REF / "nodes.csv", index=False)

    # generator unit -> county, for locating curtailed wind and solar
    r2u["unit"] = r2u["UNIT_SUBSTATION"] + "_" + r2u["UNIT_NAME"]
    r = r2u.merge(n.reset_index()[["node", "county", "zone"]], left_on="RESOURCE_NODE", right_on="node", how="left")
    r["county"] = r["UNIT_SUBSTATION"].map(s2c).fillna(r["county"])
    r[["unit", "node", "county", "zone"]].drop_duplicates("unit").to_csv(REF / "units.csv", index=False)
    # substation -> zone and county, to place units the table above names differently
    sub = pd.DataFrame({"zone": s2z.str.replace("LZ_", "", regex=False).str.title(), "county": s2c}).rename_axis("substation")
    own = n.dropna(subset=["unit_sub"]).groupby("unit_sub")["zone"].agg(lambda x: x.mode().iloc[0] if x.notna().any() else None)
    sub["zone"] = sub["zone"].fillna(own)
    sub.reset_index().to_csv(REF / "substations.csv", index=False)
    print(len(n), "nodes,", int(n["county"].notna().sum()), "with a county,", n["county"].nunique(), "counties;", len(r), "units")


def locate_units(names: pd.Index) -> pd.DataFrame:
    """Zone and county for generator names as the dispatch files write them."""
    units = pd.read_csv(REF / "units.csv").set_index("unit")
    subs = pd.read_csv(REF / "substations.csv").set_index("substation")
    known = set(subs.index)
    rows = {}
    for u in names:
        zone, county = (units.at[u, "zone"], units.at[u, "county"]) if u in units.index else (None, None)
        s = substation_of(u, known)
        if s:
            zone = zone if isinstance(zone, str) else subs.at[s, "zone"]
            county = county if isinstance(county, str) else subs.at[s, "county"]
        rows[u] = {"zone": zone if isinstance(zone, str) else "Unknown", "county": county if isinstance(county, str) else "Unknown"}
    return pd.DataFrame.from_dict(rows, orient="index", columns=["zone", "county"])


if __name__ == "__main__":
    build()
