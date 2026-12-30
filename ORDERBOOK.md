# Order-book test: does imbalance pay?

*A test of the main idea in an X article on building a high-frequency trading system, on Deribit's Bitcoin perpetual. Past quotes come from a [tardis.dev](https://tardis.dev) free sample, past trades and live data from Deribit's public API. Regenerate: `scripts/orderbook_fetch.py`, then `scripts/orderbook.py`.*

Imbalance is the share of displayed size on the bid. The claim: when nearly all the size is on one side, the price moves away from it. One basis point (bp) is 0.01%.

Fees on this contract: 3.5 bp to take, 1.5 bp to make. **Taking in and out costs 7.0 bp. Making in and out costs 3.0 bp.**

## 2026-12-30

2.0 hours, 24,422 quotes, 54,700 trades, 8 blocks. Average spread 0.104 bp. Imbalance was strong 2% of the time: 22 signals in 5 blocks.

| After strong imbalance | Mid price moves the predicted way | Right, when it moves | t across blocks |
|---|---|---|---|
| 1s later | +0.382 bp | 79% | 1.5 |
| 10s later | +0.472 bp | 69% | 0.8 |
| 60s later | +0.955 bp | 48% | 1.1 |

| Taking: cross the spread, leave after 10s | Before fees | After fees |
|---|---|---|
| 0 ms delay | +0.369 bp | -6.63 bp |
| 10 ms delay | +0.340 bp | -6.66 bp |
| 100 ms delay | +0.340 bp | -6.66 bp |
| 1000 ms delay | -0.055 bp | -7.05 bp |

| Making: rest an order (73% filled) | Mid vs fill price, 1s later | 10s | 60s | t at 10s |
|---|---|---|---|---|
| Every order | -0.585 bp | -0.529 bp | -0.528 bp | -16.9 |
| Only with imbalance on our side | -0.582 bp | -0.512 bp | +0.224 bp | -3.2 |

A maker needs at least 1.5 bp here on each side just to cover fees.

## 2025-02-01

24.0 hours, 1,356,965 quotes, 65,696 trades, 96 blocks. Average spread 0.050 bp. Imbalance was strong 46% of the time: 7,847 signals in 96 blocks.

| After strong imbalance | Mid price moves the predicted way | Right, when it moves | t across blocks |
|---|---|---|---|
| 1s later | +0.120 bp | 99% | 12.7 |
| 10s later | +0.624 bp | 91% | 17.8 |
| 60s later | +1.154 bp | 71% | 14.3 |

| Taking: cross the spread, leave after 10s | Before fees | After fees |
|---|---|---|
| 0 ms delay | +0.574 bp | -6.43 bp |
| 10 ms delay | +0.572 bp | -6.43 bp |
| 100 ms delay | +0.562 bp | -6.44 bp |
| 1000 ms delay | +0.491 bp | -6.51 bp |

| Making: rest an order (16% filled) | Mid vs fill price, 1s later | 10s | 60s | t at 10s |
|---|---|---|---|---|
| Every order | -1.300 bp | -1.909 bp | -2.035 bp | -37.6 |
| Only with imbalance on our side | -1.464 bp | -2.016 bp | -2.114 bp | -16.4 |

A maker needs at least 1.5 bp here on each side just to cover fees.

## Limits

1. 2 samples, 26 hours in all, on one contract. The plan was 28 days; the free source reached its transfer limit.
2. Any 2026 sample was recorded live, where quotes arrive in slices of roughly 200 ms, so it cannot show the fastest moves.
3. Results average the blocks equally, so a sample with few signals says little about the signal or about delay.
4. Queue position is estimated from displayed size. Not a forecast or a recommendation.
