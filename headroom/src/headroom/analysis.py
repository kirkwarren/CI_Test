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
EDGE, WHOLE = 3000, 6500          # the two named reserve standards
RESERVE_YEARS = range(2015, 2026)  # reserve data: Jan 2015 - Dec 4 2025
WEEK = 169                         # hours in the +-3.5 day recommitment window


# ---------------------------------------------------------------- inputs

def load_hourly() -> pd.DataFrame:
    h = pd.read_parquet(PROC / "hourly.parquet").set_index("ts").sort_index()
    p = pd.read_parquet(PROC / "prices.parquet").set_index("ts")
    h["price"] = p["rtm_hb_hubavg"].reindex(h.index)
    h["price_da"] = p["dam_hb_hubavg"].reindex(h.index)
    for z in ("west", "north", "south", "houston"):
        h[f"price_lz_{z}"] = p[f"rtm_lz_{z}"].reindex(h.index)
    h["net"] = M.net_load(h)
    h["storage_idle"] = storage_idle(h)
    return h


def storage_idle(h: pd.DataFrame, window_h: int = 24 * 60) -> pd.Series:
    """Rough estimate of battery power that is online but not discharging.

    ERCOT's fuel-mix "Other" category is almost entirely battery discharge from
    2021 on.  The trailing 60-day maximum of it is a stand-in for the fleet's
    usable power; whatever is not discharging in an hour is 'idle'.  This is
    used only for a pessimistic sensitivity that assumes idle batteries are
    empty and cannot serve a new load at all.
    """
    dis = h["gen_other"].clip(lower=0).fillna(0)
    fleet = dis.rolling(window_h, min_periods=24).max()
    idle = (fleet - dis).clip(lower=0)
    idle[h.index.year < 2021] = 0.0
    return idle.fillna(0.0)


def raw_margins(h: pd.DataFrame) -> pd.DataFrame:
    """Reserve-based margins before any floor is subtracted, plus seasonal-peak margins."""
    m = pd.DataFrame(index=h.index)
    m["online"] = h["rtolcap_min"]
    m["asop"] = h["rtotcap_min"]
    m["week"] = M.margin_recommit(h, 0.0, WEEK)
    m["blind"] = h["rtotcap_min"] - h["storage_idle"]
    m["peak_gross"] = M.margin_seasonal(h, net=False, by="year")
    m["peak_net"] = M.margin_seasonal(h, net=True, by="year")
    m["peak_gross_season"] = M.margin_seasonal(h, net=False, by="season")
    has = h["rtotcap_min"].notna()
    for c in ("online", "asop", "week", "blind"):
        m.loc[~has, c] = np.nan
    return m


# ---------------------------------------------------------------- pieces

def system_context(h: pd.DataFrame) -> list[dict]:
    rows = []
    for year, g in h.groupby(h.index.year):
        r = g["rtotcap_min"].dropna()
        rows.append({
            "year": int(year),
            "hours": int(len(g)),
            "reserve_hours": int(len(r)),
            "peak_load": round(float(g["load"].max())),
            "peak_load_at": str(g["load"].idxmax()),
            "mean_load": round(float(g["load"].mean())),
            "peak_net": round(float(g["net"].max())),
            "peak_net_at": str(g["net"].idxmax()),
            "wind_mean": round(float(g["gen_wind"].mean())),
            "solar_mean": round(float(g["gen_solar"].mean())),
            "solar_max": round(float(g["gen_solar"].max())),
            "storage_max": round(float(g["gen_other"].max())) if year >= 2021 else 0,
            "reserve_p001": round(float(r.quantile(0.001))) if len(r) else None,
            "reserve_p01": round(float(r.quantile(0.01))) if len(r) else None,
            "reserve_p50": round(float(r.quantile(0.5))) if len(r) else None,
            "reserve_min": round(float(r.min())) if len(r) else None,
            "price_mean": round(float(g["price"].mean()), 2),
            "price_max": round(float(g["price"].max())),
            "load_fwest_mean": round(float(g["load_fwest"].mean())),
        })
    return rows


def headroom_tables(m: pd.DataFrame) -> dict:
    out: dict = {}
    for method in ("online", "asop", "week", "blind"):
        out[method] = {}
        for floor in FLOORS:
            t = M.headroom_table(m[method] - floor)
            out[method][str(floor)] = {str(y): {str(r): round(v) for r, v in row.items()} for y, row in t.iterrows()}
    for method in ("peak_gross", "peak_net", "peak_gross_season"):
        t = M.headroom_table(m[method])
        out[method] = {"0": {str(y): {str(r): round(v) for r, v in row.items()} for y, row in t.iterrows()}}
    return out


