# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-03 · crypto through 2026-12-02 (completed UTC days), equities through 2026-12-02 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.89 | +19.5% | +13.1% | 0.90 | +27% | -33% | +14.6% |
| 2 | **XLV** | etf | 0.86 | +18.9% | +24.6% | 0.80 | +15% | -18% | +13.6% |
| 3 | **XLF** | etf | 0.85 | +8.8% | +12.5% | 1.02 | +16% | -16% | +5.7% |
| 4 | **JPM** | stock | 0.82 | +10.2% | +8.1% | 1.15 | +24% | -25% | -0.1% |
| 5 | **NEAR-USD** | crypto | 0.82 | +113.9% | +20.0% | 0.65 | +108% | -89% | +11.1% |
| 6 | **SPY** | etf | 0.79 | +10.6% | -2.0% | 1.09 | +16% | -19% | +0.6% |
| 7 | **XOM** | stock | 0.79 | +54.1% | +6.9% | 0.78 | +24% | -21% | +3.7% |
| 8 | **XLE** | etf | 0.77 | +47.3% | +8.4% | 0.73 | +22% | -22% | +6.1% |
| 9 | **AMZN** | stock | 0.77 | +5.0% | +5.0% | 0.77 | +33% | -31% | +6.3% |
| 10 | **META** | stock | 0.68 | -5.3% | +3.7% | 0.80 | +39% | -34% | +3.0% |

Bottom of the screen: XLM-USD (0.17), DOGE-USD (0.13), ADA-USD (0.09), ATOM-USD (0.05), DOT-USD (0.02).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -72.2% | -58.5% | below 200d |
| ADA-USD | -69.5% | -56.6% | below 200d |
| BCH-USD | -67.4% | -49.4% | below 200d |
| DOGE-USD | -61.9% | -49.2% | below 200d |
| XRP-USD | -60.5% | -42.0% | below 200d |
| AVAX-USD | -56.9% | -38.5% | below 200d |
| ATOM-USD | -56.1% | -39.5% | below 200d |
| UNI-USD | -53.7% | +19.6% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **13 of 38** assets — and 13 of those 13 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-1.0%** vs median buy-and-hold: **+40.2%**
- Median walk-forward degradation: **+70%** of the in-sample edge lost out-of-sample (over the 24 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 33 assets: **+2.5%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.5%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 13/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -13.6% | +85.3% | -0.2% | +105% | 20 |
| XLV | +9.1% | +39.2% | +1.2% | n/a | 20 |
| XLF | -0.2% | +58.3% | -2.3% | n/a | 21 |
| BTC-USD | +0.4% | +40.2% | +3.7% | -5% | 20 |
| ETH-USD | +0.7% | -26.7% | +3.9% | -136% | 30 |
| SPY | -2.2% | +61.8% | +0.4% | +91% | 24 |
| QQQ | -5.6% | +72.5% | +2.3% | +54% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-03. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
