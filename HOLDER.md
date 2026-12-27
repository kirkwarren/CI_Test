# Holder studies

*Six studies on daily prices, 2016-12-20 to 2026-12-18. Prices exclude dividends. VIX from Cboe, cross-checked against FRED (0 sessions without a value). Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-vix.mjs && ./scripts/holder.sh`.*

The stocks are ones we know today did well, so results for "just hold" are flattered. This describes one decade that was mostly rising. It is not a forecast or a recommendation.

## 1. Night and day

What $1 became held only overnight (close to open) or only during the session.

| Asset | Only the night | Only the day |
|---|---|---|
| SPY | $2.44 | $1.32 |
| QQQ | $3.35 | $1.68 |
| AAPL | $1.15 | $10.01 |
| MSFT | $5.33 | $1.34 |
| NVDA | $41.88 | $1.28 |
| GOOGL | $2.20 | $3.14 |
| AMZN | $11.89 | $0.58 |
| META | $2.34 | $2.56 |
| TSLA | $14.64 | $1.93 |
| JPM | $2.98 | $1.18 |
| UNH | $2.13 | $1.01 |
| XOM | $2.21 | $0.77 |

9 of 12 earned more overnight. Trading SPY to collect only the night, by cost per trade:

| Cost | SPY nights |
|---|---|
| 0.00% | +144% |
| 0.01% | +48% |
| 0.02% | -11% |
| 0.05% | -80% |
| 0.10% | -98% |

## 2. The ten best days

| Asset | All days | Without 10 best | Without 10 worst |
|---|---|---|---|
| SPY | $3.21 | $1.69 | $6.25 |
| QQQ | $5.62 | $2.75 | $11.33 |
| AAPL | $11.55 | $4.60 | $28.41 |
| MSFT | $7.12 | $2.87 | $16.40 |
| NVDA | $53.71 | $10.45 | $232.26 |
| GOOGL | $6.93 | $2.92 | $17.52 |
| AMZN | $6.86 | $2.38 | $17.12 |
| META | $5.98 | $1.57 | $28.55 |
| TSLA | $28.26 | $5.17 | $158.67 |
| JPM | $3.52 | $1.32 | $9.13 |
| UNH | $2.15 | $0.84 | $9.33 |
| XOM | $1.71 | $0.75 | $4.21 |
| GLD | $3.10 | $2.05 | $5.28 |
| BTC-USD | $54.76 | $8.18 | $463.11 |

Of SPY's ten best days, 7 came within two weeks of one of its ten worst, and 10 came with the index below its 200-day average. Best: 2025-04-09 (+10.5%), 2020-03-24 (+9.1%), 2020-03-13 (+8.5%).

## 3. Selling early

Bought at every close, judged one year later. After an exit the money sits in cash.

| Asset | Sell at +20% | 3xATR trailing line | Hold one year | Ended green (target / trail / hold) | Worst (target / trail / hold) | Higher at year end than at the +20% sale |
|---|---|---|---|---|---|---|
| SPY | +12% | +2% | +14% | 85% / 52% / 84% | -21% / -17% / -21% | 69% |
| QQQ | +15% | +2% | +21% | 88% / 55% / 87% | -35% / -17% / -35% | 77% |
| AAPL | +17% | +5% | +29% | 92% / 51% / 88% | -31% / -20% / -31% | 69% |
| MSFT | +15% | +3% | +25% | 85% / 53% / 82% | -36% / -18% / -36% | 79% |
| NVDA | +16% | +10% | +76% | 90% / 51% / 79% | -55% / -26% / -55% | 82% |
| GOOGL | +14% | +3% | +29% | 84% / 53% / 79% | -43% / -16% / -43% | 76% |
| AMZN | +12% | +3% | +25% | 82% / 50% / 80% | -52% / -17% / -52% | 65% |
| META | +11% | +3% | +28% | 81% / 47% / 70% | -73% / -31% / -73% | 66% |
| TSLA | +13% | +9% | +85% | 78% / 45% / 63% | -72% / -39% / -72% | 62% |
| JPM | +12% | +1% | +18% | 77% / 43% / 71% | -39% / -24% / -39% | 74% |
| UNH | +10% | -0% | +11% | 77% / 41% / 72% | -59% / -24% / -59% | 64% |
| XOM | +3% | +0% | +12% | 60% / 38% / 60% | -61% / -22% / -61% | 84% |

On average return, the +20% target beat holding on 0 of 12 and the trailing line on 0 of 12. The trailing line cuts the worst case; it does not raise the average.

## 4. The fear gauge

| VIX on the day | Days | Separate spells | SPY 1 month | 3 months | 12 months | Green after 12 |
|---|---|---|---|---|---|---|
| below 15 | 804 | 5 | +0.8% | +1.4% | +12.1% | 90% |
| 15 to 20 | 906 | 7 | +0.6% | +3.0% | +10.4% | 79% |
| 20 to 30 | 648 | 7 | +1.2% | +4.4% | +16.5% | 85% |
| 30 to 40 | 116 | 9 | +4.4% | +7.3% | +21.8% | 79% |
| above 40 | 39 | 3 | +8.7% | +19.8% | +50.4% | 100% |

| First close at 30+ | Deepest further fall within a year | SPY one year later |
|---|---|---|
| 2018-02-05 | -11% | +3% |
| 2018-12-21 | -3% | +33% |
| 2020-02-27 | -25% | +28% |
| 2021-12-01 | -21% | -10% |
| 2022-09-26 | -2% | +17% |
| 2024-08-05 | -4% | +22% |
| 2025-04-03 | -7% | +23% |
| 2026-03-27 | -0% | - |
| 2026-11-20 | -0% | - |

**Waiting for fear versus investing at once** (a quarter at each of VIX 25, 30, 35, 40; 84 monthly starts, three years each, idle cash earns 0): waiting averaged +33%, investing at once +45%. Waiting won 19 of 84. All four parts were used in 45.

## 5. Crash map

Every SPY fall of 10% or more, top to bottom, and what else did on the same dates.

| Fall | SPY | QQQ | NVDA | EFA | XLV | XLE | GLD | TLT | BTC-USD |
|---|---|---|---|---|---|---|---|---|---|
| 2018-01-26 to 2018-04-02 | -10% | -9% | -9% | -9% | -13% | -15% | -1% | -1% | -36% |
| 2018-09-20 to 2018-12-24 | -20% | -22% | -52% | -17% | -15% | -28% | +5% | +4% | -38% |
| 2020-02-19 to 2020-03-23 | -34% | -28% | -32% | -33% | -28% | -57% | -4% | +14% | -32% |
| 2022-01-03 to 2022-10-12 | -25% | -35% | -62% | -30% | -13% | +40% | -7% | -30% | -59% |
| 2025-02-19 to 2025-04-08 | -19% | -23% | -31% | -11% | -9% | -17% | +2% | +0% | -21% |
| 2026-10-06 to 2026-12-15 | -12% | -18% | -50% | -8% | +5% | -11% | -11% | +7% | -48% |

| Mix (reset monthly) | $1 became | Deepest fall |
|---|---|---|
| 100 SPY | $3.21 | -34% |
| 80 SPY / 20 GLD | $3.29 | -28% |
| 60 SPY / 20 GLD / 20 TLT | $2.46 | -24% |

## 6. The same amount every week

| Asset | $100 a week, $52,200 paid in | One-year periods where weekly beat all at once | Worst year, all at once | Worst year, weekly |
|---|---|---|---|---|
| SPY | $100,637 | 19% | -20% | -25% |
| QQQ | $132,331 | 16% | -35% | -23% |
| AAPL | $198,814 | 19% | -31% | -21% |
| MSFT | $130,227 | 19% | -32% | -22% |
| NVDA | $732,120 | 20% | -54% | -44% |
| GOOGL | $163,519 | 22% | -41% | -27% |
| AMZN | $124,584 | 26% | -51% | -34% |
| META | $153,091 | 32% | -72% | -54% |
| TSLA | $398,503 | 42% | -73% | -57% |
| JPM | $113,909 | 26% | -37% | -33% |
| UNH | $56,154 | 28% | -58% | -47% |
| XOM | $99,903 | 45% | -61% | -54% |
| GLD | $101,827 | 24% | -15% | -18% |
| TLT | $37,732 | 61% | -37% | -26% |
| BTC-USD | $258,697 | 37% | -82% | -55% |
