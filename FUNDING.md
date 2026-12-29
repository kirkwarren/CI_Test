# Funding-rate study

*Deribit BTC and ETH perpetuals, hourly, daily rules over 2019-05-03 to 2026-12-28. Experiment A follows an X article ("How to Build a One-Person Quant Trading Lab"); B and C are ours. Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-funding.mjs && ./scripts/funding.sh`.*

Funding is a fee paid between holders of perpetual futures. When it is positive, buyers pay sellers.

## BTC

**A. Buy a 2% hourly drop, hold four hours**

| Period | High funding: trades | Mean before costs | After 0.25% costs | Other drops: trades | Mean before costs | After costs |
|---|---|---|---|---|---|---|
| First 60% | 53 | +0.21% | -0.04% | 315 | +0.28% | +0.03% |
| Next 20% | 8 | -1.28% | -1.53% | 61 | +0.07% | -0.18% |

High minus other: 95% range -1.03% to +0.45%. Not a reliable gain, so the final 20% stays closed.

**B and C. Daily rules**

| Rule | Yearly, first 70% | Benchmark | Monthly t of the difference | Yearly, last 30% | Benchmark | Worst fall | Result |
|---|---|---|---|---|---|---|---|
| B1. Carry, always on (vs T-bills) | +8.0% | +2.4% | 2.93 | +4.6% | +4.1% | -8.0% | fail |
| B2. Carry when funding beats T-bills (120 switches) | +5.2% | +2.4% | 1.53 | +0.0% | +4.1% | -5.0% | fail |
| C. Step aside when crowded (14% of days; vs holding) | +28.1% | +40.8% | -1.20 | -28.3% | -10.2% | -68.4% | fail |

The last 30% starts 2024-10-08. Always-on carry by year, against T-bills:

| | 2019 (part) | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Carry | +2.8% | +9.8% | +17.7% | -2.2% | +7.0% | +10.8% | +5.6% | +1.1% |
| T-bills | +0.7% | +0.4% | +0.0% | +2.0% | +5.2% | +5.1% | +4.1% | +3.8% |

## ETH

**A. Buy a 2% hourly drop, hold four hours**

| Period | High funding: trades | Mean before costs | After 0.25% costs | Other drops: trades | Mean before costs | After costs |
|---|---|---|---|---|---|---|
| First 60% | 81 | +0.29% | +0.04% | 529 | +0.12% | -0.13% |
| Next 20% | 20 | +0.21% | -0.04% | 120 | +0.00% | -0.25% |

High minus other: 95% range -0.39% to +0.71%. Not a reliable gain, so the final 20% stays closed.

**B and C. Daily rules**

| Rule | Yearly, first 70% | Benchmark | Monthly t of the difference | Yearly, last 30% | Benchmark | Worst fall | Result |
|---|---|---|---|---|---|---|---|
| B1. Carry, always on (vs T-bills) | +5.8% | +2.4% | 1.49 | +2.1% | +4.1% | -7.6% | fail |
| B2. Carry when funding beats T-bills (140 switches) | +4.0% | +2.4% | 0.81 | -1.5% | +4.1% | -8.9% | fail |
| C. Step aside when crowded (15% of days; vs holding) | +47.2% | +59.1% | -1.14 | -28.0% | -17.6% | -75.0% | fail |

The last 30% starts 2024-10-08. Always-on carry by year, against T-bills:

| | 2019 (part) | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Carry | -1.6% | +6.5% | +18.8% | -5.9% | +8.2% | +8.8% | +1.0% | +0.7% |
| T-bills | +0.7% | +0.4% | +0.0% | +2.0% | +5.2% | +5.1% | +4.1% | +3.8% |

## Limits

1. Carry leaves the coins and the profit on one exchange. An exchange failure, a frozen account or a forced closure is the main risk, and none of it shows in these numbers.
2. One exchange. Funding on others differs, and this history includes no exchange failure.
3. Prices are hourly closes, not quotes, and fills in a crash would be worse than assumed.
4. Taxes, transfer fees and US access limits are ignored. Not a forecast or a recommendation.
