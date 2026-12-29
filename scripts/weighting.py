"""Challenge the allocation's core weights with skfolio, and check our maths.

Fixed before the first run: the seven core and diversifier ETFs, weights from
the prior 752 days, reset every 21 days, 10bps per unit traded.
Setup: python3 -m venv <dir> && <dir>/bin/pip install -r scripts/requirements-research.txt
Run from the project root: <dir>/bin/python scripts/weighting.py
"""
import json
import subprocess
import numpy as np
import pandas as pd
from skfolio import RiskMeasure
from skfolio.moments import LedoitWolf
from skfolio.optimization import EqualWeighted, HierarchicalRiskParity, InverseVolatility, MeanRisk, ObjectiveFunction, RiskBudgeting
from skfolio.prior import EmpiricalPrior

CORE, DIV = ["SPY", "QQQ", "EFA", "EEM", "IWM"], ["TLT", "GLD"]
NAMES = CORE + DIV
TRAIN, STEP, COST = 752, 21, 0.001

px = pd.DataFrame({s: pd.read_csv(f"data/history/{s}.csv", index_col=0, parse_dates=True)["close"] for s in NAMES}).dropna()
R = px.pct_change().dropna()


def live(x):
    """The project's sleeves (55% core, 25% diversifiers), rescaled to 100%."""
    w = np.zeros(len(NAMES))
    for names, sleeve in ((CORE, 0.55), (DIV, 0.25)):
        k = [NAMES.index(s) for s in names]
        inv = 1 / x.iloc[:, k].std().to_numpy()
        w[k] = sleeve * inv / inv.sum()
    return w / w.sum()


shrunk = EmpiricalPrior(covariance_estimator=LedoitWolf())
MODELS = {
    "Ours: 55/25 sleeves, inverse volatility": live,
    "Equal weight": lambda x: EqualWeighted().fit(x).weights_,
    "Inverse volatility, no sleeves": lambda x: InverseVolatility().fit(x).weights_,
    "Equal risk contribution": lambda x: RiskBudgeting(risk_measure=RiskMeasure.VARIANCE).fit(x).weights_,
    "Hierarchical risk parity": lambda x: HierarchicalRiskParity(risk_measure=RiskMeasure.VARIANCE).fit(x).weights_,
    "Minimum variance (shrunk covariance)": lambda x: MeanRisk(prior_estimator=shrunk).fit(x).weights_,
}


def run(rule):
    w, out = np.zeros(len(NAMES)), []
    for i in range(TRAIN, len(R)):
        fee = 0.0
        if (i - TRAIN) % STEP == 0:
            t = np.asarray(rule(R.iloc[i - TRAIN:i]))
            fee, w = np.abs(t - w).sum() * COST, t
        r = R.iloc[i].to_numpy()
        g = float(w @ r)
        out.append(g - fee)
        w = w * (1 + r) / (1 + g)
    return np.array(out)


def stats(r):
    e = np.cumprod(1 + r)
    top = np.maximum.accumulate(np.concatenate([[1.0], e]))[1:]
    return e[-1] ** (252 / len(r)) - 1, r.std(ddof=1) * 252**0.5, r.mean() / r.std(ddof=1) * 252**0.5, (e / top - 1).min()


res = {k: run(v) for k, v in MODELS.items()}
ours = res["Ours: 55/25 sleeves, inverse volatility"]


def sharpe_gap(r, n=4000, block=21):
    """95% range of the Sharpe difference, resampling 21-day blocks."""
    rng, T = np.random.default_rng(7), len(r)
    at = (rng.integers(0, T, (n, T // block + 1))[:, :, None] + np.arange(block)).reshape(n, -1)[:, :T] % T
    s = lambda x: x[at].mean(1) / x[at].std(1) * 252**0.5
    return np.percentile(s(r) - s(ours), [2.5, 97.5])


# Independent check of src/engine/models.js maxSharpe on five windows.
gaps = []
for end in np.linspace(TRAIN, len(R), 5).astype(int):
    x = R.iloc[end - 252:end]
    js = f"import {{maxSharpe}} from './src/engine/models.js';console.log(JSON.stringify(maxSharpe({json.dumps(x.to_numpy().T.tolist())})));"
    built = subprocess.run(["npx", "esbuild", "--bundle", "--platform=node", "--format=cjs", "--log-level=error"], input=js, capture_output=True, text=True, check=True).stdout
    a = np.array(json.loads(subprocess.run(["node"], input=built, capture_output=True, text=True, check=True).stdout))
    if a.sum() == 0:
        continue
    b = MeanRisk(risk_measure=RiskMeasure.VARIANCE, objective_function=ObjectiveFunction.MAXIMIZE_RATIO).fit(x).weights_
    sr = lambda w: float((x @ w).mean() / (x @ w).std())
    gaps.append((abs(a - b).max(), sr(a) / sr(b) - 1))

p = lambda x: f"{x * 100:+.1f}%"
L = ["# Weighting study: can a portfolio library beat our simple weights?", "",
     f"*Seven ETFs the allocation always holds, {R.index[TRAIN]:%Y-%m-%d} to {R.index[-1]:%Y-%m-%d}. Weights from the prior three years, reset every 21 days, after costs, no overlay and no cash. Uses [skfolio](https://github.com/skfolio/skfolio), one of the libraries in an X post. Regenerate: see `scripts/weighting.py`.*", "",
     "| Weights | Yearly return | Volatility | Sharpe | Worst fall | Sharpe minus ours, 95% range |", "|---|---|---|---|---|---|"]
for k, r in res.items():
    c, v, s, d = stats(r)
    gap = "-" if r is ours else "{:+.2f} to {:+.2f}".format(*sharpe_gap(r))
    L.append(f"| {k} | {p(c)} | {v * 100:.1f}% | {s:.2f} | {p(d)} | {gap} |")
L += ["", "A range that includes zero means the difference could be chance.", "", "## Checking our own code", "",
      f"Our maximum-Sharpe solver against skfolio's on {len(gaps)} one-year windows: largest weight difference {max(g[0] for g in gaps) * 100:.2f} points; Sharpe within {max(abs(g[1]) for g in gaps) * 100:.3f}%.", "",
      "Prices exclude dividends. Not a forecast or a recommendation.", ""]
open("WEIGHTING.md", "w").write("\n".join(L))
print("\n".join(L))
