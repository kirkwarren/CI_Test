"""Run the full analysis and write results/ (JSON for the report and the explorer).

Run:  python -m headroom.analysis
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import ingest, model as M

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "results"

FLOORS = (2000, 2500, 3000, 4000, 5000, 6500)
EDGE, WHOLE = 3000, 6500           # the two named reserve floors
RESERVE_YEARS = range(2015, 2026)  # reserve data: Jan 2015 - Dec 4 2025
UNIT_YEARS = (2024, 2025)          # unit-level disclosure: Jan 24 2024 - Dec 4 2025
URI = ("2021-02-15", "2021-02-18")


# ---------------------------------------------------------------- inputs

def hourly_composition() -> pd.DataFrame | None:
    """Unit-level disclosure reduced to hourly spare-capacity series.

    spare_online   headroom on thermal plant that is on line and not covered
                   by an ancillary-service award, plus curtailed wind and
                   solar.  Usable with no notice.
    spare_thermal  the same plus thermal plant that is off but available.
                   Usable only by a load known far enough ahead for cold
                   units to be started.
    spare_all      the same plus battery headroom not covered by an award.
    Each is the lowest of the (15-minute) SCED runs in the hour.
    """
    path = PROC / "composition.parquet"
    if not path.exists():
        return None
    c = pd.read_parquet(path)
    c["spare_online"] = c["thermal_free"] + c["irr_free"]
    c["spare_thermal"] = c["spare_online"] + c["thermal_off_free"]
    c["spare_all"] = c["spare_thermal"] + c["storage_free"]
    g = c.groupby(c["ts"].dt.floor("h"))
    out = pd.DataFrame({
        "spare_online": g["spare_online"].min(),
        "spare_thermal": g["spare_thermal"].min(), "spare_all": g["spare_all"].min(),
        "n_runs": g.size(),
    })
    means = ["thermal_head", "thermal_free", "thermal_as_up", "thermal_off_hsl", "thermal_off_free",
             "thermal_outage_hsl", "thermal_hsl", "thermal_out", "storage_head", "storage_free",
             "storage_as_up", "storage_hsl", "storage_out", "irr_head", "nuclear_hsl"]
    for col in means:
        out["u_" + col] = g[col].mean()
    out.index.name = "ts"
    return out


def load_hourly() -> pd.DataFrame:
    h = pd.read_parquet(PROC / "hourly.parquet").set_index("ts").sort_index()
    p = pd.read_parquet(PROC / "prices.parquet").set_index("ts")
    h["price"] = p["rtm_hb_hubavg"].reindex(h.index)
    for z in ("west", "north", "south", "houston"):
        h[f"price_lz_{z}"] = p[f"rtm_lz_{z}"].reindex(h.index)
    h["net"] = M.net_load(h)
    comp = hourly_composition()
    if comp is not None:
        h = h.join(comp, how="left")
        # an hour needs most of its dispatch runs to count
        h.loc[h["n_runs"].fillna(0) < 3, ["spare_online", "spare_thermal", "spare_all"]] = np.nan
    else:
        for c in ("spare_online", "spare_thermal", "spare_all"):
            h[c] = np.nan
    return h


def raw_margins(h: pd.DataFrame) -> pd.DataFrame:
    """Every margin series, before any reserve floor is subtracted."""
    m = pd.DataFrame(index=h.index)
    m["reserve"] = h["rtotcap_min"]
    m["recommit"] = M.margin_recommit(h, 0.0, 169).where(h["rtotcap_min"].notna())
    m["spare_all"] = h["spare_all"]
    m["spare_thermal"] = h["spare_thermal"]
    m["spare_online"] = h["spare_online"]
    m["peak_pooled"] = M.margin_pooled_peak(h, 2016, 2024).reindex(h.index)
    m["peak_year"] = M.margin_seasonal(h, net=False, by="year")
    return m


FLOORED = ("reserve", "recommit")           # methods to which a reserve floor applies
UNFLOORED = ("spare_all", "spare_thermal", "spare_online", "peak_pooled", "peak_year")


# ---------------------------------------------------------------- pieces

def system_context(h: pd.DataFrame) -> list[dict]:
    rows = []
    for year, g in h.groupby(h.index.year):
        r = g["rtotcap_min"].dropna()
        q = lambda f: round(float(r.quantile(f))) if len(r) else None
        rows.append({
            "year": int(year), "hours": int(len(g)), "reserve_hours": int(len(r)),
            "peak_load": round(float(g["load"].max())), "peak_load_at": str(g["load"].idxmax()),
            "mean_load": round(float(g["load"].mean())),
            "peak_net": round(float(g["net"].max())), "peak_net_at": str(g["net"].idxmax()),
            "wind_mean": round(float(g["gen_wind"].mean())), "solar_mean": round(float(g["gen_solar"].mean())),
            "storage_max": round(float(g["gen_other"].max())) if year >= 2021 else 0,
            "reserve_p01": q(0.01), "reserve_p50": q(0.5), "reserve_min": round(float(r.min())) if len(r) else None,
            "price_mean": round(float(g["price"].mean()), 2),
            "load_fwest_mean": round(float(g["load_fwest"].mean())),
        })
    return rows


def _table(margin: pd.Series) -> dict:
    t = M.headroom_table(margin)
    return {str(y): {str(r): round(v) for r, v in row.items()} for y, row in t.iterrows()}


def headroom_tables(m: pd.DataFrame) -> dict:
    out: dict = {}
    for method in FLOORED:
        out[method] = {str(f): _table(m[method] - f) for f in FLOORS}
    for method in UNFLOORED:
        out[method] = {"0": _table(m[method])}
    return out


def published_method(m: pd.DataFrame) -> dict:
    """The seasonal-peak method as published: thresholds and curtailment pooled over 2016-2024."""
    pooled = m["peak_pooled"][(m.index.year >= 2016) & (m.index.year <= 2024)].dropna()
    uri = m["peak_pooled"][URI[0]:URI[1]]
    return {
        "window": [2016, 2024],
        "pooled": {str(r): round(M.headroom(pooled.values, r)) for r in M.RATES},
        "single_year_at_0.005": {str(y): round(M.headroom(g.dropna().values, 0.005))
                                 for y, g in pooled.groupby(pooled.index.year)},
        "margin_during_uri_mean": round(float(uri.mean())),
        "margin_during_uri_min": round(float(uri.min())),
    }


def event_profile(margin: pd.Series, price: pd.Series, rate: float) -> dict | None:
    """Everything about how curtailment looks for a load sized to `rate` in one year."""
    mv = margin.dropna()
    if len(mv) < 24 * 300:
        return None
    L = M.headroom(mv.values, rate)
    if L <= 0:
        return None
    ev = M.events(mv, L)
    c = pd.Series(M.curtailment(mv.values, L), index=mv.index)
    pr = price.reindex(mv.index)
    season = c.groupby(c.index.month.map(M.SEASONS)).sum() / c.sum()
    hod = (c.groupby(c.index.hour).sum() / c.sum()).reindex(range(24), fill_value=0)
    return {
        "load_mw": round(L),
        "events": int(len(ev)),
        "hours": float(ev.hours.sum()),
        "days": int(pd.Index(c[c > 0].index.date).nunique()),
        "full_curtailment_hours": int((c >= L - 1e-6).sum()),
        "event_h_median": float(ev.hours.median()),
        "event_h_p90": float(ev.hours.quantile(0.9)),
        "event_h_max": float(ev.hours.max()),
        "longest_event_start": str(ev.loc[ev.hours.idxmax(), "start"]),
        "share_summer": round(float(season.get("summer", 0)), 3),
        "share_winter": round(float(season.get("winter", 0)), 3),
        "share_shoulder": round(float(season.get("spring", 0) + season.get("fall", 0)), 3),
        "peak_hour_beginning": int(hod.idxmax()),
        "battery_h_all": round(M.battery_hours_needed(mv.values, L, 0.0), 2),
        "battery_h_95pct": round(M.battery_hours_needed(mv.values, L, rate * 0.05), 2),
        "price_when_curtailed": round(float((pr * c).sum() / c.sum()), 1),
        "price_mean": round(float(pr.mean()), 1),
        "energy_cost_avoided_share": round(float((pr * c).sum() / (pr * L).sum()), 4),
    }


def event_profiles(m: pd.DataFrame, h: pd.DataFrame) -> dict:
    cases = [("reserve", EDGE), ("reserve", WHOLE), ("spare_all", 0), ("spare_thermal", 0)]
    out: dict = {}
    for method, floor in cases:
        for rate in (0.0025, 0.005, 0.01):
            key = f"{method}|{floor}|{rate}"
            out[key] = {}
            for year in RESERVE_YEARS:
                k = m.index.year == year
                prof = event_profile(m.loc[k, method] - floor, h.loc[k, "price"], rate)
                if prof:
                    out[key][str(year)] = prof
    return out


def system_exposure(m: pd.DataFrame) -> dict:
    """What a load sized at the 3,000 MW floor does to the rest of the system.

    A flexible load that curtails only at the 3,000 MW floor still drags
    reserves down to that floor.  For each year: hours total reserves actually
    spent under 6,500 MW, and hours they would have with that load connected.
    """
    out = {}
    for year in RESERVE_YEARS:
        r = m.loc[m.index.year == year, "reserve"].dropna()
        L = M.headroom((r - EDGE).values, 0.005)
        after = np.maximum(r - L, np.minimum(r, EDGE))   # down to the floor, no further
        out[str(year)] = {
            "load_mw": round(L),
            "hours_below_6500_actual": int((r < WHOLE).sum()),
            "hours_below_6500_with_load": int((after < WHOLE).sum()),
            "hours_at_floor_with_load": int((after <= EDGE + 1).sum()),
        }
    return out


def uri_hours(m: pd.DataFrame) -> dict:
    """Hours of the 72 from February 15 to 17, 2021 with reserves below each floor."""
    r = m.loc["2021-02-15":"2021-02-17", "reserve"].dropna()
    return {"hours": int(len(r)), "below_6500": int((r < WHOLE).sum()), "below_3000": int((r < EDGE).sum())}


def interval_counting(sced: pd.DataFrame) -> dict:
    """How much the hourly-minimum convention costs: the same test on every dispatch run."""
    s = ingest.clean_sced(sced)
    tot = (s["rtolcap"] + s["rtoffcap"]).dropna()
    year = s.loc[tot.index, "sced_ts"].dt.year
    out = {}
    for y in (2019, 2024, 2025):
        v = tot[year == y].values
        out[str(y)] = {str(f): round(M.headroom(v - f, 0.005)) for f in (EDGE, WHOLE)}
    return out


def reserve_composition(h: pd.DataFrame) -> dict:
    """What reported reserves were made of in each year's 100 tightest hours (unit-level years)."""
    out = {}
    if "u_thermal_head" not in h:
        return out
    for year in UNIT_YEARS:
        g = h[(h.index.year == year) & h["rtotcap_min"].notna() & h["u_thermal_head"].notna()]
        if len(g) < 1000:
            continue
        tight = g.nsmallest(100, "rtotcap_min")

        def parts(d: pd.DataFrame) -> dict:
            return {
                "thermal_spare": round(float(d["u_thermal_free"].mean())),
                "thermal_promised": round(float((d["u_thermal_head"] - d["u_thermal_free"]).mean())),
                "battery_spare": round(float(d["u_storage_free"].mean())),
                "battery_promised": round(float((d["u_storage_head"] - d["u_storage_free"]).mean())),
                "curtailed_wind_solar": round(float(d["u_irr_head"].mean())),
                "interruptible_load": round(float((d["rtnclrrrs"] + d["rtclrcap"]).mean())),
                "offline_quick_start": round(float(d["rtoffcap"].mean())),
                "reported_total": round(float(d["rtotcap"].mean())),
                "reported_total_min": round(float(d["rtotcap_min"].mean())),
                "thermal_running": round(float(d["u_thermal_out"].mean())),
                "thermal_online_capability": round(float(d["u_thermal_hsl"].mean())),
                "thermal_off_available": round(float(d["u_thermal_off_hsl"].mean())),
                "thermal_on_outage": round(float(d["u_thermal_outage_hsl"].mean())),
                "battery_power_online": round(float(d["u_storage_hsl"].mean())),
                "battery_output": round(float(d["u_storage_out"].mean())),
                "thermal_award_total": round(float(d["u_thermal_as_up"].mean())),
                "battery_share_of_reported": round(float(d["u_storage_head"].mean() / d["rtotcap"].mean()), 4),
                "battery_and_load_share_of_reported": round(float(
                    (d["u_storage_head"] + d["rtnclrrrs"] + d["rtclrcap"]).mean() / d["rtotcap"].mean()), 4),
            }
        out[str(year)] = {"tightest_100": parts(tight), "all_hours": parts(g), "hours": int(len(g)),
                          "first": str(g.index.min()), "last": str(g.index.max())}
    return out


