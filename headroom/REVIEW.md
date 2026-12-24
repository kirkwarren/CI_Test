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

## Second review: the unit-level analysis and the prose

The unit-level work was added in response to the first review, so a second reviewer was
given that code, the raw archives, and all three documents to fact-check.

Confirmed: the reducer matches the raw disclosure exactly at seven dispatch runs on two
days, for every class and field; all 681 days are present with 96 runs each; no thermal
capacity is double counted or materially mis-bucketed; the composition figures and the
unit-level headroom figures reproduce with the reviewer's own code; every table cell in
README.md and BRIEF.md, the emergency figures, the 4CP figures and the published-method
figures check against the data.

| Finding | Response |
|---|---|
| The "thermal only" figure (2.1 and 2.3 GW) is mostly plant that was off, counted as if it could always be started in time. On plant already on line the figure is about 0.5 GW. The text also said both that 3 GW was available and that none was left to commit. | Accepted. A third unit-level measure, on-line thermal only, is reported beside the other two, and the text says what separates them. The contradiction is removed. |
| "Almost all of it rests on batteries" overstates. Batteries were 56% of reported reserves in the tight hours, 73% with interruptible customers, and thermal plant supplies 40% of the largest unit-level figure. | Accepted. The claim is now that more than half of the reserve and all of the growth from 2024 to 2025 is batteries. The headline share uses the reported total as its denominator. |
| The interval-counting caveat ("a tenth to a quarter") is wrong at the 6,500 MW floor, where it is a third to a half. | Fixed. The analysis now computes it and the text quotes the result (5.3 against 4.0 GW for 2025). |
| The unit sum was said to reproduce on-line capability to within 0.5 GW; over the whole period the median gap is 1.0 GW. | Corrected in the README and the code comment. |
| The unit-level 2024 figures start on January 24 and miss that month's winter storm, so "did not grow" compares unequal samples. Four runs an hour instead of twelve flatters the unit-level figures by 6 to 10%. | Stated in the table caption and the limits. |
| Smaller wording errors: "half a percent of the time" (it is energy), "45 of 47 GW" (rounding), a caption claiming the unit-level rows bracket the 6,500 MW floor (false for 2024), 2026 battery growth quoted against the wrong base, "most of three days" for Uri (true at 6,500 MW, not at 3,000). | Each corrected, with the Uri hours now computed (67 and 36 of 72). |
| "Promised" headroom understates obligations, because a unit whose award has been deployed shows none. | Stated in the chart caption. |

Biases in the unit-level thermal figures that remain, by direction. Overstating: cold units
counted with perfect foresight; 15-minute sampling; telemetered limits that ignore ramp
rate and deliverability. Understating: emergency-rated hydro, units in start-up and units
committed for reliability are excluded; DC ties and behind-the-fence surplus are not in the
file; planned outages could be rescheduled around a load known in advance.

## Third review: the 2026 extension

Confirmed: the reducer for the 2026 file layout matches the raw files exactly at five
dispatch runs, all 36 fields; state of charge is in MWh, always within its limits, and
changes in line with battery output; unit statuses are bucketed consistently with the
earlier layout; thermal and battery conventions do not step at the December 2025 change;
every figure in the 2026 section reproduced with the reviewer's own code.

| Finding | Response |
|---|---|
| The rebuilt 2026 total was biased low by about 1 GW: the status that marked off-line reserves (OFFNS) disappears at the change and those units report as plain OFF with awards, which the first version dropped. Most of the apparent fall in non-battery reserves (4.4 to 3.5 GW) was that artefact. | Accepted. The off-line part is now taken from awards in all three years and the load part from one definition. On that basis non-battery reserves in the tight hours are flat from 2025 to 2026 (3.8 GW). The section title and text were rewritten. |
| The energy-limited battery model let the load spend energy the fleet went on to use: the debt exceeded what was stored in 33 hours. | Fixed. The draw is now limited by the lowest stored energy over the next 24 hours, with two tests, one of which replays the debt against stored energy hour by hour. |
| The quoted range for the energy-limited figure left out the assumptions that matter: whether cold plant counts, and whether batteries or plant hold the reserve. | Accepted. The text now gives the result under both ways of holding the reserve, with and without cold plant, and with one and two hours of energy required. |
| "Within 0.3 GW of the published figures" was generous once sampling is equalised. | The claim is dropped. The caption states that the rebuilt total runs about 1 GW below ERCOT's own basis and gives both. |
| Stale text: a limit said state of charge could not be seen; the README said 2026 was not included; state of charge starts December 6, 2025, not January 2026. | Corrected. |
| The 2026 bar in the composition chart used a different basis from the 2026 table. | The bar was removed; the table carries 2026. |
| Pooling the fleet as one battery is generous: on the evening of July 22, two thirds of remaining battery headroom sat on units with under fifteen minutes of energy. | Stated in the limits. Not fixed; it would need per-unit energy in the reducer. |

