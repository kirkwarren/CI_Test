# Overlay study: how should the weekly allocation measure risk?

*The live rules replayed for 365 weeks, 2019-12-30 to 2026-12-24, after costs. Only the volatility estimate changes. Regenerate: `./scripts/overlay.sh`.*

A change is recommended only if the new estimate forecasts next week's variance better (t above 2) and its Sharpe and worst fall are no worse than now. That rule was fixed before the first run.

| Volatility estimate | Forecast loss | t vs live | Yearly return | Volatility | Sharpe | Worst fall | Traded per year | Average size | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| No overlay | - | - | +11.0% | 15.2% | 0.76 | -27.3% | 2.61x | 100% | - |
| Live: 90-day window | 0.670 | - | +6.8% | 12.9% | 0.57 | -23.5% | 2.85x | 86% | - |
| Exponential (0.94) | 0.434 | 2.12 | +7.3% | 11.9% | 0.66 | -23.4% | 3.67x | 87% | **recommend** |
| GARCH(1,1), 5 days ahead | 0.402 | 2.37 | +7.9% | 12.1% | 0.69 | -22.9% | 4.75x | 88% | **recommend** |

## Consistency

| Volatility estimate | Sharpe, to 2023-06-26 | Sharpe, after | Fall in Feb-Mar 2020 | Fall in 2022 | Fall since Oct 2026 |
|---|---|---|---|---|---|
| No overlay | 0.62 | 0.98 | -24.8% | -24.5% | -10.8% |
| Live: 90-day window | 0.28 | 0.89 | -21.7% | -20.5% | -10.4% |
| Exponential (0.94) | 0.50 | 0.82 | -16.0% | -20.5% | -9.6% |
| GARCH(1,1), 5 days ahead | 0.58 | 0.82 | -16.1% | -20.0% | -10.2% |

## Added after seeing the results

The change passes the rule, so these checks ask how solid that is.

| Volatility estimate | Sharpe minus live, 95% range | Sharpe without 2020 | t of the forecast gain without 2020 |
|---|---|---|---|
| No overlay | 0.04 to 0.36 | 0.60 | - |
| Live: 90-day window | - | 0.57 | - |
| Exponential (0.94) | -0.08 to 0.25 | 0.53 | 2.61 |
| GARCH(1,1), 5 days ahead | -0.08 to 0.32 | 0.52 | 3.31 |

## Limits

1. The stock universe was chosen knowing which names did well, and the momentum tilt can pick from it. That flatters every row, not the differences between them.
2. The live screen covers 38 assets; this replay has 30, and fewer in the early years for crypto.
3. Cash earns 0 and prices exclude dividends. Not a forecast or a recommendation to invest.
