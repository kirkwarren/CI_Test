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
UNIT_YEARS = (2024, 2025)          # full(ish) years of unit-level disclosure
RTC_START = "2025-12-05"           # market redesign: reserve workbooks stop, unit files change layout
WINDOW = ((1, 24), (10, 25))       # days present in all of 2024, 2025 and 2026: Jan 24 - Oct 25
# ERCOT-wide wholesale transmission rate, $/kW of coincident-peak demand per year.
# 2025: PUC staff figure in Project 58484.  2026: final matrices, PUC Docket 59080.
POSTAGE_STAMP = {2025: 68.76, 2026: 75.53}
AWARD_HOURS = 1.0                  # energy a battery is assumed to hold back per MW of reserve award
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
    c = quarter_hours()
    if c is None:
        return None
    return _hourly_from_quarters(c)


def quarter_hours() -> pd.DataFrame | None:
    """One row per quarter hour with the rebuilt reserve total and its parts (MW)."""
    path = PROC / "composition.parquet"
    if not path.exists():
        return None
    c = pd.read_parquet(path).sort_values("ts")
    # the 2026 layout reports every 5-minute run, the earlier one a run per quarter
    # hour; keep one per quarter hour throughout so the years are sampled alike
    c = c[~c["ts"].dt.floor("15min").duplicated()].copy()
    for col in ("load_as_up", "thermal_offqs_hsl", "storage_stored_mwh", "storage_max_mwh"):
        if col not in c:
            c[col] = np.nan
    c["battery_energy"] = (c["storage_stored_mwh"] - AWARD_HOURS * c["storage_as_up"]).clip(lower=0)
    c["unit_total"] = (c["thermal_head"] + c["storage_head"] + c["irr_head"]
                       + c["load_as_up"].fillna(0) + c["thermal_offqs_hsl"].fillna(0))
    # A reserve total rebuilt the same way in every year, from the unit files:
    #   generation headroom on line (thermal, wind and solar, batteries)
    # + off-line thermal plant carrying a reserve award (non-spin and quick-start)
    # + interruptible load providing reserves.
    # The statuses that marked off-line reserves changed in December 2025 (OFFNS
    # disappeared), so the off-line part is taken from awards, not statuses.  The
    # load part is the workbook's non-controllable load reserve before the change
    # and awards on load resources after.  This total runs about 0.5 GW below the
    # workbook's, which also counts some unawarded off-line plant and controllable load.
    wb = ingest.clean_sced(pd.read_parquet(PROC / "sced.parquet"))[["sced_ts", "rtnclrrrs"]]
    wb = wb.rename(columns={"sced_ts": "ts"}).sort_values("ts")
    c = pd.merge_asof(c, wb, on="ts", tolerance=pd.Timedelta("120s"), direction="nearest")
    old = c["ts"] < RTC_START
    load_part = np.where(old, c["rtnclrrrs"], c["load_as_up"].fillna(0))
    c["offline_awarded"] = (c["thermal_off_hsl"] - c["thermal_off_free"]).clip(lower=0)
    c["rebuilt_nonbatt"] = c["thermal_head"] + c["irr_head"] + load_part + c["offline_awarded"]
    c["rebuilt_total"] = c["rebuilt_nonbatt"] + c["storage_head"]
    # thermal plant that is off, available and carries no award: usable only by a
    # load known far enough ahead for it to be started
    c["cold_available"] = c["thermal_off_free"]
    c["spare_online"] = c["thermal_free"] + c["irr_free"]
    c["spare_thermal"] = c["spare_online"] + c["thermal_off_free"]
    c["spare_all"] = c["spare_thermal"] + c["storage_free"]
    return c


