# What ERCOT's reserve record says about large-load flexibility

*Draft for discussion. Not filed anywhere. Every number is reproducible from the code in
this folder and public ERCOT files; see README.md.*

*Updated December 24, 2026.* The PUC adopted the transmission cost rule (Project 58000) on
December 17. The Large Load Demand Management Service (Project 58482) is still open: its
comment period closed September 4 and no adoption order has been filed. The two are now
linked. The transmission charge gives new large loads no reason to curtail, so energy
prices and that service are the signals left.

The figures come from the reserves ERCOT reported at each five-minute dispatch run from
January 2015 to December 4, 2025, and from unit-level dispatch and battery state of charge
through October 25, 2026.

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
- **A winter deployment is neither.** In Uri, PRC was below the emergency line for 44
  hours over three days while ERCOT shed up to 20,000 MW. A service sized at 10,800 MWh covers
  about half an hour of that at full depth. If the service is meant chiefly for winter, as
  ERCOT's comments suggest, its cost cap and its lack of a maximum deployment duration
  describe two different products, and the rule should say which one it is buying.
- **A trigger below the emergency line would have been used far more.** PRC was below
  3,000 MW, the Watch level, for about 464 hours outside Uri, almost all before 2023. The
  choice of trigger changes the expected use of the service by two orders of magnitude.

## 2. What the adopted transmission rule leaves open (Project 58000)

The rule replaces four summer peaks with twelve monthly ones, still measured on total
demand less exports and wholesale storage load, over 30-minute intervals. The Commission
said it wants to keep "a signal for a voluntary reduction in demand." This is where that
signal would have fallen:

| Billing year (October to September) | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|
| Median tightness rank of the 12 billing hours within their month | 99th | 254th | 399th |
| Median rank of the monthly peaks net of wind and solar | 5th | 2nd | 5th |
| Billing hours among the tightest 10% of their month | 5 of 12 | 2 of 12 | 2 of 12 |
| Net-peak hours among the tightest 10% | 11 of 12 | 11 of 12 | 12 of 12 |
| Median reserves at the billing hours | 12.5 GW | 16.7 GW | 24.3 GW |

A month has about 720 hours. December to February are the exception: demand and net demand
peak on the same cold mornings.

New large loads are billed for 15 years on the greatest of 85% of contracted demand, their
own highest demand, and their 12CP demand. Curtailing does not lower that. The Commission
declined separate treatment for flexible loads, saying they can respond to energy prices.
What energy prices paid, per kW of load, for being off in the tightest 0.5% of hours:

| 2019 | 2022 | 2023 | 2024 | 2025 | 2026 to Oct 25 |
|---|---|---|---|---|---|
| $93 | $67 | $104 | $25 | $5 | $8 |

The 2026 transmission rate is $75.53 per kW-year (Docket 59080).

Two fair objections. The charge exists to pay for wires, and the Commission holds that
resource adequacy is not what drives transmission cost. And ERCOT's market monitor, which
noted the gap between total and net peaks in its August 2026 comments, wants less
coincident-peak response, not a better-aimed version. Our point is narrower: the rule should
not be counted on to bring load down when the grid is short.

## 3. How much flexible load fits, and what it rests on

Adding a flat load to each past year and curtailing it whenever it would have pushed
reserves below a floor, the largest load that gives up 0.5% of its energy was:

| How the room is counted | 2024 | 2025 |
|---|---|---|
| No reserve award: thermal plants already on line | 0.6 GW | 0.5 GW |
| No reserve award: plus thermal plants off but available | 2.1 GW | 2.3 GW |
| Reported reserves kept above 6,500 MW | 2.0 GW | 4.0 GW |
| No reserve award: plus spare battery power | 3.5 GW | 5.8 GW |
| Reported reserves run down to 3,000 MW (outer bound) | 6.9 GW | 8.5 GW |