def outages_by_month(h: pd.DataFrame) -> dict:
    """Average thermal capacity on outage by calendar month, from unit statuses (2024-2025)."""
    if "u_thermal_outage_hsl" not in h:
        return {}
    u = h[h["u_thermal_outage_hsl"].notna()]
    by = u.groupby(u.index.month)["u_thermal_outage_hsl"].mean()
    spring_fall = u[u.index.month.isin([3, 4, 11])]["u_thermal_outage_hsl"].mean()
    summer = u[u.index.month.isin([7, 8])]["u_thermal_outage_hsl"].mean()
    return {"by_month": {str(m): round(float(v)) for m, v in by.items()},
            "mar_apr_nov_mean": round(float(spring_fall)), "jul_aug_mean": round(float(summer))}


def heatmaps(m: pd.DataFrame) -> dict:
    """Share of the year's 100 tightest hours falling in each month x hour-of-day cell."""
    out = {}
    eras = {"2015-2019": (2015, 2019), "2020-2022": (2020, 2022), "2023-2025": (2023, 2025)}
    for name, (a, b) in eras.items():
        grid = np.zeros((12, 24))
        for year in range(a, b + 1):
            s = m.loc[m.index.year == year, "reserve"].dropna()
            for t in s.nsmallest(100).index:
                grid[t.month - 1, t.hour] += 1
        out[name] = (grid / grid.sum()).round(4).tolist()
    return out


