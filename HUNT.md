# Twelve-gate hunt

*Three ideas, nine versions each on crypto and on ETFs. One version is picked on the first 70% of days, then judged once on the last 30% with doubled costs. Rules after a public card set by an X account (@51bodila); it describes itself as unofficial and not affiliated with the firm it names. Regenerate: `./scripts/hunt.sh`.*

Limits: 25% per position, 50% invested, no new risk after a 2% daily loss, stopped for good 10% below the top. Size is 10% target volatility / 30-day volatility / most positions.

## Crypto: NO TRADE

First 70%: 2020-01-14 to 2024-11-19. Last 30%: 2024-11-20 to 2026-12-20. Costs 25bps a side (50 in the last 30%).

| Idea | Days | Sharpe, first 70% | Return | Stopped by the 10% limit |
|---|---|---|---|---|
| Above its average **(picked)** | 20 | 1.38 | +47.7% | no |
| Above its average | 50 | 1.35 | +50.1% | no |
| Above its average | 100 | 0.45 | +9.6% | 2023-06-06 |
| Strongest third | 90 | 0.98 | +36.5% | no |
| Strongest third | 120 | 1.09 | +43.0% | no |
| Strongest third | 180 | 0.29 | +6.4% | 2023-06-06 |
| Calmest third | 90 | 0.64 | +16.3% | 2022-01-22 |
| Calmest third | 120 | 0.57 | +16.1% | 2022-05-10 |
| Calmest third | 180 | 0.38 | +9.5% | 2022-05-10 |

| Gate | Check | Result | Detail |
|---|---|---|---|
| 1 | Sharpe is not too good to be true (3 or less) | pass | 1.38 |
| 3 | The other side has a name | pass | holders who sell a small gain too early |
| 5 | No number comes from the future | pass | signal on the close, fill at the next open; covered by a test |
| 6 | Beats luck for 9 versions | pass | 1.38 against 0.95 |
| 4 | Makes money after the AI's training date | too early | only 50 days exist, 90 needed |
| 7 | Makes money on the last 30% at double cost | **FAIL** | -5.9% |
| 8 | Two calculations agree within 0.1% | pass | differ by 0.0000% |
| 9 | Size falls when volatility rises | pass | target volatility / 30-day volatility; covered by a test |
| - | Better Sharpe than holding, last 30% | **FAIL** | -0.63 against -0.35 |

| Last 30%, double costs | Return | Sharpe | Worst fall |
|---|---|---|---|
| Above its average, 20 days | -5.9% | -0.63 | -10.3% (stopped 2026-03-27) |
| Holding everything equally | -60.8% | -0.35 | -76.1% |

Without its five best days: -10.6%.

Counting every rule ever tried on this data (60,062), the luck line would be 2.13, which the pick does not reach.

## ETFs: NO TRADE

First 70%: 2017-10-09 to 2024-03-13. Last 30%: 2024-03-14 to 2026-12-18. Costs 10bps a side (20 in the last 30%).

| Idea | Days | Sharpe, first 70% | Return | Stopped by the 10% limit |
|---|---|---|---|---|
| Above its average | 20 | 0.21 | +4.9% | no |
| Above its average | 50 | 0.31 | +8.1% | no |
| Above its average **(picked)** | 100 | 0.31 | +8.4% | no |
| Strongest third | 90 | -0.36 | -6.2% | 2019-05-09 |
| Strongest third | 120 | -0.29 | -7.2% | 2020-02-28 |
| Strongest third | 180 | 0.26 | +8.0% | 2023-02-22 |
| Calmest third | 90 | 0.15 | +3.4% | 2022-09-23 |
| Calmest third | 120 | 0.17 | +3.9% | 2022-09-27 |
| Calmest third | 180 | 0.11 | +2.3% | 2022-09-23 |

| Gate | Check | Result | Detail |
|---|---|---|---|
| 1 | Sharpe is not too good to be true (3 or less) | pass | 0.31 |
| 3 | The other side has a name | pass | holders who sell a small gain too early |
| 5 | No number comes from the future | pass | signal on the close, fill at the next open; covered by a test |
| 6 | Beats luck for 9 versions | **FAIL** | 0.31 against 0.83 |

The last 30% was not opened.

Counting every rule ever tried on this data (60,062), the luck line would be 1.85, which the pick does not reach.

## Notes

1. Gate 2 (a person approves the plan) and gates 10 to 12 (limits, limit changes, broker records) concern live operation and were not scored. Nothing here can place an order.
2. The last 30% is not pristine: other studies in this repo already covered those dates.
3. The limits keep half the account in cash, which earns 0 here, so returns look small next to holding. Sharpe is the fairer comparison.
4. The crypto list was chosen knowing these coins survived. The strongest-third idea needs its market (BTC or SPY) above its 200-day average.
5. Not a forecast or a recommendation.
