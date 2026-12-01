"""Headroom model: how much new load fits on the grid if it can step back sometimes.

The unit of analysis is a *margin* series m(t), in MW: how much additional
demand the system could have served in hour t before operating reserves fell
to a chosen floor.  A new load of size L running flat is asked to curtail
max(0, L - m(t)) in each hour, capped at L.  Everything else follows from that.

Three ways to estimate m(t), from most to least conservative:

  as_operated   reserves ERCOT actually had that hour (online + 30-minute
                offline), i.e. no generator behaves differently because the
                new load exists.
  recommit      generators that were online at some point within a window
                around t (default +-12 h) are assumed able to stay online.
                Capability = rolling max of (net load + online reserves).
  seasonal      the fleet can always serve the season's observed peak
                (the method used in Duke's "Rethinking Load Growth", 2025),
                on gross load or on net load.

Nothing here knows about ERCOT specifically; functions take arrays or Series.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

RATES = (0.001, 0.0025, 0.005, 0.01, 0.02, 0.05)


# ---------------------------------------------------------------- margins

def net_load(h: pd.DataFrame) -> pd.Series:
    """Load that dispatchable resources must serve: load minus wind and solar."""
    return h["load"] - h["gen_wind"].fillna(0) - h["gen_solar"].fillna(0)


def margin_as_operated(h: pd.DataFrame, floor: float, offline: bool = True) -> pd.Series:
    """Margin from reserves as they actually were (worst SCED interval in the hour)."""
    col = "rtotcap_min" if offline else "rtolcap_min"
    return h[col] - floor


def margin_recommit(h: pd.DataFrame, floor: float, window_h: int = 25, offline: bool = True) -> pd.Series:
    """Margin if anything on line within the window could have stayed on line.

    On-line capability in an hour is net load plus on-line reserves; the margin
    is the rolling maximum of that, minus net load.  It is never taken to be
    less than the as-operated margin.

    Use with care: the assumption is false exactly when it matters most.  When
    plants trip together (Winter Storm Uri), capability seen earlier in the
    window is gone, and this measure reports a large margin while load is being
    shed.  It is kept as a sensitivity, not as an estimate.
    """
    net = net_load(h)
    cap_on = net + h["rtolcap_min"]
    env = cap_on.rolling(window_h, center=True, min_periods=1).max()
    m = env - net
    if offline:
        m = np.maximum(m, h["rtotcap_min"])
    return m - floor


SEASONS = {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
           6: "summer", 7: "summer", 8: "summer", 9: "summer", 10: "fall", 11: "fall"}


def margin_seasonal(h: pd.DataFrame, net: bool = False, by: str = "season") -> pd.Series:
    """Margin against the peak the system served in the same season, month or year.

    Like any peak-based measure this knows nothing about outages: it reports
    ample margin during a winter storm in which load is being shed.
    """
    x = net_load(h) if net else h["load"]
    idx = h.index
    if by == "month":
        key = [idx.year, idx.month]
    elif by == "season":
        # winter spans the new year: Dec belongs to the following year's winter
        syear = idx.year + (idx.month == 12)
        key = [syear, idx.month.map(SEASONS)]
    elif by == "year":
        key = [idx.year]
    else:
        raise ValueError(by)
    peak = x.groupby(key).transform("max")
    return peak - x


def margin_pooled_peak(h: pd.DataFrame, first: int = 2016, last: int = 2024,
                       summer_months=(4, 5, 6, 7, 8, 9, 10)) -> pd.Series:
    """Margin against the highest summer and winter peaks of a multi-year window.

    This is the seasonal-peak method of Norris et al., "Rethinking Load Growth"
    (2025): two thresholds, the maximum summer and maximum non-summer hourly
    load over the whole window, applied to every year in it.  On a growing
    system the early years sit far below thresholds set by the late ones.
    """
    x = h.loc[(h.index.year >= first) & (h.index.year <= last), "load"].dropna()
    summer = x.index.month.isin(summer_months)
    hi_summer, hi_other = x[summer].max(), x[~summer].max()
    # thresholds come from the window; the margin is returned for every hour given
    allx = h["load"].dropna()
    thr = np.where(allx.index.month.isin(summer_months), hi_summer, hi_other)
    return pd.Series(thr - allx.values, index=allx.index)


# ---------------------------------------------------------------- curtailment

def curtailment(margin: np.ndarray, L: float) -> np.ndarray:
    """MW the new load must shed each period (0..L)."""
    return np.clip(L - np.asarray(margin, dtype=float), 0.0, L)


def curtail_rate(margin: np.ndarray, L: float) -> float:
    """Share of the new load's annual energy that is curtailed."""
    if L <= 0:
        return 0.0
    m = np.asarray(margin, dtype=float)
    m = m[~np.isnan(m)]
    return float(curtailment(m, L).mean() / L)