def emergency_record(sced: pd.DataFrame) -> dict:
    """How often, how long and how deep reserves have been below ERCOT's EEA thresholds."""
    s = ingest.clean_sced(sced)
    s = s[s["prc"].notna()].copy()
    step = s["sced_ts"].diff().shift(-1).dt.total_seconds().clip(upper=600).fillna(300) / 3600
    uri = (s["sced_ts"] >= "2021-02-14") & (s["sced_ts"] < "2021-02-20")
    out: dict = {"thresholds": {}, "days": []}
    for name, th in (("watch_3000", 3000), ("eea1_2500", 2500), ("eea2_2000", 2000), ("eea3_1500", 1500)):
        short = (th - s["prc"]).clip(lower=0)
        df = pd.DataFrame({"hours": (short > 0) * step, "mwh": short * step, "max_mw": short, "uri": uri})
        by_year = df.groupby(s["sced_ts"].dt.year).agg(hours=("hours", "sum"), mwh=("mwh", "sum"), max_mw=("max_mw", "max"))
        ex = df[~df.uri]
        out["thresholds"][name] = {
            "by_year": {str(y): {"hours": round(r.hours, 2), "mwh": round(r.mwh), "max_mw": round(r.max_mw)} for y, r in by_year.iterrows()},
            "total_hours": round(float(df.hours.sum()), 1),
            "total_hours_ex_uri": round(float(ex.hours.sum()), 1),
            "mwh_ex_uri": round(float(ex.mwh.sum())),
            "max_mw_ex_uri": round(float(ex.max_mw.max())),
            "uri_hours": round(float(df[df.uri].hours.sum()), 1),
            "uri_mwh": round(float(df[df.uri].mwh.sum())),
        }
    low = s[s["prc"] < 2500]
    low = low.assign(step=step[low.index], short=(2500 - low["prc"]) * step[low.index])
    day = low.groupby(low["sced_ts"].dt.date).agg(intervals=("prc", "size"), min_prc=("prc", "min"),
                                                 first=("sced_ts", "min"), last=("sced_ts", "max"),
                                                 hours=("step", "sum"), mwh=("short", "sum"))
    for d, r in day.iterrows():
        out["days"].append({"date": str(d), "intervals": int(r.intervals), "min_prc": round(r.min_prc),
                            "minutes": round(r.hours * 60), "shortfall_mwh": round(r.mwh),
                            "first": r["first"].strftime("%H:%M"), "last": r["last"].strftime("%H:%M")})
    out["intervals_with_reserves"] = int(len(s))
    return out


