# What ERCOT's reserve record says about large-load flexibility

*Draft for discussion. Not filed anywhere. Every number is reproducible from the code in
this folder and public ERCOT files; see README.md.*

Two rulemakings before the Public Utility Commission turn on facts that the public record
can supply and that the filings we read do not contain: how often the grid is actually
short, for how long, and at what time of day. We computed those from the operating
reserves ERCOT reported at each five-minute dispatch run from January 2015 through
December 4, 2025.

## 1. Large Load Demand Management Service (Project 58482, proposed 16 TAC §25.521)

The proposed rule deploys the service "during an EEA event due to an extreme weather
condition," caps offers at $5,000 per MWh and caps spending at $54 million a year. At the
offer cap that buys 10,800 MWh: 1,000 MW for 10.8 hours. Commenters including Google
asked the Commission to state the duration, frequency and size of response it expects to
need, and the Data Center Coalition objected that the rule sets no maximum deployment
duration.

The record from 2015 to 2025:

| Period | Hours with PRC below 2,500 MW | Shortfall below 2,500 MW |
|---|---|---|
| All years, excluding February 14-19, 2021 | 5.8 | about 730 MWh |
| Winter Storm Uri, February 14-19, 2021 | 44 | about 26,000 MWh, with firm load shed holding PRC up |

Outside Uri, the sustained events were August 13, 2015 (96 minutes), August 13 and 15, 2019
(55 and 67 minutes, both declared Level 1 emergencies) and September 6, 2023 (35 minutes,
a declared Level 2 emergency). PRC has not been below 2,000 MW in any event other than Uri.

What follows from that:

- **A summer deployment is small and short.** Every non-winter emergency in eleven years
  would have been covered by a few hundred megawatts for one to two hours. The proposed
  budget is more than ten times the combined shortfall of all of them, and none of them
  fell more than 450 MW below the line.
- **A winter deployment is neither.** In Uri, reserves were below the emergency line for
  most of three days while ERCOT shed up to 20,000 MW. A service sized at 10,800 MWh covers
  about half an hour of that at full depth. If the service is meant chiefly for winter, as
  ERCOT's comments suggest, its cost cap and its lack of a maximum deployment duration
  describe two different products, and the rule should say which one it is buying.
- **A trigger below the emergency line would have been used far more.** PRC was below
  3,000 MW, the Watch level, for about 464 hours outside Uri, almost all before 2023. The
  choice of trigger changes the expected use of the service by two orders of magnitude.

## 2. Transmission cost allocation (4CP and the proposed move to 12CP)

Four-coincident-peak billing gives large customers a strong reason to reduce demand on
summer afternoons. That used to be when the grid was short. It no longer is.

| | 2019 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Of the year's 100 tightest hours, share in June-September between 3 and 6 pm | 64% | 33% | 27% | 0% | 0% |
| Share between 6 and 10 pm, any month | 4% | 32% | 65% | 85% | 92% |
| Reserves at the hour of monthly peak demand (median month) | 6.5 GW | 10.4 GW | 10.8 GW | 15.7 GW | 20.6 GW |
| Lowest reserves in the same month (median month) | 4.7 GW | 5.7 GW | 6.3 GW | 6.4 GW | 8.2 GW |

In 2025 the hour of monthly peak demand was typically the 226th tightest hour of its month.
The hour of peak demand net of wind and solar was typically the second tightest.

Moving from four peaks to twelve does not fix this if the twelve are still peaks of total
demand: the monthly demand peak is the hour in the table above. A coincident-peak charge
that is meant to reward load for being off when the system needs it would have to be
measured on demand net of wind and solar, or on reserves directly.

## 3. How much flexible load fits, and what it rests on

Adding a flat load to each past year and curtailing it whenever it would have pushed
reserves below a floor, the largest load that gives up 0.5% of its energy was:

| How the room is counted | 2024 | 2025 |
|---|---|---|
| Unpromised capacity on thermal plants only | 2.1 GW | 2.3 GW |
| Reported reserves kept above 6,500 MW | 2.0 GW | 4.0 GW |
| Unpromised capacity, spare battery power included | 3.5 GW | 5.8 GW |
| Reported reserves run down to 3,000 MW (outer bound) | 6.9 GW | 8.5 GW |

"Unpromised" capacity comes from ERCOT's unit-level 60-Day SCED Disclosure: each unit's
high sustained limit, less its dispatch, less whatever it owes to an ancillary service.

- The amount is a few gigawatts. Applying the published seasonal-peak method to ERCOT gives
  about 10 GW at the same curtailment rate, which is more than the reserve record supports
  in any year. With 6,500 MW held back, nothing fit in any year before 2024.
- Nearly all of it is battery power. In the 100 tightest hours of 2025, thermal plants on
  line had 1.3 GW of headroom and 11 GW of thermal capacity was on outage; three quarters of
  reported reserves were batteries or interruptible customers. Thermal-only room did not
  grow between 2024 and 2025.
- The flexibility needed is a few hours at a time, in the evening, mostly outside summer
  since 2024: for a 4 GW load in 2025, 72 events on 71 days, none longer than three hours.
  About two hours of storage at the load would have covered it.
- None of that holds in a multi-day winter event. Firm-load-shed curtailability and on-site
  fuel are what address that case, and they are a separate requirement from everyday
  flexibility.

## Limits

System-wide figures only; local transmission is not modelled. Each figure describes one
past year, not a forecast. The unit-level data gives battery power, not state of charge,
which is why the table gives a figure with and without batteries. Eleven years is a short
weather record and the last two summers were mild. ERCOT stopped publishing these reserve
fields with its December 2025 market redesign, so 2026 is not included; demand net of wind
and solar peaked about 5 GW higher in 2026 than in 2025. The method and code were reviewed
independently; see REVIEW.md.