def _hourly_from_quarters(c: pd.DataFrame) -> pd.DataFrame:
    g = c.groupby(c["ts"].dt.floor("h"))
    out = pd.DataFrame({
        "spare_online": g["spare_online"].min(),
        "spare_thermal": g["spare_thermal"].min(), "spare_all": g["spare_all"].min(),
        "battery_power": g["storage_free"].min(), "battery_energy": g["battery_energy"].min(),
        "unit_total_min": g["unit_total"].min(),
        "n_runs": g.size(),
    })
    means = ["thermal_head", "thermal_free", "thermal_as_up", "thermal_off_hsl", "thermal_off_free",
             "thermal_outage_hsl", "thermal_hsl", "thermal_out", "storage_head", "storage_free",
             "storage_as_up", "storage_hsl", "storage_out", "irr_head", "nuclear_hsl",
             "storage_stored_mwh", "storage_max_mwh", "load_as_up", "thermal_offqs_hsl", "unit_total"]
    for col in means:
        out["u_" + col] = g[col].mean()
    # the tightest run of each hour, with the battery state that went with it
    worst = c.loc[c.dropna(subset=["rebuilt_total"]).groupby(c["ts"].dt.floor("h"))["rebuilt_total"].idxmin()]
    worst = worst.set_index(worst["ts"].dt.floor("h"))
    out["q_total"] = worst["rebuilt_total"]
    out["q_nonbatt"] = worst["rebuilt_nonbatt"]
    out["q_batt"] = worst["storage_head"]
    out["q_stored"] = worst["storage_stored_mwh"]
    out["q_cold"] = worst["cold_available"]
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
        for c in ("spare_online", "spare_thermal", "spare_all", "battery_power", "battery_energy"):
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
    # December 5-31, 2025 is kept out of "2025": the reserve rows end on the 4th and
    # the unit files change layout on the 5th
    late = (m.index >= RTC_START) & (m.index.year == 2025)
    m.loc[late, ["spare_all", "spare_thermal", "spare_online"]] = np.nan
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


def _in_window(idx: pd.DatetimeIndex) -> np.ndarray:
    (m0, d0), (m1, d1) = WINDOW
    md = idx.month * 100 + idx.day
    return (md >= m0 * 100 + d0) & (md <= m1 * 100 + d1)


def year_2026(h: pd.DataFrame, m: pd.DataFrame) -> dict:
    """2026 against the same months of 2024 and 2025, on a reserve total rebuilt from unit files.

    ERCOT's reserve workbooks stop in December 2025.  The unit-level disclosure
    continues.  For each year and floor this gives the largest flat load at each
    curtailment budget, counting reserves by power, with and without thermal
    plant that is off but available.  `backed_reserves` does the energy side.
    The "no reserve award" measures are not carried into 2026: under the new
    market design far more headroom carries an award, so they are not comparable.
    """
    out: dict = {"window": "January 24 to October 25", "years": {}}
    for year in (2024, 2025, 2026):
        g = h[(h.index.year == year) & _in_window(h.index) & h["q_total"].notna()]
        if len(g) < 24 * 200:
            continue
        row: dict = {"hours": int(len(g)), "floors": {}}
        for floor in (EDGE, WHOLE):
            rates = (0.0025, 0.005, 0.01)
            firm = g["q_nonbatt"] + g["q_cold"]
            f = {
                # as in the main chart: everything counted as reserve, by power
                "all_power": {str(r): round(M.headroom((g["q_total"] - floor).values, r)) for r in rates},
                # the same, also counting thermal plant that is off but available
                "with_cold_all_power": {str(r): round(M.headroom((firm + g["q_batt"] - floor).values, r)) for r in rates},
            }
            row["floors"][str(floor)] = f
        wk = g["rtotcap_min"].dropna()
        if len(wk) > 24 * 200:   # the published reserve figure on the same hours, where it exists
            row["workbook_all_power"] = {str(fl): round(M.headroom((wk - fl).values, 0.005)) for fl in (EDGE, WHOLE)}
        tight = g.nsmallest(100, "q_total")
        row.update({
            "mean_load": round(float(g["load"].mean())), "peak_load": round(float(g["load"].max())),
            "net_p999": round(float(g["net"].quantile(0.999))),
            "battery_power_online": round(float(g["u_storage_hsl"].mean())),
            "tight_total": round(float(tight["q_total"].mean())), "tight_non_battery": round(float(tight["q_nonbatt"].mean())),
            "tight_battery": round(float(tight["q_batt"].mean())),
            "tight_cold_available": round(float(tight["q_cold"].mean())),
            "tight_thermal_headroom": round(float(tight["u_thermal_head"].mean())),
            "tight_thermal_off_available": round(float(tight["u_thermal_off_hsl"].mean())),
            "tight_thermal_outage": round(float(tight["u_thermal_outage_hsl"].mean())),
            "hours_below_6500": int((g["q_total"] < WHOLE).sum()), "hours_below_3000": int((g["q_total"] < EDGE).sum()),
            "firm_hours_below_6500": int(((g["q_nonbatt"] + g["q_cold"]) < WHOLE).sum()),
            "firm_lowest_100": round(float((g["q_nonbatt"] + g["q_cold"]).nsmallest(100).mean())),
            "tight_thermal_online_headroom": round(float(tight["u_thermal_head"].mean())),
            "total_p01": round(float(g["q_total"].quantile(0.01))), "non_battery_p01": round(float(g["q_nonbatt"].quantile(0.01))),
        })
        out["years"][str(year)] = row
    return out


