# Three "AI quant team" models, tested

*Walk-forward on the 10-year daily history: fitted only on earlier days, refitted every 63. The X post gives formulas and sample outputs, but no data or test. Regenerate: `./scripts/models.sh`.*

## GARCH: does it forecast volatility better?

Average forecast loss for next-day variance (QLIKE, lower is better). The project's allocation overlay uses a simple trailing window.

| Asset | 60-day window | Exponential (0.94) | GARCH(1,1) | GARCH vs window | t of the gain |
|---|---|---|---|---|---|
| SPY | 1.676 | 1.535 | 1.496 | -10.7% | 4.07 |
| QQQ | 1.648 | 1.523 | 1.497 | -9.1% | 4.38 |
| TLT | 1.300 | 1.256 | 1.278 | -1.7% | 1.79 |
| GLD | 1.589 | 1.515 | 1.525 | -4.0% | 2.93 |
| BTC-USD | 2.023 | 2.003 | 1.948 | -3.7% | 2.10 |
| ETH-USD | 1.908 | 1.899 | 1.873 | -1.8% | 1.36 |

## Efficient frontier: do the "best" weights stay best?

Twelve ETFs, reweighted monthly from the past year, 2017-12-28 to 2026-12-24.

| Portfolio | Yearly return | Sharpe | Worst fall |
|---|---|---|---|
| Maximum Sharpe (the frontier) | +12.5% | 0.77 | -22.3% |
| Inverse volatility | +7.9% | 0.60 | -29.0% |
| Equal weight | +8.7% | 0.61 | -30.7% |
| SPY | +12.0% | 0.69 | -34.1% |

The optimiser's weights had an average Sharpe of 2.15 on the year they were fitted to. They delivered 0.77.

Added after seeing that result, to check whether it could be luck. Yearly alpha of the frontier portfolio:

| Against | Whole period | First 70% | Last 30% |
|---|---|---|---|
| Inverse volatility | +7.0% (t 1.54) | +3.3% (t 0.59) | +14.5% (t 1.98) |
| Equal weight | +7.0% (t 1.52) | +3.1% (t 0.55) | +14.8% (t 2.01) |
| SPY | +6.9% (t 1.42) | +2.3% (t 0.38) | +17.6% (t 2.09) |

## Hidden Markov model: does knowing the regime help?

Three regimes. Hold the asset only when the expected next-day return is positive.

| Asset | Yearly return, model | Holding | Sharpe, model | Holding | Worst fall, model | Holding | Days invested |
|---|---|---|---|---|---|---|---|
| SPY | +5.0% | +12.7% | 0.45 | 0.70 | -20.8% | -34.1% | 74% |
| QQQ | +8.5% | +18.2% | 0.55 | 0.79 | -33.7% | -35.6% | 76% |
| GLD | +12.3% | +12.9% | 0.71 | 0.74 | -34.9% | -34.9% | 99% |
| BTC-USD | +38.0% | +39.3% | 0.83 | 0.85 | -78.3% | -76.7% | 100% |

## Not tested

Order flow and Avellaneda-Stoikov need live order books; Heston needs option prices. The neural network, MCMC, diffusion and topology items give no trading rule to test.

Prices exclude dividends. Not a forecast or a recommendation.
