# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-30 · crypto through 2026-12-29 (completed UTC days), equities through 2026-12-29 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.92 | +31.1% | +18.7% | 0.90 | +27% | -33% | +9.6% |
| 2 | **META** | stock | 0.86 | -5.2% | +28.2% | 0.82 | +39% | -34% | +14.5% |
| 3 | **XLE** | etf | 0.84 | +39.5% | +18.8% | 0.71 | +22% | -22% | +4.4% |
| 4 | **XOM** | stock | 0.84 | +34.5% | +19.1% | 0.77 | +24% | -22% | +3.2% |
| 5 | **AMZN** | stock | 0.82 | +9.3% | +15.0% | 0.78 | +33% | -31% | +8.9% |
| 6 | **XLV** | etf | 0.82 | +18.0% | +14.5% | 0.66 | +15% | -18% | +10.8% |
| 7 | **SPY** | etf | 0.81 | +5.5% | -1.4% | 1.00 | +16% | -19% | -0.2% |
| 8 | **XLF** | etf | 0.80 | +2.8% | +4.4% | 0.88 | +16% | -16% | +2.7% |
| 9 | **QQQ** | etf | 0.72 | +4.3% | -8.4% | 0.89 | +22% | -23% | -2.1% |
| 10 | **JPM** | stock | 0.70 | -1.5% | -4.9% | 0.96 | +24% | -25% | -4.7% |

Bottom of the screen: AVAX-USD (0.17), ADA-USD (0.14), DOGE-USD (0.12), ATOM-USD (0.04), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -77.3% | -65.4% | below 200d |
| BCH-USD | -72.6% | -64.8% | below 200d |
| ADA-USD | -70.9% | -59.2% | below 200d |
| DOGE-USD | -69.5% | -53.2% | below 200d |
| XRP-USD | -68.1% | -49.2% | below 200d |
| ATOM-USD | -65.8% | -40.8% | below 200d |
| AVAX-USD | -62.8% | -48.3% | below 200d |
| NEAR-USD | -61.3% | +94.5% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **16 of 38** assets — and 16 of those 16 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+23.2%**
- Median walk-forward degradation: **+62%** of the in-sample edge lost out-of-sample (over the 27 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+1.7%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.0%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 16/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +85.0% | -0.5% | +111% | 20 |
| META | +0.0% | +108.5% | -0.8% | n/a | 21 |
| XLE | -28.2% | +48.9% | -3.7% | n/a | 20 |
| BTC-USD | +1.6% | +13.6% | +2.2% | +40% | 21 |
| ETH-USD | +0.7% | -32.7% | +3.6% | -10% | 29 |
| SPY | -6.2% | +55.8% | +3.3% | +6% | 20 |
| QQQ | -5.6% | +67.6% | +4.2% | -37% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-30. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