def billing_peaks(h: pd.DataFrame) -> dict:
    """How tight the grid was in the hours that set transmission charges under the 12CP rule.

    The rule adopted December 17, 2026 (Project 58000) bills on the half hour of
    highest total demand in each month, October through September.  Hourly data
    stands in for half hours.  Rank 1 is the tightest hour of the month.  The
    last two years use one reserve definition throughout (the total rebuilt from
    unit files); October 2023 - September 2024 uses ERCOT's published total.
    """
    out = {}
    for name, a, b, col in (("2023-24", "2023-10-01", "2024-09-30 23:00", "rtotcap_min"),
                            ("2024-25", "2024-10-01", "2025-09-30 23:00", "q_total"),
                            ("2025-26", "2025-10-01", "2026-09-30 23:00", "q_total")):
        g = h.loc[a:b]
        rows = []
        for (y, mo), mg in g.groupby([g.index.year, g.index.month]):
            r = mg[col]
            cp, npk = mg["load"].idxmax(), mg["net"].idxmax()
            if r.notna().sum() < 600 or pd.isna(r[cp]) or pd.isna(r[npk]):
                continue
            rows.append({
                "month": f"{y}-{mo:02d}", "hours": int(r.notna().sum()),
                "peak_at": cp.strftime("%Y-%m-%d %H:00"), "net_peak_at": npk.strftime("%Y-%m-%d %H:00"),
                "rank": int((r < r[cp]).sum()) + 1, "net_rank": int((r < r[npk]).sum()) + 1,
                "reserve": round(float(r[cp])), "net_reserve": round(float(r[npk])), "lowest": round(float(r.min())),
                "price": round(float(mg["price"][cp]), 1), "net_price": round(float(mg["price"][npk]), 1),
            })
        d = pd.DataFrame(rows)
        summer = d["month"].str[-2:].isin(["06", "07", "08", "09"])
        winter = d["month"].str[-2:].isin(["12", "01", "02"])
        out[name] = {
            "months": rows, "rank_median": float(d["rank"].median()), "net_rank_median": float(d["net_rank"].median()),
            "rank_median_4cp_months": float(d.loc[summer, "rank"].median()), "rank_median_winter": float(d.loc[winter, "rank"].median()),
            "in_tightest_10pct": int((d["rank"] <= 0.1 * d["hours"]).sum()), "net_in_tightest_10pct": int((d["net_rank"] <= 0.1 * d["hours"]).sum()),
            "reserve_median": round(float(d["reserve"].median())), "net_reserve_median": round(float(d["net_reserve"].median())),
        }
    return out


def priciest_hours_by_clock(h: pd.DataFrame) -> list[dict]:
    """When each year's 100 most expensive hours fall, January to October so years compare."""
    rows = []
    for year in range(2015, 2027):
        g = h[(h.index.year == year) & (h.index.month <= 10)]
        t = g["price"].nlargest(100).index.hour
        rows.append({"year": year, "afternoon_13_17": int(np.isin(t, [13, 14, 15, 16, 17]).sum()),
                     "evening_18_20": int(np.isin(t, [18, 19, 20]).sum()), "late_21_01": int(np.isin(t, [21, 22, 23, 0, 1]).sum())})
    return rows


def location_in_tight_hours(h: pd.DataFrame) -> list[dict]:
    """Load-zone price minus the hub average in each year's 100 tightest hours.

    A zone that is dear when the whole system is tight is one that power could
    not reach; one that is cheap had supply the rest of the grid could not use.
    Real-time prices, so it reflects the network as it was operated.
    """
    rows = []
    for year in range(2019, 2027):
        g = h[h.index.year == year]
        t = (g["rtotcap_min"] if year < 2024 else g["q_total"]).dropna().nsmallest(100).index
        row: dict = {"year": year}
        for z in ("west", "north", "south", "houston"):
            d = (g[f"price_lz_{z}"] - g["price"]).loc[t]
            row[z] = {"mean": round(float(d.mean()), 1), "median": round(float(d.median()), 1),
                      "dearer_hours": int((d > 5).sum()), "cheaper_hours": int((d < -5).sum())}
        rows.append(row)
    return rows


