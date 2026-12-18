# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-18 · crypto through 2026-12-17 (completed UTC days), equities through 2026-12-17 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

> **This report describes the past.** Every number below is a historical
> measurement on real market data — none of it is a prediction, and
> none of it is financial advice. The walk-forward section exists precisely
> to show how much apparent edge evaporates on unseen data.

## Data integrity

Crypto closes were cross-validated across two independent venues (Coinbase vs Kraken):

- BTC-USD: median divergence 0.012% over 720 overlapping days
- ETH-USD: median divergence 0.013% over 720 overlapping days
- SOL-USD: median divergence 0.013% over 720 overlapping days

Caveats: Equity prices are not dividend-adjusted; total-return metrics for high-yield assets are understated. Crypto venue prices differ slightly across exchanges; Coinbase is the canonical source here. All data is daily OHLCV. No intraday, no order-book depth, no survivorship-bias correction on the fixed universe.

## Composite screen — top 10 of 38

Ranked on three transparent, equally-weighted pillars: 12-1 & 6-month momentum, risk-adjusted return (Sharpe + Sortino), and trend vs the 200-day average. Composite ranks past momentum, risk-adjusted return, and trend. It describes history; it does not predict the future. "% below 52w high" is informational only.

| # | Asset | Class | Composite | 12-1 Mom | 6M | Sharpe | Ann.Vol | MaxDD | vs 200d |
|---|-------|-------|-----------|----------|----|--------|---------|-------|---------|
| 1 | **META** | stock | 0.87 | -5.8% | +21.9% | 0.80 | +39% | -34% | +12.1% |
| 2 | **AAPL** | stock | 0.86 | +28.1% | +10.3% | 0.77 | +27% | -33% | +6.0% |
| 3 | **XLV** | etf | 0.86 | +20.2% | +19.0% | 0.69 | +15% | -18% | +9.0% |
| 4 | **AMZN** | stock | 0.83 | +15.9% | +6.2% | 0.70 | +33% | -31% | +4.0% |
| 5 | **SPY** | etf | 0.82 | +7.9% | -3.7% | 0.95 | +16% | -19% | -2.2% |
| 6 | **XLF** | etf | 0.80 | +4.4% | +1.3% | 0.84 | +16% | -16% | -0.1% |
| 7 | **XLE** | etf | 0.77 | +44.6% | +9.2% | 0.61 | +22% | -22% | -2.6% |
| 8 | **XOM** | stock | 0.76 | +45.8% | +8.9% | 0.67 | +24% | -22% | -4.7% |
| 9 | **QQQ** | etf | 0.73 | +7.4% | -9.9% | 0.86 | +22% | -23% | -2.8% |
| 10 | **XLK** | etf | 0.70 | +14.5% | -13.6% | 0.80 | +28% | -26% | -4.3% |

Bottom of the screen: BTC-USD (0.20), ADA-USD (0.14), DOGE-USD (0.09), ATOM-USD (0.04), DOT-USD (0.03).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -75.0% | -59.0% | below 200d |
| BCH-USD | -72.5% | -61.2% | below 200d |
| DOGE-USD | -69.9% | -52.4% | below 200d |
| ADA-USD | -69.9% | -57.7% | below 200d |
| XRP-USD | -67.6% | -47.2% | below 200d |
| ATOM-USD | -64.7% | -31.4% | below 200d |
| NEAR-USD | -62.1% | +129.0% | below 200d |
| SOL-USD | -61.8% | -39.0% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **15 of 38** assets — and 15 of those 15 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.6%** vs median buy-and-hold: **+21.9%**
- Median walk-forward degradation: **+67%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+2.0%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.2%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 15/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| META | +0.0% | +104.2% | -2.9% | +227% | 21 |
| AAPL | -8.3% | +67.8% | -1.3% | +133% | 20 |
| XLV | +13.7% | +32.9% | +1.3% | +15% | 37 |
| BTC-USD | +1.6% | +5.9% | +6.8% | -29% | 21 |
| ETH-USD | +0.7% | -34.1% | +3.4% | -27% | 29 |
| SPY | -0.6% | +52.4% | +1.3% | +53% | 21 |
| QQQ | -5.6% | +63.9% | +1.3% | +61% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-18. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
