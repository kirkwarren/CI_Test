# Best-of book: the strongest parts of the shared posts, combined

*Total returns with dividends and T-bill interest, after costs. Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-total.mjs && NODE_USE_ENV_PROXY=1 node scripts/fetch-funding.mjs && ./scripts/bestof.sh`.*

Parts used: the maximum-Sharpe portfolio and GARCH sizing ("AI quant team" post), Bitcoin and Ether funding carry ("one-person quant lab" post), the Bitcoin 200-day trend (closest to passing the "AI hedge fund" gate), and that gate's position caps and pass marks.

An independent rebuild in Python (`scripts/bestof_verify.py`) gives the same results: within 0.1 points a year without borrowing and 0.2 with it.

## Test 1: the ETF part on years we had never looked at

The maximum-Sharpe rule looked best on 2017-2026 data in MODELS.md. 2005-12-02 to 2016-12-23 is a fair test because no earlier study here used it.

| Portfolio | Unseen years: yearly return | Sharpe | Worst fall | Since then: yearly return | Sharpe | Worst fall |
|---|---|---|---|---|---|---|
| Maximum Sharpe | +7.9% | 0.59 | -23.5% | +14.7% | 0.75 | -21.7% |
| Equal weight | +7.5% | 0.42 | -49.6% | +11.6% | 0.64 | -30.4% |
| Inverse volatility | +7.8% | 0.49 | -41.5% | +10.9% | 0.64 | -28.7% |
| 60% SPY, 40% TLT | +7.7% | 0.66 | -31.5% | +8.4% | 0.53 | -27.7% |
| SPY | +7.6% | 0.41 | -55.2% | +14.3% | 0.69 | -33.7% |

Alpha to equal weight in the unseen years: +5.7% a year, t 1.61 (needed 2). **Result: fail.**

## Test 2: the parts combined

2019-09-12 to 2026-12-29, 7.3 years. The start is set by funding data.

| Book | Yearly return | Volatility | Sharpe | Worst fall | 90% range of yearly return | Chance of 30%+ a year | Average exposure |
|---|---|---|---|---|---|---|---|
| **Combined, no borrowing** | +17.4% | 12.8% | 1.10 | -12.6% | +8.6% to +26.7% | 2% | 1.00x |
| Combined at 12% volatility | +16.9% | 13.1% | 1.04 | -19.7% | +7.7% to +27.1% | 2% | 1.08x |
| Combined at 20% volatility | +24.9% | 21.7% | 1.00 | -29.0% | +9.2% to +42.6% | 31% | 1.78x |
| Combined at 30% volatility | +34.1% | 32.0% | 0.99 | -35.3% | +10.5% to +63.1% | 60% | 2.59x |
| Combined at 40% volatility | +42.6% | 41.0% | 1.00 | -41.5% | +10.6% to +84.2% | 73% | 3.32x |
| Only ETFs | +16.5% | 18.0% | 0.78 | -21.7% | +5.6% to +28.0% | 3% | 1.00x |
| Only BTC trend | +23.1% | 43.2% | 0.63 | -54.8% | -7.3% to +67.6% | 36% | 1.00x |
| Only Carry | +5.9% | 2.6% | 1.09 | -7.8% | +3.6% to +8.5% | 0% | 1.00x |
| 60% SPY, 40% TLT | +7.0% | 12.7% | 0.37 | -27.7% | -0.6% to +15.5% | 0% | 1.00x |
| SPY | +14.8% | 19.8% | 0.65 | -33.7% | +3.2% to +28.2% | 3% | 1.00x |

Alpha to SPY without borrowing: +10.0% a year, t 2.41 (needed 3), beta 0.31. **Result: fail.**

**Added after seeing the result, to try to break it:**

| Change | No borrowing: yearly return | Sharpe | Worst fall | At 30% volatility: yearly return | Sharpe | Worst fall |
|---|---|---|---|---|---|---|
| As tested | +17.4% | 1.10 | -12.6% | +34.1% | 0.99 | -35.3% |
| Without BTC trend | +14.0% | 0.83 | -16.7% | +29.4% | 0.85 | -36.8% |
| Without carry | +20.8% | 1.02 | -16.5% | +33.4% | 0.97 | -38.3% |
| Carry earns 6 points a year less (about zero) | +15.6% | 0.98 | -12.7% | +29.0% | 0.87 | -35.5% |
| Equal-weight ETFs instead of maximum Sharpe | +16.0% | 1.02 | -22.0% | +22.0% | 0.71 | -45.8% |
| Costs doubled, borrowing at T-bills + 5% | +17.2% | 1.08 | -12.6% | +25.3% | 0.78 | -36.1% |
| Leaving out 2020 | +14.5% | 0.89 | -11.4% | +25.2% | 0.78 | -31.1% |
| SPY leaving out 2020 | +14.3% | 0.69 | -24.5% | - | - | - |

Sharpe in the first half 1.04, second half 1.18. Correlations: ETFs and BTC trend 0.09, ETFs and carry -0.07, BTC trend and carry -0.01.

| Year | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Combined | -1.0% | +36.9% | +11.9% | +6.8% | +17.2% | +28.6% | +20.4% | +9.1% |
| SPY | +8.2% | +18.4% | +28.7% | -18.2% | +26.2% | +24.9% | +17.7% | +9.2% |

First and last years are partial.

## What 30% and 60% a year would take

Compound growth is roughly cash + Sharpe x volatility - volatility squared / 2. Cash averaged 2.9% here. The combined book's Sharpe is 1.10.

| Volatility | Sharpe needed for 30% a year | For 60% a year |
|---|---|---|
| 10% | 2.39 | 4.46 |
| 20% | 1.27 | 2.31 |
| 30% | 0.93 | 1.62 |
| 40% | 0.78 | 1.30 |

Backtested Sharpes usually shrink. If this one halves to 0.55, the 30% volatility version would grow about +15.9% a year, before the extra cost of borrowing.

## Paper record

Started 2026-12-30. Weights are written once a month, bought at the next close, and never edited. This is the only part that cannot be flattered by hindsight.

| Written 2026-12-30 | Share |
|---|---|
| XLE | 22.0% |
| XLV | 12.6% |
| VNQ | 9.9% |
| XLK | 6.2% |
| T-bills (BTC is below its 200-day average) | 24.4% |
| BTC and ETH carry | 25.0% |

The 20% volatility version holds 2.02 times these amounts.

No results yet.

## Limits

1. The three parts were chosen because they tested best on 2017-2026 data, so Test 2 is flattered. Only Test 1 and the paper record are not.
2. "Chance of 30%+" reshuffles this same 7-year history. It is not the chance of earning 30% in future.
3. The 12 ETFs are funds that exist and are popular today.
4. Carry keeps coins on one exchange. An exchange failure would not show here, which is why it is capped.
5. Borrowing at T-bills + 1.5% with no forced selling is generous for an individual, above all against crypto.
6. Taxes are ignored. Not a forecast or a recommendation.
