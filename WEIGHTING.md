# Weighting study: can a portfolio library beat our simple weights?

*Seven ETFs the allocation always holds, 2019-12-24 to 2026-12-24. Weights from the prior three years, reset every 21 days, after costs, no overlay and no cash. Uses [skfolio](https://github.com/skfolio/skfolio), one of the libraries in an X post. Regenerate: see `scripts/weighting.py`.*

| Weights | Yearly return | Volatility | Sharpe | Worst fall | Sharpe minus ours, 95% range |
|---|---|---|---|---|---|
| Ours: 55/25 sleeves, inverse volatility | +8.1% | 15.0% | 0.59 | -27.9% | - |
| Equal weight | +8.1% | 15.6% | 0.58 | -28.3% | -0.05 to +0.02 |
| Inverse volatility, no sleeves | +7.7% | 14.3% | 0.59 | -27.4% | -0.05 to +0.04 |
| Equal risk contribution | +5.8% | 12.6% | 0.52 | -28.6% | -0.29 to +0.12 |
| Hierarchical risk parity | +6.4% | 12.2% | 0.57 | -26.1% | -0.30 to +0.22 |
| Minimum variance (shrunk covariance) | +5.4% | 11.3% | 0.52 | -28.0% | -0.47 to +0.30 |

A range that includes zero means the difference could be chance.

## Checking our own code

Our maximum-Sharpe solver against skfolio's on 5 one-year windows: largest weight difference 0.04 points; Sharpe within 0.000%.

Prices exclude dividends. Not a forecast or a recommendation.
