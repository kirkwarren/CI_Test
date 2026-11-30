# Program Lab — what portfolio-level programs actually returned

*24 pre-registered programs on the 10-year deep history (2018-01-02 to 2026-11-25, 8.9 years after the lookback warm-up). Monthly rebalance, signals from the prior close, costs and borrowing charged. Regenerate: `./scripts/programs.sh`.*

## Verdict on the 30-100% target

No program reached a 30% compound annual return over the full period.

Deflated Sharpe survivors (DSR > 0.95 across the 20 non-benchmark trials): **0**. SPY buy-and-hold over the same period: +11.8% CAGR, Sharpe 0.68, max drawdown -34.1%.

## Results

### benchmark

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY hold | +11.8% | +19.1% | 0.68 | -34.1% | -19.5% | +8.9% / +14.7% | +1.8% to +22.7% | 0% | 1.00x | - |
| 60/40 SPY/TLT | +5.3% | +12.1% | 0.49 | -28.6% | -24.8% | +4.9% / +5.7% | -1.6% to +12.7% | 0% | 1.00x | - |
| Equal-weight 12 ETFs | +8.6% | +15.8% | 0.60 | -30.7% | -14.9% | +6.4% / +10.8% | -0.6% to +17.9% | 0% | 1.00x | - |
| BTC hold | +17.3% | +63.8% | 0.57 | -81.2% | -74.7% | +16.8% / +17.9% | -16.2% to +75.2% | 40% | 1.00x | - |

### etf

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| ETF momentum top3 12m | +10.3% | +18.3% | 0.62 | -23.9% | -6.7% | +10.0% / +10.5% | +1.9% to +20.2% | 0% | 1.00x | 0.75 |
| ETF momentum top3 6m | +7.5% | +19.9% | 0.46 | -33.5% | -13.2% | +9.5% / +5.5% | -1.6% to +17.2% | 0% | 1.00x | 0.57 |
| ETF momentum top5 12m | +10.7% | +16.8% | 0.69 | -23.6% | -10.7% | +9.3% / +12.1% | +1.8% to +20.3% | 0% | 1.00x | 0.80 |
| ETF dual momentum top3 | +9.6% | +18.1% | 0.60 | -23.9% | -6.7% | +10.1% / +9.1% | +0.8% to +19.1% | 0% | 0.95x | 0.72 |
| ETF trend inv-vol | +5.0% | +8.5% | 0.61 | -11.8% | -7.9% | +5.4% / +4.5% | +0.6% to +9.2% | 0% | 0.67x | 0.73 |
| ETF trend, 10% vol target | +3.6% | +11.8% | 0.36 | -19.0% | -14.3% | +3.1% / +4.1% | -2.6% to +9.7% | 0% | 0.89x | 0.45 |

### full (hindsight universe)

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| Full momentum top5 12m | +17.4% | +50.2% | 0.57 | -65.5% | -42.9% | +22.0% / +12.9% | -11.9% to +53.5% | 26% | 1.00x | 0.69 |
| Full momentum top5 6m | +12.9% | +49.7% | 0.50 | -67.5% | -38.6% | +31.4% / -2.9% | -13.9% to +51.4% | 22% | 1.00x | 0.61 |
| Full dual momentum top5 | +17.4% | +50.1% | 0.57 | -65.5% | -42.9% | +22.1% / +12.9% | -10.5% to +55.6% | 27% | 0.98x | 0.69 |
| Full trend inv-vol | +9.9% | +10.7% | 0.94 | -14.8% | -6.6% | +13.2% / +6.8% | +3.8% to +16.1% | 0% | 0.67x | 0.94 |

### crypto

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| BTC 200d trend | +27.2% | +50.7% | 0.73 | -66.8% | -61.0% | +26.4% / +28.1% | -0.5% to +75.9% | 54% | 0.65x | 0.84 |
| BTC+ETH 200d trend | +14.7% | +51.9% | 0.53 | -78.8% | -60.0% | +24.4% / +5.7% | -13.2% to +55.8% | 25% | 0.59x | 0.64 |

### blend

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| 80% ETF trend + 20% BTC trend | +11.5% | +13.5% | 0.87 | -20.7% | -16.3% | +12.8% / +10.1% | +3.8% to +21.2% | 0% | 0.66x | 0.92 |

### leveraged

| Program | CAGR | Vol | Sharpe | Max DD | Worst year | CAGR 1st / 2nd half | Bootstrap 5-95% CAGR | P(CAGR ≥ 30%) | Avg gross | DSR |
|---|---|---|---|---|---|---|---|---|---|---|
| 60/40 @ 20% vol | +0.2% | +24.6% | 0.13 | -45.2% | -37.3% | -1.7% / +2.2% | -11.7% to +14.9% | 0% | 2.00x | 0.21 |
| 60/40 @ 30% vol | -0.8% | +32.5% | 0.14 | -60.5% | -50.2% | -2.7% / +1.0% | -16.6% to +17.9% | 1% | 2.61x | 0.22 |
| ETF trend @ 20% vol | +4.1% | +21.3% | 0.30 | -31.9% | -20.8% | +3.7% / +4.5% | -6.4% to +16.6% | 0% | 1.59x | 0.38 |
| ETF trend @ 30% vol | +6.1% | +25.2% | 0.36 | -35.5% | -23.3% | +6.3% / +5.9% | -5.8% to +19.7% | 0% | 1.92x | 0.46 |
| Full trend @ 20% vol | +10.9% | +22.5% | 0.57 | -32.1% | -19.5% | +12.5% / +9.4% | -0.9% to +25.9% | 2% | 1.38x | 0.69 |
| Full trend @ 30% vol | +15.8% | +28.7% | 0.66 | -36.3% | -20.0% | +19.1% / +12.6% | +0.6% to +35.6% | 13% | 1.77x | 0.77 |
| Full trend @ 40% vol | +19.0% | +31.4% | 0.71 | -39.0% | -20.3% | +25.3% / +13.0% | +1.7% to +41.2% | 21% | 1.93x | 0.82 |

## How to read this

1. **CAGR 1st / 2nd half** splits the period in two. A program whose return sits mostly in one half was riding one regime, not a repeatable edge.
2. **Bootstrap 5-95%** resamples 21-day blocks of the program's own history. A wide band means the headline CAGR is one draw from a wide range.
3. **The "full" universe was picked in hindsight.** Its stock and crypto names were known winners when the list was built, so momentum and trend programs on it are flattered. The ETF rows are the fair test.
4. **Leverage scales return and drawdown together.** It raises CAGR only while Sharpe holds up, and the borrowing cost and volatility drag grow with it.
5. **Prices exclude dividends and cash earns 0**, which understates the equity and bond programs by roughly their yield. The leveraged rows pay 5%/yr to borrow but collect no dividends or coupons, so they are biased low; read them as a floor, not a fair estimate.
6. **Nothing here is a forecast or a recommendation.** It describes one 9-year path that included a long equity bull market and two crypto cycles.
