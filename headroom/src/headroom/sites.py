"""Site-level view: what each location's own price says about adding load there.

ERCOT prices energy separately at every generator and battery.  When a line into
an area is full, prices inside it rise; when a line out is full, they fall.  A
site's price minus the hub average, in the hours the whole grid was tight, is
therefore a sign of which side of the constraints it sits on.

Two years are used so the sign can be tested: a site only counts as relieved or
squeezed if it was on the same side in both.  Curtailed wind and solar (output
limit minus dispatch) shows where power was physically available and unused.

What this cannot do: price is the value of the NEXT megawatt.  A large load
moves it.  Nothing here says a site can connect.

Run:  python -m headroom.sites      (after sites_fetch and sites_reference)
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import analysis as A
from .composition import ROOT
from .composition import UNITS as BATTERIES
from .sites_fetch import NODES, UNITS
from .sites_reference import REF, locate_units

OUT = ROOT / "results" / "sites.json"
PROC = ROOT / "data" / "processed"
YEARS = {"y1": ("2024-10-26", "2025-10-25 23:00"), "y2": ("2025-10-26", "2026-10-25 23:00")}
NOISE = 5.0          # $/MWh from the hub that counts as being on one side of a constraint
CUT_OFF = 25.0       # $/MWh above the hub that counts as cut off from cheaper power


# ---------------------------------------------------------------- inputs

def node_prices() -> pd.DataFrame:
    """Hour x node day-ahead price table."""
    path = PROC / "node_prices.parquet"
    files = sorted(NODES.glob("*.parquet"))
    if path.exists() and path.stat().st_mtime > max(f.stat().st_mtime for f in files):
        return pd.read_parquet(path)
    parts = [pd.read_parquet(f).astype({"node": str}) for f in files]
    w = pd.concat(parts).pivot_table(index="ts", columns="node", values="price", aggfunc="mean").astype("float32").round(2)
    w.to_parquet(path, compression="zstd")
    return w


def hub_price(index: pd.DatetimeIndex) -> pd.Series:
    p = pd.read_parquet(PROC / "prices.parquet").set_index("ts")
    return p["dam_hb_hubavg"].reindex(index)


def tight_hours(h: pd.DataFrame, a: str, b: str, n: int = 100) -> pd.DatetimeIndex:
    return h.loc[a:b, "q_total"].dropna().nsmallest(n).index


def realtime_zones(tight: pd.DatetimeIndex) -> dict:
    """Load-zone price minus hub average in real time: what loads paid, not what generators were offered a day ahead."""
    p = pd.read_parquet(PROC / "prices.parquet").set_index("ts").reindex(tight)
    out = {}
    for z in ("West", "South", "North", "Houston"):
        row = {}
        for k in ("dam", "rtm"):
            d = (p[f"{k}_lz_{z.lower()}"] - p[f"{k}_hb_hubavg"]).dropna()
            row[k] = {"n": int(len(d)), "dearer": int((d > NOISE).sum()), "cheaper": int((d < -NOISE).sum()),
                      "median": round(float(d.median()), 1), "mean": round(float(d.mean()), 1)}
        out[z] = row
    return out


def curtailed_by_county() -> pd.DataFrame:
    """Hour x county: average MW of wind and solar held below what it could produce."""
    path = PROC / "curtailed_by_county.parquet"
    files = sorted(UNITS.glob("*.parquet"))
    if path.exists() and path.stat().st_mtime > max(f.stat().st_mtime for f in files):
        return pd.read_parquet(path)
    parts, county = [], pd.Series(dtype=object)
    for f in files:
        u = pd.read_parquet(f)
        new = pd.Index(u["unit"].astype(str).unique()).difference(county.index)
        if len(new):
            county = pd.concat([county, locate_units(new)["county"]])
        u = u[u["type"].isin(["WIND", "PVGR"]) & u["status"].isin(["ON", "ONOS"])]
        # dispatch at the limit is not curtailment; ignore gaps under 1 MW as rounding
        gap = (u["hsl"] - u["bp"]).clip(lower=0)
        c = pd.DataFrame({"q": u["ts"].dt.floor("15min"), "county": u["unit"].astype(str).map(county).values,
                          "gap": gap.where(gap >= 1, 0.0), "hsl": u["hsl"]})
        q = c.groupby(["q", "county"])["gap"].sum().unstack(fill_value=0.0)
        parts.append(q.groupby(q.index.floor("h")).mean())
    w = pd.concat(parts).fillna(0.0).astype("float32").round(1)
    w.index.name = "ts"
    w.to_parquet(path, compression="zstd")
    return w


def collapse_plants(P: pd.DataFrame, nodes: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """One column per plant.  A plant with several units has several nodes at the same place."""
    site = pd.Series(P.columns, index=P.columns).map(nodes["unit_sub"])
    site = site.fillna(pd.Series(P.columns, index=P.columns))
    out = P.T.groupby(site.values).mean().T
    n = nodes.reindex(P.columns).assign(site=site.values, node=P.columns)
    first = lambda x: x.dropna().iloc[0] if x.notna().any() else None
    info = n.groupby("site").agg(zone=("zone", first), county=("county", first), kv=("kv", "max"), nodes=("node", list))
    return out, info


# ---------------------------------------------------------------- per site

def node_year(P: pd.DataFrame, hub: pd.Series, tight: pd.DatetimeIndex) -> pd.DataFrame:
    """One year, one row per site."""
    basis = P.sub(hub, axis=0)
    t = basis.reindex(tight)
    have = P.notna().mean()
    d = pd.DataFrame({
        "coverage": have,
        "mean": P.mean(), "basis_all": basis.mean(),
        "tight_median": t.median(), "tight_mean": t.mean(),
        "tight_dearer": (t > NOISE).sum(), "tight_cheaper": (t < -NOISE).sum(), "tight_n": t.notna().sum(),
        "cut_off_hours": (basis > CUT_OFF).sum(), "free_hours": (P <= 0).sum(), "hours": P.notna().sum(),
        "over_100": (P > 100).sum(), "max": P.max(),
    })
    return d[(d["coverage"] > 0.9) & (d["tight_n"] >= 90)]


def side(d: pd.DataFrame) -> pd.Series:
    """+1 squeezed, -1 relieved, 0 neither: on one side of the hub in many more tight hours than the other."""
    lean = (d["tight_dearer"] - d["tight_cheaper"]) / d["tight_n"]
    return pd.Series(np.where(lean > 0.2, 1, np.where(lean < -0.2, -1, 0)), index=d.index)


def persistence_by_zone(a: pd.DataFrame, b: pd.DataFrame, zone: pd.Series) -> dict:
    k = a.index.intersection(b.index)
    z = zone.reindex(k)
    return {g: {x: persistence(a.loc[k[z == g]], b.loc[k[z == g]])[x] for x in ("squeezed_first_year", "relieved_first_year")}
            for g in sorted(z.dropna().unique())}


def independent_patterns(P: pd.DataFrame, hub: pd.Series, tight: pd.DatetimeIndex) -> dict:
    """How many separate price patterns the sites amount to in the tight hours.

    Participation ratio of the correlation matrix's eigenvalues: 1 if every site moves
    together, N if none do.
    """
    b = P.sub(hub, axis=0).reindex(tight).dropna(axis=1)
    b = b.loc[:, b.std() > 0.01]
    ev = np.clip(np.linalg.eigvalsh(np.corrcoef(b.values.T)), 0, None)
    share = np.cumsum(ev[::-1]) / ev.sum()
    return {"sites": int(b.shape[1]), "effective": round(float(ev.sum() ** 2 / (ev ** 2).sum()), 1), "for_90pct": int(np.searchsorted(share, 0.9) + 1)}


def persistence(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Does a site's position in one year predict the next?"""
    k = a.index.intersection(b.index)
    sa, sb = side(a.loc[k]), side(b.loc[k])
    rank = lambda c: float(a.loc[k, c].rank().corr(b.loc[k, c].rank()))
    moved = lambda s: {"n": int((sa == s).sum()), "same": int(((sa == s) & (sb == s)).sum()), "opposite": int(((sa == s) & (sb == -s)).sum())}
    return {"sites": int(len(k)), "rank_corr_tight_median": round(rank("tight_median"), 3), "rank_corr_basis_all": round(rank("basis_all"), 3),
            "rank_corr_cut_off": round(rank("cut_off_hours"), 3), "rank_corr_free": round(rank("free_hours"), 3),
            "squeezed_first_year": moved(1), "relieved_first_year": moved(-1)}


