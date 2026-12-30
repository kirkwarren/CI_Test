"""Does top-of-book imbalance pay after fees and delay? A test of the core claim
in an X article on building a high-frequency trading system.

Reads every deribit_quotes_*/deribit_trades_* pair in the given folders. Rules
fixed before the first run:
  * a decision every 5 seconds; strong imbalance means 90%+ of size on one side
  * taking: cross the spread after a delay, leave by crossing back 10s later
  * making: join the back of the queue after 100ms, wait up to 10s, never skip
    ahead when others cancel; judged by the mid price after the fill
The plan was 28 sample days, one observation each. The free source reached its
transfer limit after one, so each 15-minute block is an observation instead.
Run: python scripts/orderbook.py <folder> [<folder> ...]    (or --selftest)
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

MS, SEC = 1_000, 1_000_000  # timestamps are microseconds
STEP, HOLD, WAIT, STRONG = 5 * SEC, 10 * SEC, 10 * SEC, 0.9
DELAYS = (0, 10, 100, 1000)
MARKS = (1, 10, 60)
BLOCK = 900 * SEC
TAKER, MAKER = 3.5, 1.5  # bp, from the exchange's public API on 2026-12-30


def load(quotes):
    q = pd.read_csv(quotes, usecols=["timestamp", "ask_amount", "ask_price", "bid_price", "bid_amount"]).dropna()
    t = pd.read_csv(str(quotes).replace("_quotes_", "_trades_"), usecols=["timestamp", "side", "price", "amount"])
    q = q[(q.bid_price < q.ask_price) & (q.bid_amount > 0) & (q.ask_amount > 0)].sort_values("timestamp", kind="stable")
    t = t.sort_values("timestamp", kind="stable")
    return {k: q[k].to_numpy() for k in q}, {"timestamp": t.timestamp.to_numpy(), "sell": (t.side == "sell").to_numpy(), "buy": (t.side == "buy").to_numpy(), "price": t.price.to_numpy(), "amount": t.amount.to_numpy()}


def study(q, t):
    """One day. All results are in basis points."""
    ts = q["timestamp"]
    at = lambda when: np.searchsorted(ts, when, side="right") - 1  # last quote known then
    grid = np.arange(ts[0] + STEP, ts[-1] - 130 * SEC, STEP)
    now = at(grid)
    mid = (q["bid_price"] + q["ask_price"]) / 2
    imb = q["bid_amount"] / (q["bid_amount"] + q["ask_amount"])
    I, m0 = imb[now], mid[now]
    out = {"spread": ((q["ask_price"] - q["bid_price"])[now] / m0).mean() * 1e4}
    side = np.where(I >= STRONG, 1, np.where(I <= 1 - STRONG, -1, 0))
    on = side != 0
    out["strong"] = on.mean()
    out["signals"] = on.sum()
    for h in MARKS:
        move = mid[at(grid + h * SEC)] / m0 - 1
        out[f"move{h}"] = (side * move)[on].mean() * 1e4
        out[f"right{h}"] = np.nan if not (np.abs(move[on]) > 0).any() else ((side * move)[on & (move != 0)] > 0).mean()
    for d in DELAYS:
        a, b = at(grid[on] + d * MS), at(grid[on] + d * MS + HOLD)
        s = side[on]
        buy = np.where(s > 0, q["ask_price"][a], q["bid_price"][a])
        sell = np.where(s > 0, q["bid_price"][b], q["ask_price"][b])
        out[f"take{d}"] = (s * (sell / buy - 1)).mean() * 1e4
    tt = t["timestamp"]
    start = grid + 100 * MS
    a = at(start)
    lo, hi = np.searchsorted(tt, start, side="right"), np.searchsorted(tt, start + WAIT, side="right")
    for name, sgn, px, size, hits in (("bid", 1, q["bid_price"], q["bid_amount"], t["sell"]), ("ask", -1, q["ask_price"], q["ask_amount"], t["buy"])):
        filled = np.zeros(len(grid), dtype=np.int64)
        for k in range(len(grid)):
            if lo[k] == hi[k]:
                continue
            w = slice(lo[k], hi[k])
            p, h = t["price"][w], hits[w]
            P = px[a[k]]
            through = h & (sgn * (P - p) > 0)
            ours = np.cumsum(np.where(h & (p == P), t["amount"][w], 0.0)) > size[a[k]]
            f = through | ours
            if f.any():
                filled[k] = tt[lo[k] + int(np.argmax(f))]
        ok = filled > 0
        good = I >= 0.7 if sgn > 0 else I <= 0.3
        for h in MARKS:
            mark = sgn * (mid[at(filled + h * SEC)] / px[a] - 1) * 1e4
            out[f"{name}_all{h}"] = mark[ok].mean() if ok.any() else np.nan
            out[f"{name}_good{h}"] = mark[ok & good].mean() if (ok & good).any() else np.nan
        out[f"{name}_fill"] = ok.mean()
    for g in ("all", "good"):
        for h in MARKS:
            out[f"make_{g}{h}"] = np.nanmean([out[f"bid_{g}{h}"], out[f"ask_{g}{h}"]])
    out["fill"] = (out["bid_fill"] + out["ask_fill"]) / 2
    return out


def one(quotes):
    q, t = load(quotes)
    rows = []
    for a in np.arange(q["timestamp"][0], q["timestamp"][-1] - BLOCK // 2, BLOCK):
        w = slice(*np.searchsorted(q["timestamp"], (a, a + BLOCK + 130 * SEC)))
        v = slice(*np.searchsorted(t["timestamp"], (a, a + BLOCK + 130 * SEC)))
        rows.append(study({k: x[w] for k, x in q.items()}, {k: x[v] for k, x in t.items()}))
    hours = (q["timestamp"][-1] - q["timestamp"][0]) / 3600 / SEC
    return pd.DataFrame(rows), hours, len(q["timestamp"]), len(t["price"])


def selftest():
    n = 400
    ts = np.arange(n) * SEC + 1
    base = np.where(np.arange(n) < 200, 100.0, 101.0)
    q = {"timestamp": ts, "bid_price": base, "ask_price": base + 1, "bid_amount": np.where(np.arange(n) >= 195, 95.0, 50.0), "ask_amount": np.where(np.arange(n) >= 195, 5.0, 50.0)}
    none = {"timestamp": np.array([], dtype=np.int64), "sell": np.array([], bool), "buy": np.array([], bool), "price": np.array([]), "amount": np.array([])}
    r = study(q, none)
    assert r["fill"] == 0 and r["take0"] < 0  # one tick up only pays the spread
    # Resting bid at 100 with 50 ahead, placed at t=5.1s: 50 sold is not enough, 51 is.
    for amount, fill in ((50.0, False), (51.0, True)):
        t = {"timestamp": np.array([7 * SEC]), "sell": np.array([True]), "buy": np.array([False]), "price": np.array([100.0]), "amount": np.array([amount])}
        r = study(q, t)
        assert (r["bid_fill"] > 0) == fill and r["ask_fill"] == 0
        if fill:
            assert abs(r["bid_all1"] - 50) < 1e-6  # mid 100.5 against a fill at 100
    # Bending the future must not change what was known at the decision.
    late = {**q, "bid_amount": q["bid_amount"].copy()}
    late["bid_amount"][300:] = 1.0
    assert study(late, none)["strong"] == r["strong"]
    print("selftest ok")


def tstat(x):
    x = x.dropna()
    return x.mean() / x.std(ddof=1) * len(x) ** 0.5


def main(folders):
    files = sorted(f for d in folders for f in Path(d).glob("deribit_quotes_*.csv.gz"))
    L = ["# Order-book test: does imbalance pay?", "",
         "*A test of the main idea in an X article on building a high-frequency trading system, on Deribit's Bitcoin perpetual. Past quotes come from a [tardis.dev](https://tardis.dev) free sample, past trades and live data from Deribit's public API. Regenerate: `scripts/orderbook_fetch.py`, then `scripts/orderbook.py`.*", "",
         "Imbalance is the share of displayed size on the bid. The claim: when nearly all the size is on one side, the price moves away from it. One basis point (bp) is 0.01%.", "",
         f"Fees on this contract: {TAKER} bp to take, {MAKER} bp to make. **Taking in and out costs {2 * TAKER} bp. Making in and out costs {2 * MAKER} bp.**", ""]
    with ProcessPoolExecutor(4) as ex:
        found = list(ex.map(one, files))
    for f, (r, hours, nq, nt) in zip(files, found):
        c = lambda k: f"{r[k].mean():+.3f}"
        L += [f"## {f.name.split('_')[2]}", "", f"{hours:.1f} hours, {nq:,} quotes, {nt:,} trades, {len(r)} blocks. Average spread {r.spread.mean():.3f} bp. Imbalance was strong {r.strong.mean() * 100:.0f}% of the time: {int(r.signals.sum()):,} signals in {(r.signals > 0).sum()} blocks.", "",
              "| After strong imbalance | Mid price moves the predicted way | Right, when it moves | t across blocks |", "|---|---|---|---|"]
        L += [f"| {h}s later | {c(f'move{h}')} bp | {r[f'right{h}'].mean() * 100:.0f}% | {tstat(r[f'move{h}']):.1f} |" for h in MARKS]
        L += ["", "| Taking: cross the spread, leave after 10s | Before fees | After fees |", "|---|---|---|"]
        L += [f"| {d} ms delay | {c(f'take{d}')} bp | {r[f'take{d}'].mean() - 2 * TAKER:+.2f} bp |" for d in DELAYS]
        L += ["", f"| Making: rest an order ({r.fill.mean() * 100:.0f}% filled) | Mid vs fill price, 1s later | 10s | 60s | t at 10s |", "|---|---|---|---|---|"]
        L += [f"| {lab} | " + " | ".join(f"{c(f'make_{g}{h}')} bp" for h in MARKS) + f" | {tstat(r[f'make_{g}10']):.1f} |" for g, lab in (("all", "Every order"), ("good", "Only with imbalance on our side"))]
        L += ["", f"A maker needs at least {MAKER} bp here on each side just to cover fees.", ""]
    L += ["## Limits", "", f"1. {len(files)} sample{'s' if len(files) > 1 else ''}, {sum(x[1] for x in found):.0f} hours in all, on one contract. The plan was 28 days; the free source reached its transfer limit.",
          "2. Any 2026 sample was recorded live, where quotes arrive in slices of roughly 200 ms, so it cannot show the fastest moves.",
          "3. Results average the blocks equally, so a sample with few signals says little about the signal or about delay.",
          "4. Queue position is estimated from displayed size. Not a forecast or a recommendation.", ""]
    Path("ORDERBOOK.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    selftest() if sys.argv[1] == "--selftest" else main(sys.argv[1:])
