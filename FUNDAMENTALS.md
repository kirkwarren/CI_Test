# Company accounts: does the data help?

*An X post (@zhanx888) listing five free research tools prompted this. It gives no strategy or results, so the tests are ours. Regenerate: `NODE_USE_ENV_PROXY=1 node scripts/fetch-fundamentals.mjs && ./scripts/fundamentals.sh`.*

Sources: Kenneth French's data library (all US stocks, including those that failed), SEC company facts, Yahoo.

## 1. Does it pay across all US stocks?

Each row buys the stocks that score well and bets against those that score badly. 1963-07 to 2026-10, before trading costs.

| Factor | Picks stocks with | Uses | Yearly, whole period | t | 1963-1992 | 1993-2009 | 2010-now | t since 2010 | Worst fall | Alive? |
|---|---|---|---|---|---|---|---|---|---|---|
| Value | cheap against book value | accounts | +3.6% | 2.77 | +5.1% | +4.9% | -0.3% | -0.13 | -58% | no |
| Profitability | high operating profit | accounts | +2.9% | 2.91 | +2.6% | +4.8% | +1.6% | 0.80 | -42% | no |
| Investment | slow asset growth | accounts | +3.0% | 3.33 | +3.6% | +4.3% | +0.7% | 0.38 | -28% | no |
| Momentum | best past year | price | +7.1% | 3.87 | +9.8% | +6.6% | +2.9% | 0.90 | -58% | no |
| All four, equal |  |  | +4.2% | 5.90 | +5.3% | +5.1% | +1.2% | 0.92 | -22% | no |

Correlation of the four-factor mix with the market: -0.39.

## 2. Can you buy it?

Funds that follow these ideas, against SPY over the same months, dividends included.

| Fund | Idea | Since | Yearly return | SPY | Sharpe | SPY | Alpha | t | Result |
|---|---|---|---|---|---|---|---|---|---|
| QUAL | profitability | 2013-08 | +13.5% | +13.9% | 0.83 | 0.86 | -0.2% | -0.23 | fail |
| VLUE | value | 2013-05 | +13.3% | +14.1% | 0.70 | 0.88 | -1.3% | -0.52 | fail |
| MTUM | momentum | 2013-05 | +14.8% | +14.1% | 0.80 | 0.88 | +1.1% | 0.42 | fail |
| USMV | calm stocks | 2011-11 | +11.7% | +14.7% | 0.90 | 0.95 | +1.1% | 0.69 | fail |

None passed, so nothing was added to the combined book.

## 3. What growth do today's prices need?

Prices of 2026-12-29, filings from the SEC. "Growth needed" is how fast free cash flow must grow each year for ten years to earn a buyer 9% a year.

| Company | Accounts to | Market value | Cash from operations | Investment spending | Free cash flow after stock pay | Growth needed | Sales growth, last 5 years | Growth needed if investment spending were zero |
|---|---|---|---|---|---|---|---|---|
| GOOGL | 2026-09-30 | $3532bn | $180bn | $160bn | -$11bn | no free cash flow | +15% | +7% |
| AMZN | 2026-09-30 | $2994bn | $168bn | $215bn | -$67bn | no free cash flow | +12% | +5% |
| TSLA | 2026-09-30 | $1361bn | $19bn | $15bn | -$1bn | no free cash flow | +17% | +26% |
| META | 2026-09-30 | $1858bn | $133bn | $104bn | $2bn | +62% | +17% | +3% |
| MSFT | 2026-09-30 | $3439bn | $196bn | $136bn | $47bn | +22% | +14% | +4% |
| AAPL | 2026-09-26 | $5055bn | $145bn | $9bn | $122bn | +15% | +6% | +14% |
| NVDA | 2026-10-25 | $3389bn | $159bn | $10bn | $141bn | +7% | +72% | +6% |
| UNH | 2026-09-30 | $319bn | $26bn | $3bn | $22bn | +1% | +10% | -1% |

Checks: every cash statement shown adds up to within 0.4% of operating cash. Left out: XOM (last filing data 2026-03-31). JPM is left out because free cash flow does not describe a bank.

## Limits

1. Factor returns are before costs and include betting against stocks, which is expensive for an individual.
2. The valuation is one formula. A point more or less on the 9% changes every answer, and cash held and debt are ignored.
3. The companies were chosen as past winners. The table describes prices; it has not been tested as a trading signal.
4. Not a forecast or a recommendation.