def headroom(margin: np.ndarray, rate: float, hi: float = 200_000.0) -> float:
    """Largest flat load (MW) whose curtailed-energy share stays at or below `rate`."""
    m = np.asarray(margin, dtype=float)
    m = m[~np.isnan(m)]
    if m.size == 0:
        return float("nan")
    # hours already below the floor are curtailed in full at any size
    if (m <= 0).mean() > rate:
        return 0.0
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if curtail_rate(m, mid) <= rate:
            lo = mid
        else:
            hi = mid
    return lo


def headroom_table(margin: pd.Series, rates=RATES) -> pd.DataFrame:
    """Headroom by calendar year and curtailment rate."""
    rows = {}
    for year, m in margin.groupby(margin.index.year):
        if m.notna().sum() < 24 * 300:
            continue
        rows[year] = {r: headroom(m.values, r) for r in rates}
    return pd.DataFrame(rows).T


# ---------------------------------------------------------------- events

@dataclass
class EventStats:
    n_events: int
    hours: float            # hours with any curtailment
    energy_share: float     # curtailed MWh / (L * hours in sample)
    mean_h: float
    p50_h: float
    p90_h: float
    max_h: float
    max_event_mwh_per_mw: float   # largest single event, in hours of full load


def events(margin: pd.Series, L: float, merge_gap_h: int = 0) -> pd.DataFrame:
    """One row per contiguous curtailment event for a load of size L.

    Events separated by `merge_gap_h` or fewer clear hours are merged, which is
    how an operator (or a battery that has not recharged) experiences them.
    """
    m = margin.dropna()
    c = pd.Series(curtailment(m.values, L), index=m.index)
    on = (c > 0).values
    if merge_gap_h > 0 and on.any():
        on = _close_gaps(on, merge_gap_h)
    if not on.any():
        return pd.DataFrame(columns=["start", "end", "hours", "mwh", "peak_mw", "depth"])
    # also break events where the timestamps are not consecutive hours
    # a one-hour hole (the skipped spring-forward hour) does not end an event
    gap = np.r_[True, np.diff(m.index.values).astype("timedelta64[h]").astype(int) > 2]
    start = on & (np.r_[True, ~on[:-1]] | gap)
    eid = np.cumsum(start)[on]
    g = pd.DataFrame({"ts": m.index[on], "c": c.values[on], "eid": eid}).groupby("eid")
    ev = pd.DataFrame({
        "start": g.ts.min(),
        "end": g.ts.max() + pd.Timedelta(hours=1),
        "hours": g.size().astype(float),
        "mwh": g.c.sum(),
        "peak_mw": g.c.max(),
    })
    ev["depth"] = ev.mwh / (L * ev.hours)  # average share of the load shed during the event
    return ev.reset_index(drop=True)


def _close_gaps(on: np.ndarray, gap: int) -> np.ndarray:
    out = on.copy()
    idx = np.flatnonzero(on)
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= gap + 1:
            out[a:b] = True
    return out