The "no reserve award" rows come from ERCOT's unit-level 60-Day SCED Disclosure: each
unit's high sustained limit, less its dispatch, less its ancillary-service award. The
2024 rows start on January 24 and miss that month's winter storm.

- The amount is a few gigawatts. Applying the published seasonal-peak method to ERCOT gives
  about 10 GW at the same curtailment rate, which is more than the reserve record supports
  in any year. With 6,500 MW held back, nothing fit in any year before 2024.
- More than half of it rests on batteries, and all of the growth does. In the 100 tightest
  hours of 2025, thermal plants on line were producing 45.1 of the 46.6 GW they could;
  batteries were 56% of reported reserves and interruptible customers another 16%. Room on
  thermal plants did not grow between 2024 and 2025, and most of it is cold units that
  would have to be started hours ahead.
- The flexibility needed is a few hours at a time, in the evening, mostly outside summer
  since 2024: for a 4 GW load in 2025, 72 events on 71 days, none longer than three hours.
  About two hours of storage at the load would have covered it.
- None of that holds in a multi-day winter event. Firm-load-shed curtailability and on-site
  fuel are what address that case, and they are a separate requirement from everyday
  flexibility.

### 2026

ERCOT's reserve figures stop in December 2025. On a total rebuilt from the unit-level files,
for January 24 to October 25 of each year with 6,500 MW held back:

| | 2024 | 2025 | 2026 |
|---|---|---|---|
| Average demand | 53.7 GW | 57.1 GW | 60.7 GW |
| Battery power on line | 4.8 GW | 9.2 GW | 14.9 GW |
| Reserves in the 100 tightest hours that are not batteries | 4.0 GW | 3.6 GW | 3.7 GW |
| Room for flat load, reserves counted by power | 1.3 GW | 2.8 GW | 6.2 GW |

The rebuilt total runs about 1 GW below ERCOT's own basis. All of the 2026 increase is
battery power. State of charge, published since December 6, 2025, shows how far it goes. If
each battery's share of the reserve must last on top of what it is already delivering, the
room (now also counting off-line plant that could be started) is 8.8 GW by power, 4.7 GW for
half an hour, 1.2 GW for one hour and nothing for two. That is a stricter test than ERCOT
applies. Reserves able to last an hour fell below 6,500 MW in 46 hours on 24 days of 2026.
Counted by power they never did.

### What this suggests for Project 58482

- **Define the need by duration as well as megawatts.** The scarce thing on a 2026 evening is
  energy after about 9 pm, not power at 7 pm. Of the 100 most expensive hours of each January
  to October, 30 fell between 9 pm and 2 am in 2026, against 5 in 2024.
- **Do not rely on extreme weather alone as the trigger.** Those 46 hours were spread over
  24 days between January and October, not confined to one event.
- **Look at where the load is as well as when.** Data centers want 73 GW in the West zone.
  In the 100 tightest hours of each of the past two years, 138 of 204 priced sites there
  were dearer than the hub average both times, mostly around the Permian Basin. In real
  time the zone was more than $5/MWh dear in 45 of the past year's 100. A megawatt curtailed
  behind a full line helps more than one curtailed elsewhere. The rule should say whether
  location counts.
- **Price alone will not call on many of them.** Of the 56 data centers that gave ERCOT a
  voluntary curtailment price, the median was about $1,500/MWh. The hourly hub price peaked at
  $1,072 in the year to October 25, 2026.
- **Large loads fit this need.** A load that can stay off for four or five hours supplies what
  a two-hour battery cannot.

## Limits

Amounts are system-wide; local transmission is not modelled, and site prices show past
congestion, not room to connect. Each figure describes one past
year, not a forecast. For 2024 and 2025 the unit-level data gives battery power, not state of
charge. The 2026 energy figures leave actual battery behaviour unchanged; operators could have
held batteries back. Eleven years is a short weather record and 2024 and 2025 had mild
summers. Billing hours come from hourly data, not the rule's 30-minute intervals. The method
and code were reviewed independently five times; see REVIEW.md. This is analysis, not legal
advice.
