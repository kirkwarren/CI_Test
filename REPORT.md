# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-09 · crypto through 2026-12-08 (completed UTC days), equities through 2026-12-08 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.92 | +22.8% | +21.9% | 0.89 | +27% | -33% | +15.0% |
| 2 | **XLV** | etf | 0.86 | +20.6% | +19.8% | 0.80 | +15% | -18% | +14.0% |
| 3 | **XLF** | etf | 0.85 | +6.5% | +7.5% | 0.98 | +16% | -16% | +3.9% |
| 4 | **XOM** | stock | 0.83 | +42.3% | +9.3% | 0.82 | +24% | -21% | +3.4% |
| 5 | **AMZN** | stock | 0.80 | +13.0% | +6.2% | 0.75 | +33% | -31% | +4.6% |
| 6 | **SPY** | etf | 0.79 | +7.2% | -1.7% | 1.02 | +16% | -19% | -1.5% |
| 7 | **XLE** | etf | 0.79 | +34.2% | +9.2% | 0.75 | +22% | -22% | +4.2% |
| 8 | **NEAR-USD** | crypto | 0.77 | +105.5% | +37.8% | 0.58 | +109% | -89% | +2.4% |
| 9 | **JPM** | stock | 0.77 | +6.2% | -0.4% | 1.07 | +24% | -25% | -4.3% |
| 10 | **META** | stock | 0.76 | -9.4% | +13.0% | 0.80 | +39% | -34% | +5.3% |

Bottom of the screen: LTC-USD (0.21), ADA-USD (0.11), DOGE-USD (0.10), ATOM-USD (0.05), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -77.1% | -59.6% | below 200d |
| ADA-USD | -72.9% | -59.5% | below 200d |
| BCH-USD | -71.4% | -58.8% | below 200d |
| DOGE-USD | -68.0% | -51.7% | below 200d |
| XRP-USD | -66.4% | -46.3% | below 200d |
| UNI-USD | -62.4% | +20.7% | below 200d |
| ATOM-USD | -61.6% | -41.9% | below 200d |
| AVAX-USD | -61.5% | -41.9% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **15 of 38** assets — and 15 of those 15 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+23.8%**
- Median walk-forward degradation: **+75%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.4%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.1%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 15/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +83.3% | -1.5% | +141% | 20 |
| XLV | +9.5% | +39.2% | +0.6% | n/a | 20 |
| XLF | -0.2% | +55.1% | -0.8% | n/a | 21 |
| BTC-USD | +1.6% | +8.0% | +5.7% | -35% | 21 |
| ETH-USD | +0.7% | -39.3% | +4.4% | -146% | 30 |
| SPY | -2.2% | +56.8% | +0.3% | +89% | 24 |
| QQQ | -5.6% | +64.3% | +1.8% | +53% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-09. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
