# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-24 · crypto through 2026-12-23 (completed UTC days), equities through 2026-12-23 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.91 | +28.8% | +24.5% | 0.84 | +27% | -33% | +9.8% |
| 2 | **META** | stock | 0.86 | -9.7% | +34.5% | 0.81 | +39% | -34% | +16.0% |
| 3 | **AMZN** | stock | 0.84 | +11.8% | +20.4% | 0.75 | +33% | -31% | +9.0% |
| 4 | **SPY** | etf | 0.82 | +5.5% | +0.0% | 0.98 | +16% | -19% | -0.3% |
| 5 | **XLV** | etf | 0.82 | +15.5% | +15.5% | 0.69 | +15% | -18% | +9.9% |
| 6 | **XLF** | etf | 0.80 | +0.6% | +3.9% | 0.88 | +16% | -16% | +2.0% |
| 7 | **XOM** | stock | 0.79 | +32.8% | +15.7% | 0.74 | +24% | -22% | +1.0% |
| 8 | **XLE** | etf | 0.78 | +35.4% | +13.8% | 0.66 | +22% | -22% | +1.9% |
| 9 | **QQQ** | etf | 0.72 | +5.1% | -5.5% | 0.87 | +22% | -23% | -1.6% |
| 10 | **MSFT** | stock | 0.71 | +1.6% | +30.4% | 0.39 | +27% | -35% | +2.2% |

Bottom of the screen: SOL-USD (0.18), ADA-USD (0.14), DOGE-USD (0.13), ATOM-USD (0.05), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -75.5% | -61.7% | below 200d |
| BCH-USD | -72.1% | -65.0% | below 200d |
| ADA-USD | -69.8% | -59.1% | below 200d |
| DOGE-USD | -67.2% | -56.4% | below 200d |
| XRP-USD | -67.0% | -49.8% | below 200d |
| ATOM-USD | -63.9% | -34.9% | below 200d |
| NEAR-USD | -62.5% | +100.8% | below 200d |
| AVAX-USD | -60.4% | -44.3% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **16 of 38** assets — and 16 of those 16 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+21.3%**
- Median walk-forward degradation: **+72%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+2.0%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.2%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 16/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +77.4% | -3.4% | +193% | 20 |
| META | +0.0% | +105.8% | -1.1% | +184% | 21 |
| AMZN | -0.8% | +78.1% | -2.7% | +209% | 20 |
| BTC-USD | +1.6% | +7.8% | +3.3% | -11% | 21 |
| ETH-USD | +0.7% | -32.9% | +3.9% | -30% | 29 |
| SPY | -6.2% | +54.4% | -0.7% | +137% | 20 |
| QQQ | -5.6% | +64.8% | +1.3% | +60% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-24. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
