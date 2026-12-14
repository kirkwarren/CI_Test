# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-14 · crypto through 2026-12-13 (completed UTC days), equities through 2026-12-11 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.91 | +27.6% | +16.3% | 0.80 | +27% | -33% | +9.6% |
| 2 | **META** | stock | 0.86 | -3.3% | +21.2% | 0.81 | +39% | -34% | +9.5% |
| 3 | **XLV** | etf | 0.86 | +24.2% | +16.7% | 0.69 | +15% | -18% | +10.3% |
| 4 | **XLF** | etf | 0.83 | +8.8% | +1.8% | 0.84 | +16% | -16% | +0.0% |
| 5 | **AMZN** | stock | 0.83 | +14.8% | +5.8% | 0.72 | +33% | -31% | +1.5% |
| 6 | **SPY** | etf | 0.79 | +10.5% | -4.9% | 0.92 | +16% | -19% | -4.1% |
| 7 | **XOM** | stock | 0.78 | +39.5% | +3.8% | 0.69 | +24% | -21% | -3.2% |
| 8 | **JPM** | stock | 0.77 | +10.7% | -5.6% | 0.99 | +24% | -25% | -7.0% |
| 9 | **XLE** | etf | 0.74 | +37.2% | +2.2% | 0.61 | +22% | -22% | -2.4% |
| 10 | **NEAR-USD** | crypto | 0.69 | +106.7% | +17.8% | 0.57 | +109% | -89% | -12.5% |

Bottom of the screen: AVAX-USD (0.20), ADA-USD (0.11), DOGE-USD (0.11), ATOM-USD (0.04), DOT-USD (0.01).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -75.6% | -59.9% | below 200d |
| BCH-USD | -71.5% | -61.8% | below 200d |
| ADA-USD | -70.7% | -59.0% | below 200d |
| DOGE-USD | -68.4% | -53.6% | below 200d |
| XRP-USD | -66.5% | -50.1% | below 200d |
| ATOM-USD | -62.9% | -37.1% | below 200d |
| UNI-USD | -61.3% | +4.3% | below 200d |
| AVAX-USD | -61.1% | -38.5% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 14 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.7%** vs median buy-and-hold: **+23.9%**
- Median walk-forward degradation: **+83%** of the in-sample edge lost out-of-sample (over the 27 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.5%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.1%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +70.9% | -1.5% | +150% | 20 |
| META | +0.0% | +106.3% | -1.7% | +177% | 21 |
| XLV | +15.4% | +32.6% | +0.6% | +70% | 36 |
| BTC-USD | +1.6% | +13.4% | +5.1% | -13% | 21 |
| ETH-USD | +0.7% | -33.8% | +4.8% | -95% | 29 |
| SPY | -2.2% | +49.4% | +1.0% | +71% | 24 |
| QQQ | -5.6% | +58.8% | +0.7% | +83% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-14. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