def reserve_share(tight: pd.DatetimeIndex) -> dict:
    """How much of the unused capacity in the tight hours was already sold as reserve, average MW."""
    c = pd.read_parquet(PROC / "composition.parquet")
    c = c[c["ts"].dt.floor("h").isin(tight)]
    gross = (c["thermal_head"] + c["thermal_off_hsl"]).mean()
    free = (c["thermal_free"] + c["thermal_off_free"]).mean()
    return {"plants": round(float(gross)), "plants_awarded": round(float(gross - free))}


def spare_by_zone(tight: pd.DatetimeIndex) -> dict:
    """Where unused capacity physically sat in the tight hours, average MW by load zone.

    plant       thermal units on line, limit minus dispatch
    idle        thermal units off but available
    wind_solar  output held back
    battery_1h  battery power that could last an hour on top of present output
    Averaged over the quarter hours of the tight hours.  Reserves sit in here too:
    this is what was unused, not what was free to sell.
    """
    ref: dict[str, str] = {}

    def zone_of(names: pd.Series) -> pd.Series:
        new = [x for x in names.astype(str).unique() if x not in ref]
        if new:
            ref.update(locate_units(pd.Index(new))["zone"])
        return names.astype(str).map(ref)
    hours = set(tight)
    tot: dict = {}
    n, sold = 0, 0.0
    for day in sorted({t.date() for t in tight}):
        f, b = UNITS / f"{day}.parquet", BATTERIES / f"{day}.parquet"
        if not f.exists() or not b.exists():
            continue
        u = pd.read_parquet(f)
        u = u[u["ts"].dt.floor("h").isin(hours)]
        n += u["ts"].nunique()
        z = zone_of(u["unit"])
        st, ty = u["status"].astype(str), u["type"].astype(str)
        irr, nuc = ty.isin(["WIND", "PVGR"]), ty.eq("NUC")
        on = st.isin(["ON", "ONOS", "ONEMR", "ONHOLD"])
        gap = (u["hsl"] - u["bp"]).clip(lower=0)
        for k, m, v in (("plant", on & ~irr & ~nuc, gap), ("idle", st.isin(["OFF", "OFFQS"]) & ~irr & ~nuc, u["hsl"]), ("wind_solar", on & irr, gap)):
            for zone, x in v[m].groupby(z[m]).sum().items():
                tot[(zone, k)] = tot.get((zone, k), 0.0) + float(x)
        e = pd.read_parquet(b)
        e = e[e["ts"].dt.floor("h").isin(hours) & e["status"].astype(str).isin(["ON", "ONOS", "ONEMR", "ONHOLD"])]
        out = e["bp"].clip(lower=0)
        r1 = (np.minimum(e["hsl"], (e["soc"] - e["soc_min"]).clip(lower=0)) - out).clip(lower=0)
        sold += float(np.minimum(r1, e["as_up"].fillna(0)).sum())
        for zone, x in r1.groupby(zone_of(e["unit"]).values).sum().items():
            tot[(zone, "battery_1h")] = tot.get((zone, "battery_1h"), 0.0) + float(x)
    table: dict = {}
    for (zone, k), v in tot.items():
        table.setdefault(zone, {})[k] = round(v / max(n, 1))
    return {"runs": n, "zones": table, "battery_1h_awarded": round(sold / max(n, 1))}