def event_stats(margin: pd.Series, L: float, merge_gap_h: int = 0) -> EventStats:
    ev = events(margin, L, merge_gap_h)
    n_h = margin.notna().sum()
    if ev.empty:
        return EventStats(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    return EventStats(
        n_events=len(ev),
        hours=float(ev.hours.sum()),
        energy_share=float(ev.mwh.sum() / (L * n_h)),
        mean_h=float(ev.hours.mean()),
        p50_h=float(ev.hours.median()),
        p90_h=float(ev.hours.quantile(0.9)),
        max_h=float(ev.hours.max()),
        max_event_mwh_per_mw=float(ev.mwh.max() / L),
    )


# ---------------------------------------------------------------- storage

def battery_coverage(margin: np.ndarray, L: float, energy_h: float, power_frac: float = 1.0,
                     rte: float = 0.85) -> dict:
    """Simulate a behind-the-meter battery that covers the load's curtailment.

    The battery (power = power_frac * L, energy = energy_h * L MWh) discharges to
    carry the load through curtailment and recharges from the grid only with
    margin the grid has left over after serving the full load.  Starts full.

    Returns the share of curtailed energy and of curtailed hours it covers.
    """
    m = np.asarray(margin, dtype=float)
    known = ~np.isnan(m)
    cap = energy_h * L
    p = power_frac * L
    soc = cap
    # hours with no data: the load neither curtails nor recharges
    need = np.where(known, np.clip(L - np.nan_to_num(m), 0.0, L), 0.0)
    spare = np.where(known, np.clip(np.nan_to_num(m) - L, 0.0, None), 0.0)
    unserved = 0.0
    unserved_hours = 0
    eta = np.sqrt(rte)
    for i in range(m.size):
        n = need[i]
        if n > 0:
            d = min(n, p, soc * eta)
            soc -= d / eta
            if n - d > 1e-9:
                unserved += n - d
                unserved_hours += 1
        elif soc < cap:
            ch = min(p, spare[i], (cap - soc) / eta)
            soc += ch * eta
    total = need.sum()
    hours = int((need > 0).sum())
    return {
        "energy_covered": 1.0 if total == 0 else 1 - unserved / total,
        "hours_covered": 1.0 if hours == 0 else 1 - unserved_hours / hours,
        "residual_rate": unserved / (L * max(int(known.sum()), 1)),
        "residual_hours": unserved_hours,
    }


def battery_hours_needed(margin: np.ndarray, L: float, target_residual_rate: float = 0.0,
                         max_h: float = 200.0, **kw) -> float:
    """Smallest battery duration (hours at full load) that leaves at most the target curtailment."""
    if battery_coverage(margin, L, max_h, **kw)["residual_rate"] > target_residual_rate + 1e-12:
        return float("inf")
    lo, hi = 0.0, max_h
    for _ in range(22):
        mid = (lo + hi) / 2
        if battery_coverage(margin, L, mid, **kw)["residual_rate"] <= target_residual_rate + 1e-12:
            hi = mid
        else:
            lo = mid
    return hi


# ---------------------------------------------------------------- fleet batteries, limited by energy

def fleet_battery_curtailment(thermal: np.ndarray, battery_power: np.ndarray, stored_mwh: np.ndarray,
                              L: float, step_h: float = 1.0, rte: float = 0.85, lookahead: int = 24) -> np.ndarray:
    """Curtailment of a flat load L when the grid's batteries may help, but only with energy they hold.

    Each period the load first uses spare thermal capacity.  What is left may be
    drawn from the fleet's spare battery power, as long as the energy is really
    there.  Everything the batteries actually did is held fixed, so energy this
    load takes now must not be energy the fleet went on to use: the draw is
    limited by the lowest stored energy over the next `lookahead` periods, less
    whatever this load has already drawn and not yet put back.  The debt is
    repaid, with round-trip losses, whenever thermal capacity is spare after
    serving the load.

    thermal        spare thermal capacity each period, MW
    battery_power  spare battery power each period, MW
    stored_mwh     fleet energy available to this load each period, MWh
    Returns curtailed MW per period.  Periods with missing data curtail nothing
    and carry the debt forward unchanged.
    """
    th = np.asarray(thermal, dtype=float)
    pb = np.asarray(battery_power, dtype=float)
    st = np.asarray(stored_mwh, dtype=float)
    # lowest stored energy from each period to `lookahead` periods ahead
    floor_ahead = pd.Series(np.nan_to_num(st, nan=np.inf)[::-1]).rolling(lookahead + 1, min_periods=1).min().values[::-1]
    out = np.zeros(th.size)
    debt = 0.0
    for i in range(th.size):
        if np.isnan(th[i]) or np.isnan(pb[i]) or np.isnan(st[i]):
            continue
        need = min(L, max(0.0, L - th[i]))
        if need > 0:
            energy_left = max(0.0, floor_ahead[i] - debt)
            draw = min(need, max(pb[i], 0.0), energy_left / step_h)
            debt += draw * step_h
            out[i] = need - draw
        elif debt > 0:
            repay = min(th[i] - L, debt / (step_h * rte))
            debt -= repay * step_h * rte
    return out


def headroom_energy_limited(thermal, battery_power, stored_mwh, rate: float, hi: float = 100_000.0, **kw) -> float:
    """Largest flat load whose curtailed-energy share stays within `rate`, batteries limited by stored energy."""
    th = np.asarray(thermal, dtype=float)
    known = ~(np.isnan(th) | np.isnan(np.asarray(battery_power, dtype=float)) | np.isnan(np.asarray(stored_mwh, dtype=float)))
    n = int(known.sum())
    if n == 0:
        return float("nan")

    def share(L: float) -> float:
        return fleet_battery_curtailment(thermal, battery_power, stored_mwh, L, **kw).sum() / (L * n)

    lo = 0.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if share(mid) <= rate:
            lo = mid
        else:
            hi = mid
    return lo
