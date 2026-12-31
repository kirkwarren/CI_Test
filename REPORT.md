# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-31 · crypto through 2026-12-30 (completed UTC days), equities through 2026-12-30 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.91 | +29.3% | +15.5% | 0.88 | +27% | -33% | +8.4% |
| 2 | **META** | stock | 0.86 | -3.8% | +15.1% | 0.80 | +39% | -34% | +11.7% |
| 3 | **XLE** | etf | 0.83 | +39.4% | +18.7% | 0.70 | +22% | -22% | +3.6% |
| 4 | **XOM** | stock | 0.83 | +34.0% | +18.7% | 0.76 | +24% | -22% | +2.5% |
| 5 | **AMZN** | stock | 0.83 | +11.5% | +12.5% | 0.77 | +33% | -31% | +7.9% |
| 6 | **SPY** | etf | 0.82 | +6.6% | -2.2% | 0.98 | +16% | -19% | -1.1% |
| 7 | **XLV** | etf | 0.82 | +17.6% | +13.3% | 0.65 | +15% | -18% | +10.1% |
| 8 | **XLF** | etf | 0.77 | +2.8% | +1.2% | 0.86 | +16% | -16% | +1.6% |
| 9 | **QQQ** | etf | 0.73 | +6.0% | -7.7% | 0.88 | +22% | -23% | -2.9% |
| 10 | **MSFT** | stock | 0.71 | +0.0% | +20.3% | 0.41 | +27% | -35% | +2.4% |

Bottom of the screen: XLM-USD (0.16), ADA-USD (0.15), DOGE-USD (0.13), ATOM-USD (0.05), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.4% | -63.5% | below 200d |
| BCH-USD | -71.6% | -64.3% | below 200d |
| ADA-USD | -70.0% | -58.1% | below 200d |
| DOGE-USD | -69.0% | -51.9% | below 200d |
| XRP-USD | -67.8% | -49.8% | below 200d |
| ATOM-USD | -65.2% | -39.5% | below 200d |
| AVAX-USD | -61.9% | -47.6% | below 200d |
| SOL-USD | -58.9% | -42.0% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **16 of 38** assets — and 16 of those 16 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+22.4%**
- Median walk-forward degradation: **+62%** of the in-sample edge lost out-of-sample (over the 27 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+1.7%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.0%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 16/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +83.1% | -0.5% | +111% | 20 |
| META | +0.0% | +103.6% | -0.8% | n/a | 21 |
| XLE | -28.2% | +47.9% | -3.7% | n/a | 20 |
| BTC-USD | +1.6% | +13.0% | +2.2% | +36% | 21 |
| ETH-USD | +0.7% | -32.2% | +3.5% | -9% | 29 |
| SPY | -6.2% | +54.4% | +3.3% | +6% | 20 |
| QQQ | -5.6% | +66.3% | +4.2% | -37% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-31. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
