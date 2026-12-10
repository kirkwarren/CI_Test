# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-10 · crypto through 2026-12-09 (completed UTC days), equities through 2026-12-09 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.92 | +26.2% | +20.8% | 0.88 | +27% | -33% | +14.3% |
| 2 | **XLV** | etf | 0.86 | +24.4% | +20.3% | 0.78 | +15% | -18% | +13.1% |
| 3 | **XOM** | stock | 0.86 | +42.0% | +8.4% | 0.82 | +24% | -21% | +3.7% |
| 4 | **XLF** | etf | 0.85 | +8.4% | +7.6% | 0.98 | +16% | -16% | +3.6% |
| 5 | **XLE** | etf | 0.80 | +36.4% | +7.8% | 0.75 | +22% | -22% | +4.4% |
| 6 | **META** | stock | 0.80 | -3.8% | +14.0% | 0.79 | +39% | -34% | +3.8% |
| 7 | **AMZN** | stock | 0.78 | +17.6% | +8.2% | 0.75 | +33% | -31% | +3.8% |
| 8 | **SPY** | etf | 0.77 | +10.1% | -0.1% | 1.02 | +16% | -19% | -1.4% |
| 9 | **NEAR-USD** | crypto | 0.75 | +100.4% | +30.6% | 0.60 | +109% | -89% | -2.0% |
| 10 | **JPM** | stock | 0.74 | +8.5% | +1.1% | 1.08 | +24% | -25% | -4.0% |

Bottom of the screen: LTC-USD (0.19), ADA-USD (0.12), DOGE-USD (0.10), ATOM-USD (0.05), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.4% | -62.7% | below 200d |
| BCH-USD | -71.4% | -59.2% | below 200d |
| ADA-USD | -71.2% | -62.3% | below 200d |
| DOGE-USD | -67.4% | -52.7% | below 200d |
| XRP-USD | -65.3% | -47.9% | below 200d |
| ATOM-USD | -61.5% | -41.2% | below 200d |
| UNI-USD | -61.5% | +21.4% | below 200d |
| AVAX-USD | -60.8% | -40.8% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 13 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.7%** vs median buy-and-hold: **+28.6%**
- Median walk-forward degradation: **+78%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.3%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.3%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +82.4% | -1.5% | +141% | 20 |
| XLV | +9.1% | +38.3% | +0.6% | n/a | 20 |
| XOM | -22.9% | +63.9% | +1.0% | n/a | 20 |
| BTC-USD | +1.6% | +22.3% | +4.3% | -4% | 21 |
| ETH-USD | +0.7% | -32.1% | +4.5% | -145% | 29 |
| SPY | -2.2% | +56.9% | +0.3% | +89% | 24 |
| QQQ | -5.6% | +65.3% | +1.8% | +53% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-10. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
