# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-07 · crypto through 2026-12-06 (completed UTC days), equities through 2026-12-04 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **XLV** | etf | 0.89 | +22.3% | +21.2% | 0.82 | +15% | -18% | +14.4% |
| 2 | **AAPL** | stock | 0.88 | +23.0% | +12.5% | 0.85 | +27% | -33% | +12.7% |
| 3 | **XLF** | etf | 0.87 | +10.6% | +7.9% | 1.01 | +16% | -16% | +4.2% |
| 4 | **XOM** | stock | 0.86 | +43.7% | +8.3% | 0.83 | +24% | -21% | +3.2% |
| 5 | **XLE** | etf | 0.82 | +38.3% | +9.1% | 0.77 | +22% | -22% | +4.7% |
| 6 | **JPM** | stock | 0.79 | +12.8% | +1.8% | 1.12 | +24% | -25% | -2.4% |
| 7 | **NEAR-USD** | crypto | 0.77 | +117.0% | +55.2% | 0.59 | +109% | -89% | +0.9% |
| 8 | **SPY** | etf | 0.77 | +12.1% | -1.3% | 1.05 | +16% | -19% | -0.9% |
| 9 | **AMZN** | stock | 0.76 | +14.5% | +3.5% | 0.73 | +33% | -31% | +2.8% |
| 10 | **IWM** | etf | 0.67 | +13.8% | -2.1% | 0.74 | +21% | -28% | -1.5% |

Bottom of the screen: AVAX-USD (0.19), ADA-USD (0.14), DOGE-USD (0.10), ATOM-USD (0.07), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -77.2% | -57.1% | below 200d |
| ADA-USD | -72.6% | -55.6% | below 200d |
| BCH-USD | -72.4% | -54.8% | below 200d |
| DOGE-USD | -67.7% | -48.3% | below 200d |
| XRP-USD | -67.2% | -42.0% | below 200d |
| AVAX-USD | -61.6% | -37.9% | below 200d |
| UNI-USD | -60.8% | +23.6% | below 200d |
| ATOM-USD | -60.3% | -38.0% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **15 of 38** assets — and 15 of those 15 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-1.0%** vs median buy-and-hold: **+21.3%**
- Median walk-forward degradation: **+88%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+3.0%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.1%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 15/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| XLV | +10.3% | +40.6% | +0.3% | n/a | 20 |
| AAPL | -13.6% | +78.0% | -1.0% | +131% | 20 |
| XLF | -0.2% | +57.1% | +0.4% | +61% | 21 |
| BTC-USD | +1.6% | +5.0% | +4.5% | -2% | 21 |
| ETH-USD | +0.7% | -39.3% | +4.8% | -127% | 30 |
| SPY | -2.2% | +58.9% | -0.1% | +103% | 24 |
| QQQ | -5.6% | +67.6% | -0.3% | +108% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-07. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
