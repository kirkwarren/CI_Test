"""How much battery reserve has energy behind it, counted battery by battery.

ERCOT's disclosure gives each battery's power limit and, from December 6, 2025,
its state of charge.  For every quarter hour and every duration H this module
asks: how much EXTRA power could this unit have sustained for the next H hours,
on top of what it actually went on to do?

    extra_i(t, H) = min over s in [t, t+H] of
                    min( power headroom_i(s),  stored energy_i(s) / H )

Taking the lowest stored energy over the window means energy the unit later used
itself is never counted twice.  This is the test for a LOAD that leans on
batteries.  A RESERVE has a lighter test: if it were called on now, the unit
could drop what it had planned for later.  But it must keep up what it is
delivering now, because that output is already serving load, so the stored
energy has to cover both:

    ready_i(t, H) = max(0, min( power limit_i(t),  stored energy_i(t) / H ) - output_i(t))

Units are summed after the minimum in both, so a full battery cannot lend
energy to an empty one.  H = 0 is plain power headroom, the way a reserve total
counts it.

Run:  python -m headroom.batteries      (needs the per-unit cache built by composition)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .composition import RTC_ONLINE, UNITS, ROOT

OUT = ROOT / "data" / "processed" / "battery_backed.parquet"
HOURS = (0, 1, 2, 4)
READY_HOURS = (0.5, 1, 2)
STEP_MIN = 15


def forward_min(a: np.ndarray, steps: int) -> np.ndarray:
    """Row-wise minimum of a[t .. t+steps] down axis 0; the window shortens at the end. NaN propagates as NaN."""
    out = a.copy()
    for k in range(1, steps + 1):
        shifted = np.full_like(a, np.inf)
        shifted[:-k] = a[k:]
        out = np.minimum(out, shifted)
    return out


def sustained_extra(headroom: np.ndarray, stored: np.ndarray, hours: float, step_h: float = STEP_MIN / 60) -> np.ndarray:
    """Extra MW each unit (columns) could hold for `hours` from each time (rows)."""
    if hours == 0:
        return headroom
    steps = int(round(hours / step_h))
    return np.minimum(forward_min(headroom, steps), forward_min(stored, steps) / hours)


def ready(headroom: np.ndarray, output: np.ndarray, stored: np.ndarray, hours: float) -> np.ndarray:
    """Extra MW each unit could deliver for `hours` if called on now, while keeping up its present output."""
    return np.clip(np.minimum(headroom + output, stored / hours) - output, 0.0, None)


def load_units(first: str | None = None, last: str | None = None) -> dict[str, pd.DataFrame]:
    """Per-unit headroom and stored energy as time x unit tables on a regular 15-minute grid."""
    files = sorted(p for p in Path(UNITS).glob("*.parquet")
                   if (first is None or p.stem >= first) and (last is None or p.stem <= last))
    parts = []
    for p in files:
        u = pd.read_parquet(p, columns=["ts", "unit", "status", "hsl", "bp", "soc", "soc_min", "soc_max"])
        u["unit"] = u["unit"].astype(str)
        on = u["status"].astype(str).isin(RTC_ONLINE)
        u["dis"] = u["bp"].clip(lower=0).where(on, 0.0)
        u["head"] = (u["hsl"] - u["bp"].clip(lower=0)).clip(lower=0).where(on, 0.0)
        u["stored"] = (u["soc"] - u["soc_min"]).clip(lower=0).where(on, 0.0)
        u["cap"] = u["soc_max"].where(on, 0.0)
        u["t"] = u["ts"].dt.floor(f"{STEP_MIN}min")
        parts.append(u[["t", "unit", "head", "dis", "stored", "cap"]])
    d = pd.concat(parts, ignore_index=True)
    grid = pd.date_range(d["t"].min(), d["t"].max(), freq=f"{STEP_MIN}min")
    out = {}
    for c in ("head", "dis", "stored", "cap"):
        w = d.pivot_table(index="t", columns="unit", values=c, aggfunc="first").reindex(grid)
        # a unit absent from a run that did happen has nothing to offer; a missing run stays missing
        have = d.groupby("t").size().reindex(grid).notna().values
        w.loc[have] = w.loc[have].fillna(0.0)
        out[c] = w.astype("float32")
    return out


def build() -> pd.DataFrame:
    u = load_units(first="2025-12-06")     # state of charge starts here
    # bridge short holes (a missed run, or the hour the clocks skip in March) so they do not blank the hours before
    head, dis, stored = (u[c].interpolate(limit=4, limit_area="inside").to_numpy(copy=True) for c in ("head", "dis", "stored"))
    df = pd.DataFrame(index=u["head"].index)
    for h in HOURS:
        df[f"b{h}"] = np.nansum(sustained_extra(head, stored, h), axis=1, dtype="float64")
    for h in READY_HOURS:
        df[f"r{h}"] = np.nansum(ready(head, dis, stored, h), axis=1, dtype="float64")
    df["output"] = np.nansum(dis, axis=1, dtype="float64")
    known = ~np.isnan(head).all(axis=1)
    df["stored"] = np.nansum(stored, axis=1, dtype="float64")
    df["cap"] = np.nansum(u["cap"].values, axis=1, dtype="float64")
    df["units"] = (head > 0).sum(axis=1)
    df.loc[~known] = np.nan
    df.index.name = "t"
    df = df.round(1)
    df.reset_index().to_parquet(OUT, index=False, compression="zstd")
    return df


if __name__ == "__main__":
    d = build()
    print(d.shape, d.index.min(), d.index.max(), "missing", int(d.b0.isna().sum()))
    print(d[["b0", "r0.5", "r1", "r2", "b1", "b2", "stored"]].describe(percentiles=[.01, .05, .5]).round(0).to_string())