def flexibility_value(h: pd.DataFrame) -> list[dict]:
    """What a load saves on energy, per kW, by being off in the grid's tightest 0.5% of hours.

    Set against the transmission charge, which a new large load can no longer
    reduce by curtailing (85% of contracted demand is billed regardless).
    """
    rows = []
    for year in range(2015, 2027):
        g = h[h.index.year == year]
        # the rebuilt total from 2025 on, so 2025 and 2026 are ranked alike
        r = (g["rtotcap_min"] if year < 2025 else g["q_total"]).dropna()
        n = int(round(0.005 * len(r)))
        p = g["price"].reindex(r.index)
        t = r.nsmallest(n).index
        rows.append({"year": year, "hours": n, "hours_with_data": int(len(r)),
                     "saved_per_kw": round(float(p[t].sum()) / 1000, 2),
                     "saved_net_of_average_per_kw": round(float((p[t] - p.mean()).sum()) / 1000, 2),
                     "priciest_hours_per_kw": round(float(p.nlargest(n).sum()) / 1000, 2),
                     "mean_price": round(float(p.mean()), 2)})
    return rows


def backed_reserves(h: pd.DataFrame) -> dict:
    """2026 room when each battery counts only for energy it held, unit by unit.

    Two jobs, two tests (headroom.batteries).  Batteries hold the reserve floor
    only as far as they had `ready` energy for it at that moment, over and above
    their present output; plant covers the rest.  Beyond the floor, batteries may serve the new load only with
    power they could have kept up for `serve` hours on top of what they did.
    Room is the largest flat load at a 0.5% curtailment budget.
    """
    path = PROC / "battery_backed.parquet"
    if not path.exists():
        return {}
    b = pd.read_parquet(path)
    c = quarter_hours()
    c["t"] = c["ts"].dt.floor("15min")
    d = c.merge(b, on="t", how="inner").dropna(subset=["b0", "rebuilt_nonbatt"])
    # the unit extract and the class totals must agree on plain power headroom
    check = float((d["b0"] - d["storage_head"]).abs().median())
    d["hour"] = d["ts"].dt.floor("h")
    out: dict = {"first": str(d["ts"].min()), "last": str(d["ts"].max()), "power_check_mw": round(check, 1),
                 "hours": int(d["hour"].nunique()), "floors": {}}

    def margin(floor: float, cold: bool, hold: float, serve: int | None) -> pd.Series:
        plant = d["rebuilt_nonbatt"] + (d["cold_available"] if cold else 0.0)
        r = d[f"r{hold}"]
        surplus = (r - floor).clip(lower=0)
        help_ = np.minimum(surplus, d[f"b{serve}"]) if serve else 0.0
        return (plant - (floor - r).clip(lower=0) + help_).groupby(d["hour"]).min()

    for floor in (EDGE, WHOLE):
        f = {}
        for cold in (True, False):
            power = (d["rebuilt_nonbatt"] + (d["cold_available"] if cold else 0.0) + d["b0"] - floor).groupby(d["hour"]).min()
            f["with_cold" if cold else "no_cold"] = {
                "by_power": round(M.headroom(power.values, 0.005)),
                **{f"hold{hold}_serve{serve or 0}": round(M.headroom(margin(floor, cold, hold, serve).values, 0.005))
                   for hold in (0.5, 1, 2) for serve in (None, 1, 2, 4)}}
        out["floors"][str(floor)] = f
    # the hours that matter: 100 tightest by power-counted total
    hourly = d.loc[d.groupby("hour")["rebuilt_total"].idxmin()].set_index("hour")
    tight = hourly.nsmallest(100, "rebuilt_total")
    out["tight"] = {k: round(float(tight[v].mean())) for k, v in
                    {"non_battery": "rebuilt_nonbatt", "power": "b0", "ready_half": "r0.5", "ready_1h": "r1", "ready_2h": "r2",
                     "sustain_1h": "b1", "sustain_2h": "b2", "sustain_4h": "b4", "stored": "stored"}.items()}
    # which hours are tight once a battery must have an hour of energy to count?
    totals = {"power": "b0", "ready_1h": "r1"}
    low = {k: (d["rebuilt_nonbatt"] + d[v]).groupby(d["hour"]).min() for k, v in totals.items()}
    sets = {k: x.nsmallest(100).index for k, x in low.items()}
    out["tight_shift"] = {
        "overlap": int(len(set(sets["power"]) & set(sets["ready_1h"]))),
        **{k: {"by_hour": {int(a): int(b) for a, b in pd.Series(ix.hour).value_counts().sort_index().items()},
               "mean": round(float(low[k][ix].mean())), "lowest": round(float(low[k].min())), "lowest_at": str(low[k].idxmin()),
               "hours_below_6500": int((low[k] < WHOLE).sum()), "hours_below_3000": int((low[k] < EDGE).sum()),
               "days_below_6500": int(pd.Index(low[k].index[low[k] < WHOLE].date).nunique())} for k, ix in sets.items()}}
    # an outside check: were those hours expensive too?
    price = h["price"]
    only = {"power_only": set(sets["power"]) - set(sets["ready_1h"]), "ready_only": set(sets["ready_1h"]) - set(sets["power"]),
            "both": set(sets["power"]) & set(sets["ready_1h"])}
    out["tight_shift"]["price"] = {**{k: round(float(price.reindex(sorted(v)).mean())) for k, v in only.items()},
                                   "all_hours": round(float(price.reindex(low["power"].index).mean()))}
    # what a load would have to bring: on-site battery hours that remove all curtailment
    bring = {}
    m2 = margin(WHOLE, True, 1, 2)
    for L in (1000, 2000, 3000, 5000):
        st = M.event_stats(m2, L)
        bring[str(L)] = {"rate": round(M.curtail_rate(m2.values, L), 5), "hours": st.hours, "events": st.n_events, "longest": st.max_h,
                         "battery_h_all": round(M.battery_hours_needed(m2.values, L, 0.0), 1),
                         "battery_h_99pct": round(M.battery_hours_needed(m2.values, L, 0.01 * M.curtail_rate(m2.values, L)), 1)}
    out["bring_your_own"] = bring
    return out