def peak_alignment(h: pd.DataFrame) -> list[dict]:
    """Do coincident-peak hours still coincide with the hours the grid is short?

    Per year: where the 100 tightest hours fall on the clock and calendar, and
    how tight the monthly gross-load peak hour (what 4CP/12CP bill on) is
    compared with the monthly net-load peak hour.
    """
    rows = []
    for year in RESERVE_YEARS:
        g = h[h.index.year == year]
        r = g["rtotcap_min"].dropna()
        tight = r.nsmallest(100).index
        row = {
            "year": year,
            "tight_in_4cp_window": float(((tight.month >= 6) & (tight.month <= 9) & (tight.hour >= 15) & (tight.hour <= 17)).mean()),
            "tight_evening_18_21": float(((tight.hour >= 18) & (tight.hour <= 21)).mean()),
            "tight_jun_sep": float(tight.month.isin([6, 7, 8, 9]).mean()),
        }
        ranks_cp, ranks_net, res_cp, res_net, res_min = [], [], [], [], []
        for _, mg in g.groupby(g.index.month):
            mr = mg["rtotcap_min"]
            if mr.notna().sum() < 600:
                continue
            cp, npk = mg["load"].idxmax(), mg["net"].idxmax()
            if pd.isna(mr[cp]) or pd.isna(mr[npk]):
                continue
            ranks_cp.append(int((mr < mr[cp]).sum()) + 1)
            ranks_net.append(int((mr < mr[npk]).sum()) + 1)
            res_cp.append(float(mr[cp])); res_net.append(float(mr[npk])); res_min.append(float(mr.min()))
        row.update({
            "months": len(ranks_cp),
            "cp_rank_median": float(np.median(ranks_cp)), "net_peak_rank_median": float(np.median(ranks_net)),
            "reserve_at_cp_median": round(float(np.median(res_cp))),
            "reserve_at_net_peak_median": round(float(np.median(res_net))),
            "reserve_month_min_median": round(float(np.median(res_min))),
        })
        rows.append(row)
    return rows


