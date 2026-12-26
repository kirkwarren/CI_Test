# One-person desk

*A rule menu, a judge and a referee, after an X article (article 2132097729333469184). Build data ends before 2023-12-18; later data is sealed and opened once per idea, only if the idea passes. Paper only: no broker, no keys, no orders. Commands: `./scripts/desk.sh ideas | search | noise`.*

**Tries counted so far: 60,044** (including 44 strategies from PROGRAMS.md and HEDGE-FUND-TEST.md). Approved for paper: **0**.

## Ideas with a reason

| Asset | Rule | Sharpe (build) | Buy-and-hold | Luck bar | Confidence | Tries at judging | Sealed Sharpe | Verdict |
|---|---|---|---|---|---|---|---|---|
| BTC-USD | cross_20_100_1 | 0.88 | 1.12 | 0.85 | 53.4% | 47 | not opened | REJECT |
| SPY | momentum_5_-1 | -0.42 | 0.64 | 0.85 | 0.0% | 47 | not opened | REJECT |
| TLT | momentum_200_1 | 0.39 | -0.08 | 0.85 | 11.1% | 47 | not opened | REJECT |

- **BTC-USD cross_20_100_1.** Who loses: Holders who sell early into a rise or hang on through a fall, and leveraged traders forced out late. Not a clean guess: PROGRAMS.md and HEDGE-FUND-TEST.md already showed BTC trend rules did well before 2024.
- **SPY momentum_5_-1.** Who loses: Funds that must sell after a bad week (volatility targeting, redemptions) and pay for immediacy. A long-only SPY dip rule already failed in HEDGE-FUND-TEST.md.
- **TLT momentum_200_1.** Who loses: Pension and insurance hedgers who buy duration whatever the rate cycle is doing. TLT trend was only tested before as part of ETF baskets.

## Every rule on every asset

2,000 rules on 30 assets (none skipped). **0** assets had a best rule above 95% confidence after counting all 60,044 tries. 11 would have "passed" if the search were hidden and the winner shown as a lone idea.

| Asset | Best of 2,000 | Sharpe (build) | Luck bar | Confidence | Confidence if the search were hidden |
|---|---|---|---|---|---|
| BTC-USD | cross_2_115_1 | 1.35 | 1.62 | 23.9% | 99.9% |
| ETH-USD | cross_4_50_1 | 1.27 | 1.62 | 17.6% | 99.8% |
| NVDA | cross_40_175_1 | 1.20 | 1.62 | 13.1% | 99.6% |
| SOL-USD | momentum_29_1 | 1.93 | 2.71 | 10.1% | 99.6% |
| DOGE-USD | cross_34_70_-1 | 1.93 | 2.68 | 9.9% | 99.7% |
| LTC-USD | cross_10_50_1 | 1.09 | 1.62 | 7.0% | 99.4% |
| MSFT | cross_36_135_1 | 1.04 | 1.62 | 6.5% | 98.6% |
| VNQ | cross_32_70_-1 | 1.04 | 1.62 | 5.4% | 99.0% |
| XLV | cross_40_130_-1 | 0.98 | 1.62 | 4.1% | 98.3% |
| META | cross_32_55_1 | 0.93 | 1.62 | 2.8% | 97.8% |

Top 10 shown; the rest are in `data/desk/ledger.json`. Sealed data was not opened for any of these.

## Does the judge work?

Simulated markets, 60 per row, 10 years each. The planted edge follows `momentum_5_1` at the stated yearly Sharpe before costs.

| Planted Sharpe | $10,000 in the best of 2,000 (7y build) | Its Sharpe on the last 3y | Passed: 2,000 rules | Passed: 20 rules incl. the real one | Passed: the real one alone |
|---|---|---|---|---|---|
| none (pure noise) | $23,893 | -0.01 | 0/60 | 0/60 | 0/60 |
| 1.00 | $31,623 | 0.43 | 0/60 | 4/60 | 35/60 |
| 2.00 | $84,038 | 2.00 | 33/60 | 54/60 | 60/60 |

## Limits

1. The sealed data is sealed only from this desk. Earlier studies in this repo already looked at the same years.
2. Tries are counted by name, so near-identical rules each count. That makes the bar stricter than it needs to be.
3. Costs are 10bps per unit traded on equities and 25bps on crypto (a flip is two units). Short borrow fees and dividends are not modelled.
4. Nothing here is a forecast or recommendation.
