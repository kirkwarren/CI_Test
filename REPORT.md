# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-15 · crypto through 2026-12-14 (completed UTC days), equities through 2026-12-14 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.90 | +27.6% | +12.2% | 0.78 | +27% | -33% | +7.6% |
| 2 | **XLV** | etf | 0.87 | +22.3% | +16.7% | 0.70 | +15% | -18% | +9.6% |
| 3 | **META** | stock | 0.86 | -4.5% | +11.1% | 0.77 | +39% | -34% | +5.0% |
| 4 | **AMZN** | stock | 0.84 | +16.1% | +3.0% | 0.70 | +33% | -31% | +1.8% |
| 5 | **XLF** | etf | 0.83 | +6.1% | +0.2% | 0.82 | +16% | -16% | -1.2% |
| 6 | **XOM** | stock | 0.81 | +42.0% | +7.3% | 0.69 | +24% | -21% | -4.0% |
| 7 | **XLE** | etf | 0.78 | +40.0% | +4.9% | 0.60 | +22% | -22% | -3.3% |
| 8 | **SPY** | etf | 0.77 | +9.9% | -7.6% | 0.91 | +16% | -19% | -5.2% |
| 9 | **JPM** | stock | 0.72 | +8.0% | -7.9% | 0.94 | +24% | -25% | -9.7% |
| 10 | **NEAR-USD** | crypto | 0.67 | +90.3% | +3.5% | 0.52 | +109% | -89% | -19.9% |

Bottom of the screen: AVAX-USD (0.20), ADA-USD (0.10), DOGE-USD (0.10), ATOM-USD (0.05), DOT-USD (0.01).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.3% | -63.8% | below 200d |
| BCH-USD | -72.2% | -63.9% | below 200d |
| ADA-USD | -72.1% | -62.7% | below 200d |
| DOGE-USD | -69.8% | -57.2% | below 200d |
| XRP-USD | -68.2% | -53.8% | below 200d |
| ATOM-USD | -64.3% | -40.1% | below 200d |
| UNI-USD | -62.9% | -8.0% | below 200d |
| AVAX-USD | -62.3% | -44.8% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **15 of 38** assets — and 15 of those 15 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.6%** vs median buy-and-hold: **+17.9%**
- Median walk-forward degradation: **+60%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.5%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.6%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 15/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +68.4% | -1.6% | +148% | 20 |
| XLV | +15.0% | +33.0% | +1.7% | -179% | 36 |
| META | +0.0% | +96.8% | -3.0% | +305% | 21 |
| BTC-USD | +1.6% | +8.2% | +5.1% | -14% | 21 |
| ETH-USD | +0.7% | -37.9% | +4.8% | -81% | 29 |
| SPY | -0.6% | +48.6% | +1.7% | +21% | 21 |
| QQQ | -5.6% | +55.9% | +1.3% | +66% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-15. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
