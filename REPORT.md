# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-08 · crypto through 2026-12-07 (completed UTC days), equities through 2026-12-07 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **XLV** | etf | 0.90 | +20.1% | +21.4% | 0.81 | +15% | -18% | +14.3% |
| 2 | **AAPL** | stock | 0.89 | +22.6% | +15.9% | 0.85 | +27% | -33% | +13.7% |
| 3 | **XLF** | etf | 0.87 | +7.2% | +8.2% | 0.99 | +16% | -16% | +3.8% |
| 4 | **XOM** | stock | 0.84 | +41.1% | +6.9% | 0.81 | +24% | -21% | +3.0% |
| 5 | **XLE** | etf | 0.81 | +33.7% | +7.1% | 0.75 | +22% | -22% | +3.9% |
| 6 | **JPM** | stock | 0.80 | +6.7% | +1.2% | 1.10 | +24% | -25% | -3.3% |
| 7 | **AMZN** | stock | 0.77 | +13.6% | +4.1% | 0.73 | +33% | -31% | +3.1% |
| 8 | **NEAR-USD** | crypto | 0.77 | +119.2% | +42.3% | 0.59 | +109% | -89% | +2.4% |
| 9 | **SPY** | etf | 0.77 | +7.1% | -2.4% | 1.02 | +16% | -19% | -1.9% |
| 10 | **META** | stock | 0.74 | -8.5% | +11.1% | 0.77 | +39% | -34% | +3.7% |

Bottom of the screen: AVAX-USD (0.19), ADA-USD (0.12), DOGE-USD (0.10), ATOM-USD (0.08), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -77.0% | -57.2% | below 200d |
| ADA-USD | -72.5% | -56.5% | below 200d |
| BCH-USD | -71.7% | -58.3% | below 200d |
| DOGE-USD | -68.0% | -48.4% | below 200d |
| XRP-USD | -66.5% | -43.1% | below 200d |
| AVAX-USD | -62.3% | -39.0% | below 200d |
| UNI-USD | -61.8% | +32.2% | below 200d |
| ATOM-USD | -60.7% | -36.8% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **14 of 38** assets — and 14 of those 14 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-1.0%** vs median buy-and-hold: **+21.8%**
- Median walk-forward degradation: **+85%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 34 assets: **+2.6%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **-0.4%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 14/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| XLV | +9.6% | +40.3% | +0.4% | n/a | 20 |
| AAPL | -8.3% | +78.6% | -1.4% | +133% | 20 |
| XLF | -0.2% | +55.7% | -0.9% | +185% | 21 |
| BTC-USD | +1.6% | +8.4% | +4.8% | -11% | 21 |
| ETH-USD | +0.7% | -38.4% | +4.4% | -154% | 30 |
| SPY | -2.2% | +56.7% | +0.1% | +97% | 24 |
| QQQ | -5.6% | +64.3% | +1.6% | +57% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-08. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
