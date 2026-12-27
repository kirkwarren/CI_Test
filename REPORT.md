# Real-Data Quant Screen & Strategy Analysis

*Generated 2026-12-27 · crypto through 2026-12-26 (completed UTC days), equities through 2026-12-24 (last close) · 38 assets (16 crypto via Coinbase, 22 equities/ETFs via Nasdaq)*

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
| 1 | **AAPL** | stock | 0.91 | +30.0% | +21.8% | 0.85 | +27% | -33% | +10.7% |
| 2 | **META** | stock | 0.86 | -11.3% | +33.9% | 0.81 | +39% | -34% | +17.0% |
| 3 | **XLV** | etf | 0.84 | +19.2% | +13.2% | 0.71 | +15% | -18% | +10.9% |
| 4 | **AMZN** | stock | 0.82 | +8.7% | +17.8% | 0.76 | +33% | -31% | +9.3% |
| 5 | **SPY** | etf | 0.82 | +4.5% | +1.5% | 0.99 | +16% | -19% | +0.4% |
| 6 | **XLF** | etf | 0.79 | +1.2% | +4.7% | 0.90 | +16% | -16% | +3.0% |
| 7 | **XOM** | stock | 0.79 | +32.5% | +17.3% | 0.76 | +24% | -22% | +1.6% |
| 8 | **XLE** | etf | 0.77 | +35.8% | +15.3% | 0.68 | +22% | -22% | +2.8% |
| 9 | **MSFT** | stock | 0.72 | +1.9% | +25.1% | 0.41 | +27% | -35% | +3.6% |
| 10 | **QQQ** | etf | 0.72 | +2.6% | -3.6% | 0.87 | +22% | -23% | -1.1% |

Bottom of the screen: AVAX-USD (0.17), ADA-USD (0.12), DOGE-USD (0.12), ATOM-USD (0.03), DOT-USD (0.01).

## "On sale" — furthest below 52-week high (informational only)

A big drawdown is **not** evidence of undervaluation — falling knives dominate this list as often as bargains. Price data alone cannot establish intrinsic value.

| Asset | Below 52w high | 12-1 Mom | Trend |
|-------|----------------|----------|-------|
| DOT-USD | -76.3% | -61.0% | below 200d |
| BCH-USD | -71.6% | -64.7% | below 200d |
| ADA-USD | -69.9% | -57.5% | below 200d |
| DOGE-USD | -67.8% | -53.8% | below 200d |
| XRP-USD | -65.8% | -48.8% | below 200d |
| ATOM-USD | -64.3% | -40.5% | below 200d |
| NEAR-USD | -61.8% | +100.9% | below 200d |
| AVAX-USD | -61.0% | -46.6% | below 200d |

## Strategy vs buy-and-hold (the honest test)

The trend strategy (EMA cross + RSI/vol filter, ATR stops, fractional-Kelly sizing, 10bps round-trip cost) was run on all 38 real series and compared to simply holding the asset:

- Strategy beat buy-and-hold on **16 of 38** assets — and 16 of those 16 "wins" were on assets that lost money to hold (crash-dodging, not out-earning)
- Median strategy return: **-0.8%** vs median buy-and-hold: **+25.7%**
- Median walk-forward degradation: **+57%** of the in-sample edge lost out-of-sample (over the 25 assets with a meaningful in-sample edge; the ratio is undefined near zero)
- Median in-sample→out-of-sample gap across all 36 assets: **+1.5%** in absolute return
- Median per-asset average out-of-sample fold return (cross-asset median): **+0.5%**

*Note: equity buy-and-hold returns exclude dividends (prices are split- but not dividend-adjusted), which biases this comparison IN THE STRATEGY'S FAVOR on dividend payers — the honest count is, if anything, worse than 16/38.*

Selected rows (top-3 screened assets + benchmarks):

| Asset | Strategy | Buy & Hold | WF out-of-sample | WF degradation | Paper trades |
|-------|----------|------------|------------------|----------------|--------------|
| AAPL | -8.3% | +79.0% | -3.0% | +237% | 20 |
| META | +0.0% | +105.9% | +0.0% | +98% | 21 |
| XLV | +13.7% | +33.5% | -0.9% | n/a | 37 |
| BTC-USD | +1.6% | +15.8% | +3.6% | -19% | 21 |
| ETH-USD | +0.7% | -32.7% | +3.3% | -36% | 29 |
| SPY | -6.2% | +55.3% | +1.0% | +74% | 20 |
| QQQ | -5.6% | +65.5% | +2.5% | +39% | 21 |

## What this actually says

1. **The screen is a ranking of past behavior.** The top-ranked assets had the strongest recent momentum, risk-adjusted returns and trend — factors with real academic support, but factor premia are noisy, episodic, and can invert for years.
2. **The active strategy mostly fails to beat holding.** That is the normal, honest result for a simple technical system after costs — and exactly what the hype dashboards never show you.
3. **Walk-forward degradation is the key number.** In-sample results overstate what you would actually have earned; the out-of-sample column is the realistic one.
4. **Paper trading is the correct next step** for anything here — not real capital.

*Data: Coinbase Exchange & Nasdaq public APIs, fetched 2026-12-27. Full per-asset numbers in src/data/realAnalysis.json. Engine + tests in src/engine/.*
