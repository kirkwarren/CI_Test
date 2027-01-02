# Real-Data Quant Screen & Strategy Analysis

*Generated 2027-01-02 · crypto through 2027-01-01 (completed UTC days), equities through 2026-12-31 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

> **This report describes the past.** Every number below is a historical
> measurement on real market data — none of it is a prediction, and
> none of it is financial advice. The walk-forward section exists precisely
> to show how much apparent edge evaporates on unseen data.

## Data integrity

Crypto closes were cross-validated across two independent venues (Coinbase vs Kraken):

- BTC-USD: median divergence 0.012% over 720 overlapping days
- ETH-USD: median divergence 0.013% over 720 overlapping days
- SOL-USD: median divergence 0.013% over 720 overlapping days

Caveats: Equity prices are not dividend-adjusted; total-return metrics for high-yield assets are understated. Crypto venue prices differ slightly across exchanges; Coinbase is the canonical source here. All data is daily OHLCV. No intraday, no order-book depth, no survivorship-bias correction on the fixed universe.

## Composite screen — top 10 of 38

Ranked on three transparent, equally-weighted pillars: 12-1 & 6-month momentum, risk-adjusted return (Sharpe + Sortino), and trend vs the 200-day average. Composite ranks past momentum, risk-adjusted return, and trend. It describes history; it does not predict the future. "% below 52w high" is informational only.

| # | Asset | Class | Composite | 12-1 Mom | 6M | Sharpe | Ann.Vol | MaxDD | vs 200d |
|---|-------|-------|-----------|----------|----|--------|---------|-------|---------|
| 1 | **AAPL** | stock | 0.92 | +28.6% | +9.3% | 0.87 | +27% | -33% | +7.4% |
| 2 | **META** | stock | 0.86 | -2.7% | +20.6% | 0.80 | +39% | -34% | +11.4% |
| 3 | **XOM** | stock | 0.85 | +34.0% | +19.4% | 0.78 | +24% | -22% | +3.8% |
| 4 | **XLE** | etf | 0.83 | +40.3% | +17.9% | 0.70 | +22% | -22% | +3.7% |
| 5 | **AMZN** | stock | 0.83 | +12.9% | +11.3% | 0.77 | +33% | -31% | +7.1% |
| 6 | **SPY** | etf | 0.83 | +7.6% | -2.9% | 0.96 | +16% | -19% | -2.0% |
| 7 | **XLV** | etf | 0.82 | +16.1% | +9.7% | 0.64 | +15% | -18% | +9.3% |
| 8 | **XLF** | etf | 0.76 | +3.0% | -1.3% | 0.84 | +16% | -16% | +0.6% |
| 9 | **QQQ** | etf | 0.72 | +8.2% | -7.0% | 0.86 | +22% | -23% | -4.0% |
| 10 | **XLK** | etf | 0.70 | +13.8% | -9.7% | 0.81 | +28% | -26% | -6.5% |

Bottom of the screen: AVAX-USD (0.17), ADA-USD (0.13), DOGE-USD (0.12), ATOM-USD (0.05), DOT-USD (0.00).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -77.6% | -67.0% | below 200d |
| BCH-USD | -72.4% | -64.0% | below 200d |
| DOGE-USD | -71.0% | -54.4% | below 200d |
| ADA-USD | -71.0% | -59.7% | below 200d |
| XRP-USD | -68.9% | -50.7% | below 200d |
| ATOM-USD | -65.9% | -43.9% | below 200d |
| AVAX-USD | -63.3% | -53.0% | below 200d |
| SOL-USD | -60.1% | -44.4% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **16 of 38** assets — and 16 of those 16 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+24.2%**
- Median walk-forward degradation: **+64%** of the in-sample edge lost out-of-sample (over the 26 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+1.8%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.0%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 16/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +81.7% | -0.5% | +111% | 20 |
| META | +0.0% | +103.0% | -0.8% | n/a | 21 |
| XOM | -18.2% | +60.0% | -3.9% | n/a | 20 |
| BTC-USD | +1.6% | +10.4% | +2.1% | +46% | 21 |
| ETH-USD | +0.7% | -30.0% | +4.0% | -11% | 29 |
| SPY | -6.2% | +53.1% | +3.3% | +6% | 20 |
| QQQ | -5.6% | +64.6% | +4.2% | -37% | 20 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2027-01-02. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
