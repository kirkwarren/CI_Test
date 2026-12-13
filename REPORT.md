# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-13 · crypto through 2026-12-12 (completed UTC days), equities through 2026-12-11 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 3 | **XLV** | etf | 0.86 | +24.2% | +16.7% | 0.68 | +15% | -18% | +10.3% |
| 4 | **XLF** | etf | 0.84 | +8.8% | +1.8% | 0.86 | +16% | -16% | +0.0% |
| 5 | **AMZN** | stock | 0.83 | +14.8% | +5.8% | 0.70 | +33% | -31% | +1.5% |
| 6 | **SPY** | etf | 0.79 | +10.5% | -4.9% | 0.93 | +16% | -19% | -4.1% |
| 7 | **XOM** | stock | 0.79 | +39.5% | +3.8% | 0.73 | +24% | -21% | -3.2% |
| 8 | **JPM** | stock | 0.77 | +10.7% | -5.6% | 1.01 | +24% | -25% | -7.0% |
| 9 | **XLE** | etf | 0.75 | +37.2% | +2.2% | 0.65 | +22% | -22% | -2.4% |
| 10 | **MSFT** | stock | 0.68 | +8.9% | +12.6% | 0.33 | +27% | -35% | -1.9% |

Bottom of the screen: AVAX-USD (0.21), ADA-USD (0.10), DOGE-USD (0.10), ATOM-USD (0.05), DOT-USD (0.01).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.4% | -58.6% | below 200d |
| BCH-USD | -71.6% | -61.3% | below 200d |
| ADA-USD | -70.7% | -57.4% | below 200d |
| DOGE-USD | -68.6% | -51.5% | below 200d |
| XRP-USD | -66.9% | -48.2% | below 200d |
| UNI-USD | -62.9% | +11.7% | below 200d |
| ATOM-USD | -62.1% | -33.0% | below 200d |
| AVAX-USD | -61.3% | -36.3% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 14 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.7%** vs median buy-and-hold: **+20.3%**
- Median walk-forward degradation: **+81%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.2%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.3%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +71.1% | -0.9% | +127% | 20 |
| META | +0.0% | +105.3% | -3.0% | +275% | 21 |
| XLV | +15.4% | +32.0% | +0.3% | n/a | 36 |
| BTC-USD | +1.6% | +10.6% | +5.3% | -41% | 21 |
| ETH-USD | +0.7% | -37.1% | +4.4% | -119% | 29 |
| SPY | -2.2% | +49.9% | +0.8% | +65% | 24 |
| QQQ | -5.6% | +58.7% | +0.4% | +90% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-13. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
