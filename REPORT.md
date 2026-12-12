# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-12 · crypto through 2026-12-11 (completed UTC days), equities through 2026-12-11 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.91 | +27.6% | +16.3% | 0.82 | +27% | -33% | +9.6% |
| 2 | **XLV** | etf | 0.86 | +24.2% | +16.7% | 0.72 | +15% | -18% | +10.3% |
| 3 | **META** | stock | 0.86 | -3.3% | +21.2% | 0.81 | +39% | -34% | +9.5% |
| 4 | **XLF** | etf | 0.84 | +8.8% | +1.8% | 0.89 | +16% | -16% | +0.0% |
| 5 | **AMZN** | stock | 0.83 | +14.8% | +5.8% | 0.71 | +33% | -31% | +1.5% |
| 6 | **SPY** | etf | 0.79 | +10.5% | -4.9% | 0.95 | +16% | -19% | -4.1% |
| 7 | **XOM** | stock | 0.78 | +39.5% | +3.8% | 0.74 | +24% | -21% | -3.2% |
| 8 | **JPM** | stock | 0.76 | +10.7% | -5.6% | 1.02 | +24% | -25% | -7.0% |
| 9 | **XLE** | etf | 0.74 | +37.2% | +2.2% | 0.67 | +22% | -22% | -2.4% |
| 10 | **MSFT** | stock | 0.68 | +8.9% | +12.6% | 0.33 | +27% | -35% | -1.9% |

Bottom of the screen: AVAX-USD (0.20), ADA-USD (0.12), DOGE-USD (0.10), ATOM-USD (0.05), DOT-USD (0.01).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.2% | -59.4% | below 200d |
| BCH-USD | -71.2% | -60.3% | below 200d |
| ADA-USD | -70.3% | -59.1% | below 200d |
| DOGE-USD | -68.8% | -51.9% | below 200d |
| XRP-USD | -67.0% | -48.3% | below 200d |
| UNI-USD | -63.1% | +12.3% | below 200d |
| ATOM-USD | -62.0% | -36.2% | below 200d |
| AVAX-USD | -61.5% | -36.6% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 14 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.7%** vs median buy-and-hold: **+20.4%**
- Median walk-forward degradation: **+95%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.9%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.4%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +73.9% | -1.5% | +148% | 20 |
| XLV | +15.4% | +34.4% | +0.4% | n/a | 36 |
| META | +0.0% | +105.7% | -1.7% | +193% | 21 |
| BTC-USD | +1.6% | +9.4% | +5.2% | -62% | 21 |
| ETH-USD | +0.7% | -35.9% | +4.5% | -114% | 29 |
| SPY | -2.2% | +52.0% | +0.1% | +97% | 24 |
| QQQ | -5.6% | +60.7% | +0.4% | +90% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-12. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
