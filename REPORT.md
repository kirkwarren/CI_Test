# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-04 · crypto through 2026-12-03 (completed UTC days), equities through 2026-12-03 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

> **This report describes the past.** Every number below is a historical
> measurement on real market data — none of it is a prediction, and
> none of it is financial advice. The walk-forward section exists precisely
> to show how much apparent edge evaporates on unseen data.

## Data integrity

Crypto closes were cross-validated across two independent venues (Coinbase vs Kraken):

- BTC-USD: median divergence 0.013% over 720 overlapping days
- ETH-USD: median divergence 0.013% over 720 overlapping days
- SOL-USD: median divergence 0.014% over 720 overlapping days

Caveats: Equity prices are not dividend-adjusted; total-return metrics for high-yield assets are understated. Crypto venue prices differ slightly across exchanges; Coinbase is the canonical source here. All data is daily OHLCV. No intraday, no order-book depth, no survivorship-bias correction on the fixed universe.

## Composite screen — top 10 of 38

Ranked on three transparent, equally-weighted pillars: 12-1 & 6-month momentum, risk-adjusted return (Sharpe + Sortino), and trend vs the 200-day average. Composite ranks past momentum, risk-adjusted return, and trend. It describes history; it does not predict the future. "% below 52w high" is informational only.

| # | Asset | Class | Composite | 12-1 Mom | 6M | Sharpe | Ann.Vol | MaxDD | vs 200d |
|---|-------|-------|-----------|----------|----|--------|---------|-------|---------|
| 1 | **AAPL** | stock | 0.88 | +16.0% | +11.4% | 0.88 | +27% | -33% | +13.1% |
| 2 | **NEAR-USD** | crypto | 0.86 | +107.2% | +23.8% | 0.66 | +108% | -89% | +22.8% |
| 3 | **XLF** | etf | 0.85 | +8.2% | +8.4% | 1.00 | +16% | -16% | +4.5% |
| 4 | **XLV** | etf | 0.85 | +19.2% | +20.0% | 0.78 | +15% | -18% | +12.7% |
| 5 | **JPM** | stock | 0.79 | +9.8% | +3.2% | 1.13 | +24% | -25% | -1.4% |
| 6 | **SPY** | etf | 0.78 | +10.7% | -2.4% | 1.09 | +16% | -19% | +0.6% |
| 7 | **XOM** | stock | 0.78 | +53.8% | +6.1% | 0.76 | +24% | -21% | +2.6% |
| 8 | **XLE** | etf | 0.77 | +47.9% | +6.9% | 0.71 | +22% | -22% | +4.6% |
| 9 | **AMZN** | stock | 0.77 | +6.9% | +2.0% | 0.76 | +33% | -31% | +4.7% |
| 10 | **EFA** | etf | 0.68 | +8.5% | -2.8% | 0.80 | +16% | -14% | -1.2% |

Bottom of the screen: XLM-USD (0.19), DOGE-USD (0.13), ADA-USD (0.11), ATOM-USD (0.05), DOT-USD (0.02).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -72.2% | -60.4% | below 200d |
| ADA-USD | -70.1% | -57.8% | below 200d |
| BCH-USD | -68.3% | -53.6% | below 200d |
| XRP-USD | -63.8% | -42.0% | below 200d |
| DOGE-USD | -62.9% | -50.5% | below 200d |
| ATOM-USD | -57.8% | -41.2% | below 200d |
| AVAX-USD | -57.8% | -42.5% | below 200d |
| UNI-USD | -55.7% | +18.1% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 13 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-1.0%** vs median buy-and-hold: **+37.5%**
- Median walk-forward degradation: **+70%** of the in-sample edge lost out-of-sample (over the 24 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 33 assets: **+2.7%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.5%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -13.6% | +83.1% | -0.2% | +105% | 20 |
| NEAR-USD | -2.2% | +54.5% | n/a | n/a | 4 |
| XLF | -0.2% | +56.7% | -2.3% | n/a | 21 |
| BTC-USD | +0.4% | +19.7% | +3.5% | -3% | 20 |
| ETH-USD | +0.7% | -29.7% | +3.8% | -154% | 30 |
| SPY | -2.2% | +61.9% | +0.4% | +91% | 24 |
| QQQ | -5.6% | +74.0% | +2.3% | +54% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-04. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