def event_profile(margin: pd.Series, price: pd.Series, rate: float) -> dict | None:
    """Everything about how curtailment looks for a load sized to `rate` in one year."""
    mv = margin.dropna()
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
        "event_h_median": float(ev.hours.median()),
        "event_h_p90": float(ev.hours.quantile(0.9)),
        "event_h_max": float(ev.hours.max()),
        "longest_event_start": str(ev.loc[ev.hours.idxmax(), "start"]),
        "biggest_event_full_load_hours": round(float(ev.mwh.max() / L), 2),
        "share_summer": round(float(season.get("summer", 0)), 3),
        "share_winter": round(float(season.get("winter", 0)), 3),
        "share_shoulder": round(float(season.get("spring", 0) + season.get("fall", 0)), 3),
        "peak_hour_beginning": int(hod.idxmax()),
        "hour_of_day": [round(float(x), 4) for x in hod],
        "battery_h_all": round(M.battery_hours_needed(mv.values, L, 0.0), 2),
        "battery_h_95pct": round(M.battery_hours_needed(mv.values, L, rate * 0.05), 2),
        "price_when_curtailed": round(float((pr * c).sum() / c.sum()), 1),
        "price_mean": round(float(pr.mean()), 1),
        "energy_cost_avoided_share": round(float((pr * c).sum() / (pr * L).sum()), 4),
    }


def event_profiles(m: pd.DataFrame, h: pd.DataFrame) -> dict:
    out: dict = {}
    for method in ("asop", "blind", "week"):
        for floor in (EDGE, WHOLE):
            for rate in (0.0025, 0.005, 0.01):
                key = f"{method}|{floor}|{rate}"
                out[key] = {}
                for year in RESERVE_YEARS:
                    k = m.index.year == year
                    prof = event_profile(m.loc[k, method] - floor, h.loc[k, "price"], rate)
                    if prof:
                        out[key][str(year)] = prof
    return out


def heatmaps(m: pd.DataFrame) -> dict:
    """Share of the year's 100 tightest hours falling in each month x hour-of-day cell."""
    out = {}
    eras = {"2015-2019": (2015, 2019), "2020-2022": (2020, 2022), "2023-2025": (2023, 2025)}
    for name, (a, b) in eras.items():
        grid = np.zeros((12, 24))
        for year in range(a, b + 1):
            s = m.loc[m.index.year == year, "asop"].dropna()
            tight = s.nsmallest(100).index
            for t in tight:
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
            "uri_hours": round(float(df[df.uri].hours.sum()), 1),
        }
    low = s[s["prc"] < 2500]
    # isolated single-interval dips are frequency events, not sustained shortage
    low = low.assign(step=step[low.index], short=(2500 - low["prc"]) * step[low.index])
    day = low.groupby(low["sced_ts"].dt.date).agg(intervals=("prc", "size"), min_prc=("prc", "min"),
                                                 first=("sced_ts", "min"), last=("sced_ts", "max"),
                                                 hours=("step", "sum"), mwh=("short", "sum"))
    for d, r in day.iterrows():
        out["days"].append({"date": str(d), "intervals": int(r.intervals), "min_prc": round(r.min_prc),
                            "minutes": round(r.hours * 60), "shortfall_mwh": round(r.mwh),
                            "first": r["first"].strftime("%H:%M"), "last": r["last"].strftime("%H:%M")})
    out["years_covered"] = f"{s.sced_ts.min().date()} to {s.sced_ts.max().date()}"
    return out


def coincident_peaks(h: pd.DataFrame) -> list[dict]:
    """For each summer month: the gross-load peak hour (4CP proxy) versus the tightest hour."""
    rows = []
    for (year, month), g in h.groupby([h.index.year, h.index.month]):
        if month not in (6, 7, 8, 9):
            continue
        cp = g["load"].idxmax()
        npk = g["net"].idxmax()
        r = g["rtotcap_min"]
        row = {"year": int(year), "month": int(month), "cp_hour": int(cp.hour), "cp_day": int(cp.day),
               "cp_load": round(float(g["load"].max())), "net_peak_hour": int(npk.hour), "net_peak_day": int(npk.day),
               "net_at_cp": round(float(g.loc[cp, "net"])), "net_peak": round(float(g["net"].max()))}
        if r.notna().sum() > 600:
            tight = r.idxmin()
            row.update({
                "tight_hour": int(tight.hour), "tight_day": int(tight.day),
                "reserve_at_cp": round(float(r[cp])), "reserve_at_net_peak": round(float(r[npk])),
                "reserve_min": round(float(r.min())),
                "cp_tightness_rank": int((r < r[cp]).sum()) + 1,
                "net_peak_tightness_rank": int((r < r[npk]).sum()) + 1,
                "hours_in_month": int(r.notna().sum()),
            })
        rows.append(row)
    return rows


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
            "tight_morning_5_8": float(((tight.hour >= 5) & (tight.hour <= 8)).mean()),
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
            "over_250": int((lam > 250).sum()), "over_1000": int((lam > 1000).sum()), "over_4000": int((lam > 4000).sum()),
            "max": round(float(lam.max())),
            "mean_load": round(float(g["load"].mean())), "net_p999": round(float(g["net"].quantile(0.999))),
            "storage_max": round(float(g["gen_other"].max())),
        })
    return rows