def capability(h: pd.DataFrame) -> list[dict]:
    """Separate 'the fleet got bigger' from 'the weather was kind'.

    At the 100 hours of highest net load each year: the net load itself, and
    net load plus reserves (what dispatchable resources could have served).
    Also the same for the 100 tightest hours, which since 2024 are not the
    high-net-load hours at all.
    """
    rows = []
    for year in RESERVE_YEARS:
        g = h[(h.index.year == year) & h["rtotcap_min"].notna()]
        top, tight = g.nlargest(100, "net"), g.nsmallest(100, "rtotcap_min")
        rows.append({
            "year": year,
            "top_net": round(float(top["net"].median())),
            "top_capability": round(float((top["net"] + top["rtotcap_min"]).median())),
            "top_reserves": round(float(top["rtotcap_min"].median())),
            "tight_net": round(float(tight["net"].median())),
            "tight_capability": round(float((tight["net"] + tight["rtotcap_min"]).median())),
            "tight_reserves": round(float(tight["rtotcap_min"].median())),
        })
    return rows


def stress_hours(h: pd.DataFrame) -> list[dict]:
    """Price-based stress indicator that survives the December 2025 market redesign.

    Counts hours (January-October only, so 2026 is comparable) in which the
    system-wide energy price touched a threshold.
    """
    k = h[h.index.month <= 10]
    rows = []
    for year, g in k.groupby(k.index.year):
        lam = g["lambda_max"]
        rows.append({
            "year": int(year), "hours": int(lam.notna().sum()),
            "over_250": int((lam > 250).sum()), "over_1000": int((lam > 1000).sum()),
            "max": round(float(lam.max())),
            "mean_load": round(float(g["load"].mean())), "net_p999": round(float(g["net"].quantile(0.999))),
            "storage_max": round(float(g["gen_other"].max())),
        })
    return rows


def battery_curves(m: pd.DataFrame) -> dict:
    """Residual curtailment as a function of on-site battery duration, for a load sized to 0.5%."""
    durations = [0, 0.5, 1, 2, 3, 4, 6, 8, 12]
    out = {"durations": durations, "curves": {}}
    for floor in (EDGE, WHOLE):
        for year in RESERVE_YEARS:
            mv = (m.loc[m.index.year == year, "reserve"] - floor).dropna().values
            L = M.headroom(mv, 0.005)
            if L <= 0:
                continue
            res = [M.battery_coverage(mv, L, d)["residual_rate"] for d in durations]
            out["curves"][f"{floor}|{year}"] = [round(x, 6) for x in res]
    return out


