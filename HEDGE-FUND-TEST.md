# Hiring gate: the "AI hedge fund" pipeline, tested

*24 candidate strategies, fixed before the first run. Selection window 2018-01-24 to 2024-04-16 (6.22 years); holdout 2024-04-17 to 2026-12-18. Rules from an X article (x.com/i/article/2135642206040158208); it names no signals, so the candidate list is ours. Regenerate: `./scripts/hedgefund.sh`.*

## Result

- **Quant gate (alpha t > 3 vs SPY):** 0 of 24 passed.
- **After the Short Seller (doubled costs, 5 best days removed):** 0 hired. The book as written is 100% cash.
- **Alpha decay:** the 13 candidates with positive selection alpha averaged +13.5%/yr before the cut and -2.2%/yr in the holdout. The article's 58% haircut would have predicted +5.7%.
- **Deflated Sharpe > 0.95** (44 trials, including the 20 from PROGRAMS.md): 0.

## Books in the holdout

| Book | Picked | Held after 0.3 correlation cut | Cash | Holdout CAGR | Vol | Sharpe | Max DD | Alpha (t) | Stops hit |
|---|---|---|---|---|---|---|---|---|---|
| As written (t > 3 + Short Seller) | 0 | none | 100% | +0.0% | +0.0% | 0.00 | +0.0% | +0.0% (0.00) | none |
| Looser: t > 2, no Short Seller | 1 | BTC 200d trend 18% | 82% | +1.5% | +7.0% | 0.25 | -10.2% | -0.7% (-0.18) | halved |
| Loosest: any positive alpha | 13 | BTC 200d trend 3%; Stock/bond rebalancing flow 25%; GLD 200d trend 12%; TLT month end 21%; Crypto flush-buy (5d < -20%, 10d hold) 6%; ETF momentum L/S 15%; ETF trend inv-vol 18% | 0% | +4.3% | +5.4% | 0.81 | -9.4% | +1.4% (0.53) | none |
| SPY hold | - | - | 0% | +14.8% | +16.7% | 0.91 | -19.0% | - | - |

SPY in the selection window: +9.7% CAGR, Sharpe 0.56.

## Every candidate

