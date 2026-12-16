# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-16 · crypto through 2026-12-15 (completed UTC days), equities through 2026-12-15 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

> **This report describes the past.** Every number below is a historical
> measurement on real market data — none of it is a prediction, and
> none of it is financial advice. The walk-forward section exists precisely
> to show how much apparent edge evaporates on unseen data.

## Data integrity

Crypto closes were cross-validated across two independent venues (Coinbase vs Kraken):

- BTC-USD: median divergence 0.012% over 720 overlapping days
- ETH-USD: median divergence 0.013% over 720 overlapping days
- SOL-USD: median divergence 0.014% over 720 overlapping days

Caveats: Equity prices are not dividend-adjusted; total-return metrics for high-yield assets are understated. Crypto venue prices differ slightly across exchanges; Coinbase is the canonical source here. All data is daily OHLCV. No intraday, no order-book depth, no survivorship-bias correction on the fixed universe.

## Composite screen — top 10 of 38

Ranked on three transparent, equally-weighted pillars: 12-1 & 6-month momentum, risk-adjusted return (Sharpe + Sortino), and trend vs the 200-day average. Composite ranks past momentum, risk-adjusted return, and trend. It describes history; it does not predict the future. "% below 52w high" is informational only.

| # | Asset | Class | Composite | 12-1 Mom | 6M | Sharpe | Ann.Vol | MaxDD | vs 200d |
|---|-------|-------|-----------|----------|----|--------|---------|-------|---------|
| 1 | **AAPL** | stock | 0.91 | +28.0% | +9.5% | 0.77 | +27% | -33% | +5.8% |
| 2 | **XLV** | etf | 0.87 | +22.6% | +15.0% | 0.67 | +15% | -18% | +8.0% |
| 3 | **META** | stock | 0.85 | -0.4% | +9.6% | 0.75 | +39% | -34% | +4.8% |
| 4 | **AMZN** | stock | 0.83 | +17.9% | +2.0% | 0.66 | +33% | -31% | +0.7% |
| 5 | **XLF** | etf | 0.80 | +6.8% | -2.8% | 0.79 | +16% | -16% | -2.8% |
| 6 | **SPY** | etf | 0.79 | +10.7% | -8.2% | 0.87 | +16% | -19% | -6.4% |
| 7 | **XOM** | stock | 0.78 | +43.6% | +3.4% | 0.64 | +24% | -22% | -6.9% |
| 8 | **XLE** | etf | 0.77 | +42.7% | +2.9% | 0.57 | +22% | -22% | -5.5% |
| 9 | **JPM** | stock | 0.69 | +8.7% | -12.3% | 0.91 | +24% | -25% | -10.8% |
| 10 | **NEAR-USD** | crypto | 0.68 | +108.3% | -2.5% | 0.54 | +109% | -89% | -18.6% |

Bottom of the screen: AVAX-USD (0.21), ADA-USD (0.13), DOGE-USD (0.09), ATOM-USD (0.06), DOT-USD (0.02).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.6% | -61.3% | below 200d |
| BCH-USD | -72.6% | -60.7% | below 200d |
| ADA-USD | -71.7% | -60.0% | below 200d |
| DOGE-USD | -70.9% | -53.9% | below 200d |
| XRP-USD | -68.5% | -48.7% | below 200d |
| ATOM-USD | -64.8% | -36.1% | below 200d |
| UNI-USD | -62.8% | +2.1% | below 200d |
| AVAX-USD | -62.7% | -40.8% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 14 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.6%** vs median buy-and-hold: **+17.4%**
- Median walk-forward degradation: **+59%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.3%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.1%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +67.3% | -1.3% | +133% | 20 |
| XLV | +14.2% | +31.5% | +1.3% | +15% | 36 |
| META | +0.0% | +90.9% | -2.9% | +227% | 21 |
| BTC-USD | +1.6% | +7.0% | +6.3% | -29% | 21 |
| ETH-USD | +0.7% | -37.2% | +4.8% | -87% | 29 |
| SPY | -0.6% | +45.9% | +1.3% | +53% | 21 |
| QQQ | -5.6% | +53.9% | +1.3% | +61% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-16. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
