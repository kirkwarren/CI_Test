# Independent review

Before the results were written up, the code and method were handed to a separate reviewer
with instructions to find what was wrong rather than confirm it. The reviewer had the raw
ERCOT files, the code, and no access to the conclusions. This file records what came back
and what changed.

## What the reviewer confirmed

- **The headline arithmetic.** Working from the interval-level file with their own script
  and without importing the model, the reviewer got 8,489 MW for 2025 and 1,964 MW for 2019
  (0.5% curtailed energy, 3,000 MW floor on RTOLCAP + RTOFFCAP, hourly minimum). Both match.
- **The parsers.** Spot checks against the raw workbooks agreed exactly: the 2023 peak hour,
  fuel mix on a daylight-saving day, hour alignment between load and base points, and the
  dispatch rows around September 6, 2023 and February 15, 2021.
- **Field definitions**, from the Nodal Protocols §6.7.5 and identities in the data:
  RTOLCAP = RTOLHSL − RTBP − RTOLNSRS + RTCLRCAP + RTNCLRRRS; nuclear units, units in
  start-up, shut-down or test, and RUC/RMR units are excluded; RTOFFCAP is set to zero by
  rule when PRC is at or below the Level 1 emergency line.

## What the reviewer found wrong, and what was done

| Finding | Response |
|---|---|
| The 3,000 MW floor is applied to total reserves, but ERCOT's Watch and emergency thresholds are defined on PRC, a narrower quantity. At a total of 3,000 MW prices are already at the cap. An 8.5 GW load sized on that floor would have held 2025 reserves under 6,500 MW for 832 hours, against 1 in reality. | Accepted. The 6,500 MW floor is now the headline and the 3,000 MW figure is shown as an outer bound, with the 832-hour consequence stated next to it. |
| Reported reserves in 2025 are dominated by battery power, and the "idle batteries not counted" estimate was built on a proxy that understated the fleet by about half, so it was not a lower bound. | Accepted, and it led to the largest change. The proxy was dropped. ERCOT's unit-level 60-Day SCED Disclosure was downloaded for every day from January 24, 2024 to December 4, 2025 and used to split reserves into thermal plant, batteries and curtailed renewables, and into capacity promised to an ancillary service and capacity that is not. See `src/headroom/composition.py`. |
| The comparison row labelled as the published method used a per-year peak, which is not what was published. Pooled over 2016 – 2024 with seasonal thresholds, the method gives about 10 GW at 0.5% for ERCOT. | Accepted. `margin_pooled_peak` implements the pooled method (6.6 / 10.1 / 14.8 GW at 0.25 / 0.5 / 1%). The text now compares against that figure. |
| The "units on line that week stay on" measure reports about 21 GW of margin during the Uri load shed, because capability seen before the storm is assumed to persist. | Accepted. The measure is no longer reported as an estimate. The code keeps it with a warning, and it now uses the hourly minimum of the summed reserves. |
| One telemetry glitch survived the filter: 2016-07-07 11:42, PRC 811 MW with on-line capability reading 15 GW below its neighbours. It supplied 68 of 795 MWh of non-Uri emergency shortfall and all of the non-Uri shortfall below 2,000 MW. | Fixed. `clean_sced` now also rejects a snapshot whose on-line capability collapses. Non-Uri shortfall below 2,500 MW is 726 MWh, and none below 2,000 MW. |
| The battery simulation treated hours with no data as unlimited time to recharge, and counted them in the denominator. | Fixed in Python and JavaScript, with a test. |
| An event was split in two across the skipped spring-forward hour. | Fixed, with a test. |
| Reserves include about 2 GW of interruptible customer load. | Stated in the limits; shown as its own segment in the composition chart. |
| A single year on a growing system should never be presented as prospective. | Accepted. The text says each figure describes one past year and gives the 2026 changes that can be measured. |
| A half-percent energy budget hides how often the load is asked to move. | Accepted. Events and days are reported with the energy share (for 2025 at the 6,500 MW floor: 72 events on 71 days). |

## Left as is, and why

- **Repeated fall-back hour.** Three to five dispatch rows a year share a timestamp with the
  repeated hour and are dropped. They fall between 1 and 2 am in early November.
- **Interval versus hourly counting.** Curtailment is counted on the worst five-minute
  reading in each hour. Counting interval by interval raises the 2025 figure at the
  3,000 MW floor from 8.5 to 9.7 GW. The hourly minimum is kept as the conservative choice.
- **December 5 – 31, 2025.** Missing because ERCOT's reporting changed. Dropping the same
  days from earlier years moves the result by 5% or less, except in 2021.
- **Transmission.** Not modelled. Stated as the first limit.

## Not reviewed

The price parser was not checked against raw files, and the 2015 – 2016 fuel-mix layout was
not spot-checked. The unit-level analysis was added after the review and has not had a
second reader.