def battery_energy_2026(h: pd.DataFrame) -> dict:
    """What state of charge shows about the fleet's batteries in 2026."""
    g = h[(h.index.year == 2026) & _in_window(h.index) & h["u_storage_stored_mwh"].notna()]
    if len(g) < 24 * 30:
        return {}
    frac = g["u_storage_stored_mwh"] / g["u_storage_max_mwh"]
    daily_min = frac.resample("D").min().dropna()
    low_hour = frac.groupby(frac.index.date).idxmin().map(lambda t: t.hour)
    tight = g.nsmallest(100, "q_total")
    peak = g.loc["2026-07-22"] if "2026-07-22" in g.index.strftime("%Y-%m-%d") else None
    out = {
        "first": str(g.index.min()), "last": str(g.index.max()), "days": int(len(daily_min)),
        "fleet_energy_gwh": round(float(g["u_storage_max_mwh"].mean()) / 1000, 1),
        "fleet_power_gw": round(float(g["u_storage_hsl"].mean()) / 1000, 1),
        "fleet_energy_gwh_september": round(float(g.loc[g.index.month == 9, "u_storage_max_mwh"].mean()) / 1000, 1),
        "fleet_power_gw_september": round(float(g.loc[g.index.month == 9, "u_storage_hsl"].mean()) / 1000, 1),
        "lows_in_morning": int(((low_hour >= 6) & (low_hour <= 10)).sum()),
        "days_below_10pct": int((daily_min < 0.10).sum()), "days_below_20pct": int((daily_min < 0.20).sum()),
        "median_daily_low": round(float(daily_min.median()), 3),
        "usual_low_hour": int(low_hour.mode().iloc[0]),
        "tight_battery_headroom": round(float(tight["q_batt"].mean())),
        "tight_battery_stored": round(float(tight["q_stored"].mean())),
        "tight_battery_output": round(float(tight["u_storage_out"].mean())),
        "tight_stored_share": round(float((tight["u_storage_stored_mwh"] / tight["u_storage_max_mwh"]).mean()), 3),
    }
    # how long stored energy would last if output continued and the headroom were used too
    out["tight_hours_at_full_use"] = round(out["tight_battery_stored"] / max(out["tight_battery_output"] + out["tight_battery_headroom"], 1), 2)
    out["profile"] = None
    if peak is not None and len(peak) == 24:
        s = peak["u_storage_stored_mwh"] / peak["u_storage_max_mwh"]
        out["peak_day"] = {"date": "2026-07-22", "share_18": round(float(s.iloc[18]), 3), "share_22": round(float(s.iloc[22]), 3),
                           "gwh_18": round(float(peak["u_storage_stored_mwh"].iloc[18]) / 1000, 1),
                           "gwh_22": round(float(peak["u_storage_stored_mwh"].iloc[22]) / 1000, 1),
                           "output_20": round(float(peak["u_storage_out"].iloc[20]))}
        out["profile"] = {"stored_gwh": [round(float(v) / 1000, 2) for v in peak["u_storage_stored_mwh"]],
                          "output_gw": [round(float(v) / 1000, 2) for v in peak["u_storage_out"]],
                          "capacity_gwh": round(float(peak["u_storage_max_mwh"].mean()) / 1000, 1)}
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
    # 2026: no reported total, so tightness and the two non-generation parts come from the unit files
    g = h[(h.index.year == 2026) & h["q_total"].notna()]
    if len(g) > 24 * 200:
        d = g.nsmallest(100, "q_total")
        out["2026"] = {"tightest_100": {
            "thermal_spare": round(float(d["u_thermal_free"].mean())),
            "thermal_promised": round(float((d["u_thermal_head"] - d["u_thermal_free"]).mean())),
            "battery_spare": round(float(d["u_storage_free"].mean())),
            "battery_promised": round(float((d["u_storage_head"] - d["u_storage_free"]).mean())),
            "curtailed_wind_solar": round(float(d["u_irr_head"].mean())),
            "interruptible_load": round(float(d["u_load_as_up"].mean())),
            "offline_quick_start": round(float(d["u_thermal_offqs_hsl"].mean())),
            "reported_total": round(float(d["u_unit_total"].mean())),
            "thermal_running": round(float(d["u_thermal_out"].mean())),
            "thermal_online_capability": round(float(d["u_thermal_hsl"].mean())),
            "thermal_off_available": round(float(d["u_thermal_off_hsl"].mean())),
            "thermal_on_outage": round(float(d["u_thermal_outage_hsl"].mean())),
            "battery_power_online": round(float(d["u_storage_hsl"].mean())),
            "battery_output": round(float(d["u_storage_out"].mean())),
            "battery_share_of_reported": round(float(d["u_storage_head"].mean() / d["u_unit_total"].mean()), 4),
            "battery_and_load_share_of_reported": round(float((d["u_storage_head"] + d["u_load_as_up"]).mean() / d["u_unit_total"].mean()), 4),
        }, "hours": int(len(g)), "first": str(g.index.min()), "last": str(g.index.max()), "from_unit_files": True}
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
    ready = pd.Series(np.nan, index=h.index)
    path = PROC / "battery_backed.parquet"
    if path.exists():   # plant (running or available) plus battery power with an hour of energy behind it
        c = quarter_hours()
        c["t"] = c["ts"].dt.floor("15min")
        d = c.merge(pd.read_parquet(path)[["t", "r1"]], on="t").dropna(subset=["r1"])
        ready = (d["rebuilt_nonbatt"] + d["cold_available"] + d["r1"]).groupby(d["ts"].dt.floor("h")).min().reindex(h.index)
    for year in range(2015, 2027):
        k = h.index.year == year
        idx = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
        hh, mm = h[k].reindex(idx), m[k].reindex(idx)
        years[str(year)] = {
            "reserve": _b64(mm["reserve"].values, 10), "peak": _b64(mm["peak_pooled"].values, 10),
            "spare_all": _b64(mm["spare_all"].values, 10), "spare_thermal": _b64(mm["spare_thermal"].values, 10),
            "spare_online": _b64(mm["spare_online"].values, 10),
            "price": _b64(hh["price"].values, 1),
        }
        if year >= 2024:
            years[str(year)]["rebuilt"] = _b64(hh["q_total"].values, 10)
        if year == 2026:
            years["2026"]["ready"] = _b64(ready[k].reindex(idx).values, 10)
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
        "y2026": year_2026(h, m),
        "battery_energy": battery_energy_2026(h),
        "backed": backed_reserves(h),
        "billing_peaks": billing_peaks(h),
        "flexibility_value": flexibility_value(h),
        "location": location_in_tight_hours(h),
        "priciest": priciest_hours_by_clock(h),
        "postage_stamp": {str(k): v for k, v in POSTAGE_STAMP.items()},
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
