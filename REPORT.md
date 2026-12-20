# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-20 · crypto through 2026-12-19 (completed UTC days), equities through 2026-12-18 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.88 | +29.7% | +13.7% | 0.81 | +27% | -33% | +8.7% |
| 2 | **META** | stock | 0.86 | -5.1% | +26.4% | 0.80 | +39% | -34% | +13.4% |
| 3 | **XLV** | etf | 0.85 | +17.8% | +18.6% | 0.72 | +15% | -18% | +9.1% |
| 4 | **SPY** | etf | 0.84 | +8.8% | -2.3% | 0.99 | +16% | -19% | -1.2% |
| 5 | **AMZN** | stock | 0.83 | +21.0% | +13.6% | 0.73 | +33% | -31% | +5.9% |
| 6 | **XLF** | etf | 0.80 | +3.3% | +2.3% | 0.89 | +16% | -16% | +1.0% |
| 7 | **XLE** | etf | 0.77 | +36.9% | +11.1% | 0.64 | +22% | -22% | -0.4% |
| 8 | **XOM** | stock | 0.77 | +36.8% | +11.4% | 0.71 | +24% | -22% | -2.0% |
| 9 | **QQQ** | etf | 0.75 | +9.8% | -8.1% | 0.90 | +22% | -23% | -1.3% |
| 10 | **XLK** | etf | 0.70 | +17.5% | -12.4% | 0.83 | +28% | -26% | -2.8% |

Bottom of the screen: SOL-USD (0.20), ADA-USD (0.15), DOGE-USD (0.12), ATOM-USD (0.03), DOT-USD (0.02).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -73.9% | -61.3% | below 200d |
| BCH-USD | -71.9% | -67.0% | below 200d |
| ADA-USD | -68.3% | -59.7% | below 200d |
| DOGE-USD | -66.9% | -56.0% | below 200d |
| XRP-USD | -66.2% | -49.7% | below 200d |
| ATOM-USD | -62.7% | -35.8% | below 200d |
| SOL-USD | -58.9% | -42.1% | below 200d |
| NEAR-USD | -58.8% | +108.5% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **15 of 38** assets — and 15 of those 15 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.6%** vs median buy-and-hold: **+24.5%**
- Median walk-forward degradation: **+78%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+1.9%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.4%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 15/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +73.4% | -1.4% | +142% | 20 |
| META | +0.0% | +104.0% | -3.3% | +226% | 21 |
| XLV | +13.7% | +34.1% | -0.3% | n/a | 37 |
| BTC-USD | +1.6% | +7.2% | +5.7% | -31% | 21 |
| ETH-USD | +0.7% | -30.2% | +3.3% | -31% | 29 |
| SPY | -0.6% | +55.3% | +0.4% | +83% | 21 |
| QQQ | -5.6% | +68.2% | +0.2% | +93% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-20. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