The revised 2026 figures (the consistent rebuilt total and the two reserve-holding cases)
were computed after this review and have not been checked by a second reader.

## Fourth review: battery by battery, and the adopted transmission rule

The third review's open item, the single-battery simplification, was removed: `batteries.py`
now counts each battery separately. The figures the third review left unchecked are superseded
by it. A new reviewer recomputed everything below without importing the code.

Confirmed exactly: the 12CP ranks and reserves; the clock hours of the most expensive prices;
the 2024-2026 table; hour alignment of prices, load and unit files; no missing or duplicated
battery records. The late-night tight hours are not an artefact of batteries sitting empty
with nothing to do: those hours were at the 84th percentile of net demand.

| Finding | Response |
|---|---|
| A battery's stored energy was counted twice. The first version credited reserve energy without setting aside what the unit needed to keep up its present output. In the 100 tightest hours the claimed two-hour reserve would have needed 28 GWh when 18 GWh was stored. | Fixed, with two new tests. Room at one hour fell from 3.2 to 1.2 GW, at half an hour from 5.5 to 4.7, at two hours from 0.6 to nothing. The corrected code matches the reviewer's independent figures. |
| Prices were offered as evidence for the energy count. Hours only the power count picks were about as expensive ($108 against $123). | Accepted. The text says the late hours were genuinely tight and that prices do not settle which count is better. |
| The value of flexibility compared 2025 and 2026 on different reserve totals. | Fixed. Both use the rebuilt total; 2025 went from $6.90 to $5.20 per kW. |
| The zone price pattern holds in many expensive hours, not only the tightest. | Stated on the page. |
| The hour skipped in March was read as zero battery energy. | Fixed. No effect on results. |
| A 6,500 MW floor set for power-counted totals is a stricter test when applied to energy. | Stated wherever the figures appear. |

Known and left as is: batteries that are charging could stop, which would add a little (the
reviewer puts one-hour room at 1.6 GW instead of 1.2). At the 3,000 MW floor the battery
figures reuse some energy and are not quoted.

A correction to an earlier statement: the mismatch between total and net demand peaks was
raised in these dockets before this work, by ERCOT's market monitor (August 2026) and others.
What is added here is the measurement.

## Fifth review: site by site

A new reviewer recomputed the site-level figures with separate code. Confirmed: the counts by
zone, the hub average, 10.83 TWh of curtailed wind and solar, unused capacity by zone, the
figures quoted from ERCOT's December 10 report, and plant locations (one error, below).

| Finding | Response |
|---|---|
| The title said the biggest requests are "where the grid is hardest to reach". Over all hours West sites are not dear, in real time the North's mean premium was higher, and only about half of West counties lean dear. | Accepted. Title and text now say much of the West runs dear when the grid is tight, name the areas, and show real-time counts. |
| "A site's position tends to last" is false for relieved West sites: 2 of 40 stayed relieved, against 102 of 102 in the South. | Corrected, with the split shown. |
| Sites are not independent. They amount to 2 to 4 price patterns. | Computed and stated. |
| Prices at generators run below load prices behind an export limit, so "relieved" is overstated for a load. | Stated. |
| Horse Hollow's private line was mapped to Taylor County but is priced in Kendall County. | Fixed. |
| The survey quotes were selective: 1.8-hour batteries compared with a 4.3-hour need, no mention of diesel, no sample size for the $1,500 price. | Rewritten with the 23 GW, the 56 respondents, the diesel and the basis of the comparison. |
| Little curtailment in the tight hours is partly by construction; in the 100 highest-demand hours it is 857 MW. | Both are shown. |
| "Unused power plants" hid that about 40% had been sold as reserve. | Relabelled, with the share stated. |
| North and Houston leans change with the choice of hours; West and South do not, across nine alternatives. | Stated. |

The rewritten text and the reserve share for batteries have not been checked by a second reader.

## Not reviewed

The price parser was not checked against raw files, and the 2015 – 2016 fuel-mix layout was
not spot-checked. Claims taken from outside this dataset were not verified here: the size
of ERCOT's large-load queue, the terms of the proposed rules, the load shed during Winter
Storm Uri, and the published paper's own ERCOT table (its lead author's House testimony
gives the same 10 GW). The definitions and Commission
responses quoted from the adopted transmission rule were read in the order itself.