VERDICT = {(1, 1): "squeezed", (-1, -1): "relieved"}


def analyse() -> dict:
    h = A.load_hourly()
    nodes = pd.read_csv(REF / "nodes.csv").set_index("node")
    P, nodes = collapse_plants(node_prices(), nodes)
    hub = hub_price(P.index)
    tight = {k: tight_hours(h, *v) for k, v in YEARS.items()}
    yr = {k: node_year(P.loc[a:b], hub.loc[a:b], tight[k]) for k, (a, b) in YEARS.items()}
    y1, y2 = yr["y1"], yr["y2"]
    s2, s1 = side(y2), side(y1)

    d = y2.join(nodes, how="left")
    d["side_now"] = s2
    d["side_before"] = s1.reindex(d.index)
    d["verdict"] = ["new" if pd.isna(p) else VERDICT.get((int(p), int(n)), "mixed") for p, n in zip(d["side_before"], d["side_now"])]

    # counties: the typical site
    cur = curtailed_by_county().loc[YEARS["y2"][0]:YEARS["y2"][1]]
    rows = []
    for c, g in d.dropna(subset=["county"]).groupby("county"):
        x = cur[c] if c in cur else None
        v = g["verdict"].value_counts()
        settled = g[g["verdict"] != "new"]["verdict"]
        rows.append({
            "county": c, "zone": g["zone"].mode().iloc[0], "nodes": int(len(g)),
            "verdict": settled.mode().iloc[0] if len(settled) and settled.value_counts(normalize=True).iloc[0] >= 0.6 else ("new" if not len(settled) else "mixed"),
            "counts": {k: int(n) for k, n in v.items()},
            "tight_median": round(float(g["tight_median"].median()), 1), "tight_dearer": round(float(g["tight_dearer"].median())),
            "tight_cheaper": round(float(g["tight_cheaper"].median())), "mean_price": round(float(g["mean"].median()), 1),
            "cut_off_hours": round(float(g["cut_off_hours"].median())), "free_hours": round(float(g["free_hours"].median())),
            "curtailed_gwh": round(float(x.sum()) / 1000, 1) if x is not None else 0.0,
            "curtailed_hours_100": int((x >= 100).sum()) if x is not None else 0,
            "curtailed_in_tight": round(float(x.reindex(tight["y2"]).mean()), 1) if x is not None else 0.0,
        })
    counties = pd.DataFrame(rows)

    zones = []
    for z, g in d.groupby("zone"):
        zones.append({"zone": z, "nodes": int(len(g)), "tight_median": round(float(g["tight_median"].median()), 1),
                      **{k: int((g["verdict"] == k).sum()) for k in ("squeezed", "relieved", "mixed", "new")},
                      "cut_off_hours": round(float(g["cut_off_hours"].median())), "mean_price": round(float(g["mean"].median()), 1)})
    tot = cur.sum(axis=1)
    rt = h.loc[YEARS["y2"][0]:YEARS["y2"][1], "price"]
    return {
        "years": YEARS, "tight_hours_by_clock": {k: {int(a): int(b) for a, b in pd.Series(v.hour).value_counts().sort_index().items()} for k, v in tight.items()},
        "persistence": persistence(y1, y2), "persistence_by_zone": persistence_by_zone(y1, y2, nodes["zone"]),
        "patterns": {k: independent_patterns(P.loc[a:b], hub.loc[a:b], tight[k]) for k, (a, b) in YEARS.items()},
        "zones": zones,
        "counties": counties.to_dict("records"),
        "nodes": [{"node": n, "also": [x for x in r.nodes if x != n], "zone": None if pd.isna(r.zone) else r.zone, "county": None if pd.isna(r.county) else r.county, "kv": None if pd.isna(r.kv) else float(r.kv),
                   "verdict": r.verdict, "tight_median": round(float(r.tight_median), 1), "dearer": int(r.tight_dearer), "cheaper": int(r.tight_cheaper),
                   "mean": round(float(r["mean"]), 1), "cut_off": int(r.cut_off_hours), "free": int(r.free_hours), "over_100": int(r.over_100)}
                  for n, r in d.iterrows()],
        "curtailment": {"mean_mw_highest_load": round(float(tot.reindex(h.loc[YEARS["y2"][0]:YEARS["y2"][1], "load"].nlargest(100).index).mean())),
                        "total_twh": round(float(tot.sum()) / 1e6, 2), "mean_mw": round(float(tot.mean())), "mean_mw_in_tight": round(float(tot.reindex(tight["y2"]).mean())),
                        "hours_over_1gw": int((tot >= 1000).sum()), "days": int(cur.index.normalize().nunique()),
                        "by_hour": [round(float(x)) for x in tot.groupby(tot.index.hour).mean()], "unknown_share": round(float(cur.get("Unknown", pd.Series([0])).sum() / tot.sum()), 4)},
        "load_zones": {k: realtime_zones(t) for k, t in tight.items()},
        "spare": spare_by_zone(tight["y2"][tight["y2"] >= "2025-12-06"]),
        "reserve_share": reserve_share(tight["y2"][tight["y2"] >= "2025-12-06"]),
        "strike": {"tight_n": 100, **{f"rt_over_{k}": int((rt.reindex(tight["y2"]) >= k).sum()) for k in (100, 250, 500, 1500)},
                   "year_over_1500": int((rt >= 1500).sum()), "max": round(float(rt.max()))},
    }


if __name__ == "__main__":
    r = analyse()
    text = json.dumps(r, separators=(",", ":"), allow_nan=False)
    for path in (OUT, ROOT / "site" / "sites.json"):
        path.write_text(text)
    print(r["persistence"])
    for z in r["zones"]:
        print(z)
    print(r["curtailment"], r["strike"])