| Candidate | Hunting ground | Alpha | Beta | t | t, costs x2 | Alpha w/o 5 best days | Holdout alpha | Holdout t | Turnover/yr | DSR | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC 200d trend | slow news | +50.0% | 0.20 | 2.31 | 2.29 | +34.4% | -3.9% | -0.18 | 2x | 0.61 | reject |
| BTC 50d trend | slow news | +38.2% | 0.43 | 1.90 | 1.82 | +23.8% | +3.4% | 0.21 | 7x | 0.50 | reject |
| Crypto 200d trend | slow news | +24.1% | 0.24 | 1.69 | 1.66 | +13.6% | -27.4% | -1.29 | 2x | 0.40 | reject |
| Crypto 30d momentum top2 | slow news | +36.6% | 0.85 | 1.25 | 1.03 | +16.7% | +1.5% | 0.04 | 26x | 0.28 | reject |
| Stock/bond rebalancing flow | fixed-date flows | +2.4% | -0.01 | 1.03 | -0.03 | +0.4% | -2.0% | -0.88 | 24x | 0.12 | reject |
| GLD 200d trend | slow news | +4.7% | 0.02 | 0.98 | 0.92 | +2.0% | +18.3% | 1.46 | 2x | 0.14 | reject |
| TLT month end | fixed-date flows | +2.0% | -0.02 | 0.72 | -0.15 | -0.4% | +0.3% | 0.10 | 24x | 0.07 | reject |
| Crypto flush-buy (5d < -20%, 10d hold) | crowded leverage | +7.1% | 0.29 | 0.70 | 0.57 | -0.8% | -0.4% | -0.04 | 5x | 0.13 | reject |
| ETF momentum L/S | slow news | +2.6% | -0.02 | 0.65 | 0.39 | -0.1% | -2.7% | -0.57 | 6x | 0.06 | reject |
| BTC flush-buy (5d < -15%, 10d hold) | crowded leverage | +5.5% | 0.28 | 0.42 | 0.30 | -4.0% | -2.4% | -0.23 | 6x | 0.07 | reject |
| Stock momentum L/S | slow news | +1.4% | 0.05 | 0.21 | 0.05 | -2.3% | -13.6% | -1.49 | 6x | 0.03 | reject |
| ETF trend inv-vol | slow news | +0.4% | 0.28 | 0.15 | 0.03 | -0.4% | +0.5% | 0.14 | 3x | 0.15 | reject |
| SPY 200d trend | slow news | +0.5% | 0.42 | 0.12 | 0.06 | -0.6% | -0.2% | -0.04 | 2x | 0.13 | reject |
| IWM vs SPY relative trend | small caps | -0.1% | -0.01 | -0.03 | -0.51 | -1.3% | -6.5% | -1.78 | 7x | 0.01 | reject |
| Low-vol minus high-vol ETFs | other | -0.7% | -0.13 | -0.28 | -0.66 | -2.0% | -1.8% | -0.45 | 5x | 0.00 | reject |
| SPY turn of month | fixed-date flows | -1.4% | 0.16 | -0.47 | -1.26 | -3.6% | -1.2% | -0.32 | 24x | 0.02 | reject |
| ETF 12m trend long/short | slow news | -2.7% | 0.06 | -0.69 | -0.89 | -4.8% | -0.2% | -0.05 | 4x | 0.00 | reject |
| IWM turn of month | fixed-date flows | -3.6% | 0.17 | -0.93 | -1.55 | -5.9% | -4.7% | -0.88 | 24x | 0.01 | reject |
| SPY dip-buy (5d < -3%, 5d hold) | forced selling | -3.7% | 0.57 | -0.93 | -1.24 | -6.0% | +2.9% | 0.57 | 12x | 0.05 | reject |
| Stock dip-buy (5d < -8%, 10d hold) | forced selling | -4.6% | 0.60 | -1.12 | -1.26 | -7.1% | +4.1% | 0.86 | 6x | 0.04 | reject |
| IWM vs SPY relative reversal | small caps | -3.1% | 0.01 | -1.22 | -3.49 | -4.5% | -5.4% | -1.48 | 55x | 0.00 | reject |
| ETF dip-buy (5d < -5%, 10d hold) | forced selling | -4.1% | 0.46 | -1.40 | -1.59 | -5.8% | +1.7% | 0.54 | 6x | 0.03 | reject |
| Stock weekly reversal L/S | forced selling | -10.3% | 0.10 | -1.64 | -2.86 | -14.2% | -5.0% | -0.53 | 73x | 0.00 | reject |
| ETF weekly reversal L/S | forced selling | -7.7% | 0.17 | -1.90 | -3.83 | -9.9% | -2.3% | -0.41 | 76x | 0.00 | reject |

## What the design can and cannot deliver

- **The bar is high for this much data.** Over 6.22 years, t > 3 needs an information ratio of about 1.20. A real but ordinary edge (0.5) would need about 36 years to clear it. A rejection means "not proven", not "proven worthless".
- **It cannot target 30-100% a year.** The Allocator caps volatility at 10% and never borrows, so a 30% return needs a Sharpe ratio near 3.

## Limits of this test

1. The holdout is not pristine: PROGRAMS.md already reported full-period results for trend and momentum programs, and those informed the candidate list.
2. The stock and crypto names are hindsight winners. SPY is also a poor yardstick for crypto, so crypto "alpha" here is largely crypto going up.
3. Not tested: the 0.5% per-trade risk limit, the 2% bad-day rule, the 10-minute silence rule, earnings drift and funding rates (no intraday, earnings or funding data here).
4. Two candidates were corrected after the first run because the code did not match the name: "IWM vs SPY relative reversal" was trading momentum (t -3.58), and "TLT month end" held one extra day (t 0.23). No candidate was added, dropped or retuned.
5. Backtest only. Nothing here places orders, and nothing here is a forecast or recommendation.