# ---------------------------------------------------------------- explorer bundle

def _b64(a: np.ndarray, scale: float) -> str:
    v = np.round(a / scale)
    v = np.where(np.isnan(v), -32768, np.clip(v, -32767, 32767)).astype("<i2")
    return base64.b64encode(v.tobytes()).decode()


def explorer_bundle(h: pd.DataFrame, m: pd.DataFrame) -> dict:
    """Hourly series for the in-browser calculator, int16-packed per year."""
    years = {}
    for year in RESERVE_YEARS:
        k = h.index.year == year
        idx = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
        hh, mm = h[k].reindex(idx), m[k].reindex(idx)
        years[str(year)] = {
            "reserve": _b64(mm["reserve"].values, 10), "peak": _b64(mm["peak_pooled"].values, 10),
            "spare_all": _b64(mm["spare_all"].values, 10), "spare_thermal": _b64(mm["spare_thermal"].values, 10),
            "spare_online": _b64(mm["spare_online"].values, 10),
            "price": _b64(hh["price"].values, 1),
        }
    return {"scale_mw": 10, "nan": -32768, "years": years}


# ---------------------------------------------------------------- driver

def run() -> dict:
    OUT.mkdir(exist_ok=True)
    h = load_hourly()
    m = raw_margins(h)
    sced = pd.read_parquet(PROC / "sced.parquet")
    has_units = h["spare_all"].notna().any()
    res = {
        "meta": {
            "load_range": [str(h.index.min()), str(h.index.max())],
            "reserve_range": [str(h["rtotcap_min"].dropna().index.min()), str(h["rtotcap_min"].dropna().index.max())],
            "unit_range": [str(h["spare_all"].dropna().index.min()), str(h["spare_all"].dropna().index.max())] if has_units else None,
            "floors": list(FLOORS), "rates": list(M.RATES), "edge": EDGE, "whole": WHOLE,
            "sced_intervals": int(len(sced)),
        },
        "context": system_context(h),
        "headroom": headroom_tables(m),
        "published": published_method(m),
        "events": event_profiles(m, h),
        "exposure": system_exposure(m),
        "uri": uri_hours(m),
        "interval_counting": interval_counting(sced),
        "composition": reserve_composition(h),
        "outages": outages_by_month(h),
        "heatmaps": heatmaps(m),
        "emergency": emergency_record(sced),
        "peak_alignment": peak_alignment(h),
        "capability": capability(h),
        "stress_hours": stress_hours(h),
        "battery": battery_curves(m),
    }
    res["meta"]["intervals_with_reserves"] = res["emergency"].pop("intervals_with_reserves")
    (OUT / "results.json").write_text(json.dumps(res, indent=1))
    (OUT / "explorer.json").write_text(json.dumps(explorer_bundle(h, m)))
    site = ROOT / "site"
    for name in ("results.json", "explorer.json"):  # the page fetches these by relative URL
        (site / name).write_bytes((OUT / name).read_bytes())
    return res


def _gw(mw) -> str:
    return "   –" if mw is None else f"{mw / 1000:4.1f}"


if __name__ == "__main__":
    r = run()
    hd = r["headroom"]
    print("largest flat load at 0.5% curtailed energy, GW")
    rows = [("reserves above 3,000", hd["reserve"]["3000"]), ("reserves above 6,500", hd["reserve"]["6500"]),
            ("spare incl. batteries", hd["spare_all"]["0"]), ("spare thermal incl. off", hd["spare_thermal"]["0"]),
            ("spare thermal on line", hd["spare_online"]["0"])]
    print(" " * 24 + " ".join(str(y) for y in RESERVE_YEARS))
    for name, t in rows:
        print(f"{name:24s}" + " ".join(_gw(t.get(str(y), {}).get("0.005")) for y in RESERVE_YEARS))
    print("published method, pooled 2016-24:", {k: round(v / 1000, 1) for k, v in r["published"]["pooled"].items()})