def zone_prices(h: pd.DataFrame) -> list[dict]:
    rows = []
    for year, g in h.groupby(h.index.year):
        row = {"year": int(year)}
        for z in ("west", "north", "south", "houston"):
            p = g[f"price_lz_{z}"].dropna()
            row[z] = {"mean": round(float(p.mean()), 2), "negative_share": round(float((p < 0).mean()), 4)}
        rows.append(row)
    return rows


def price_concentration(h: pd.DataFrame) -> list[dict]:
    """Share of a flat load's annual energy bill that falls in its most expensive hours."""
    rows = []
    for year, g in h.groupby(h.index.year):
        p = g["price"].dropna().sort_values(ascending=False)
        tot = p.sum()
        row = {"year": int(year), "mean": round(float(p.mean()), 2)}
        for share in (0.001, 0.005, 0.01, 0.02, 0.05):
            n = max(1, int(round(share * len(p))))
            row[f"top_{share}"] = round(float(p.iloc[:n].sum() / tot), 4)
        rows.append(row)
    return rows


def battery_curves(m: pd.DataFrame) -> dict:
    """Residual curtailment as a function of battery duration, for loads sized to 0.5% and 1%."""
    durations = [0, 0.5, 1, 2, 3, 4, 6, 8, 12]
    out = {"durations": durations, "curves": {}}
    for floor in (EDGE, WHOLE):
        for rate in (0.005, 0.01):
            for year in RESERVE_YEARS:
                mv = (m.loc[m.index.year == year, "asop"] - floor).dropna().values
                L = M.headroom(mv, rate)
                if L <= 0:
                    continue
                res = [M.battery_coverage(mv, L, d)["residual_rate"] for d in durations]
                out["curves"][f"{floor}|{rate}|{year}"] = [round(x, 6) for x in res]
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
            "asop": _b64(mm["asop"].values, 10), "week": _b64(mm["week"].values, 10),
            "blind": _b64(mm["blind"].values, 10), "peak": _b64(mm["peak_gross"].values, 10),
            "load": _b64(hh["load"].values, 10), "net": _b64(hh["net"].values, 10),
            "price": _b64(hh["price"].values, 1),
        }
    return {"scale_mw": 10, "nan": -32768, "years": years}


# ---------------------------------------------------------------- driver

def run() -> dict:
    OUT.mkdir(exist_ok=True)
    h = load_hourly()
    m = raw_margins(h)
    sced = pd.read_parquet(PROC / "sced.parquet")
    res = {
        "meta": {
            "load_range": [str(h.index.min()), str(h.index.max())],
            "reserve_range": [str(h["rtotcap_min"].dropna().index.min()), str(h["rtotcap_min"].dropna().index.max())],
            "floors": list(FLOORS), "rates": list(M.RATES), "edge": EDGE, "whole": WHOLE,
            "sced_intervals": int(len(sced)),
        },
        "context": system_context(h),
        "headroom": headroom_tables(m),
        "events": event_profiles(m, h),
        "heatmaps": heatmaps(m),
        "emergency": emergency_record(sced),
        "coincident_peaks": coincident_peaks(h),
        "peak_alignment": peak_alignment(h),
        "stress_hours": stress_hours(h),
        "zone_prices": zone_prices(h),
        "price_concentration": price_concentration(h),
        "battery": battery_curves(m),
    }
    (OUT / "results.json").write_text(json.dumps(res, indent=1))
    (OUT / "explorer.json").write_text(json.dumps(explorer_bundle(h, m)))
    site = ROOT / "site"
    for name in ("results.json", "explorer.json"):  # the page fetches these by relative URL
        (site / name).write_bytes((OUT / name).read_bytes())
    return res


if __name__ == "__main__":
    r = run()
    print("wrote", OUT / "results.json", "and explorer.json")
    hd = r["headroom"]
    for method in ("asop", "blind", "week", "peak_gross"):
        fl = "0" if method.startswith("peak") else str(EDGE)
        print(method, {y: round(v["0.005"] / 1000, 1) for y, v in hd[method][fl].items()})
