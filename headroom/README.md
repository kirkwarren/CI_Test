# Headroom

How much new load can the Texas grid take if the load can step back when the grid is short?

This folder answers that from ERCOT's own public record: hourly demand, 15-minute
generation by fuel, real-time prices, the operating reserves ERCOT reported at every
five-minute dispatch run from January 2015 to December 4, 2025 (1.16 million readings),
and unit-by-unit dispatch for every day from January 24, 2024 to October 25, 2026,
including each battery's state of charge from December 2025.

Open `site/index.html` through a local web server to explore the results:

```
cd headroom/site && python3 -m http.server 8000     # then http://localhost:8000
```

## What it found

The test: add a flat load to every hour of a past year and curtail it whenever it would
have pushed reserves below a floor. The figures are the largest load that gives up no more
than 0.5% of its energy.

| How the room is counted | 2019 | 2023 | 2024 | 2025 (to Dec 4) |
|---|---|---|---|---|
| No reserve award: thermal plants already on line | n/a | n/a | 0.6 GW | 0.5 GW |
| No reserve award: plus thermal plants off but available | n/a | n/a | 2.1 GW | 2.3 GW |
| Reported reserves kept above 6,500 MW | 0 | 0 | 2.0 GW | 4.0 GW |
| No reserve award: plus spare battery power | n/a | n/a | 3.5 GW | 5.8 GW |
| Reported reserves run down to 3,000 MW (outer bound) | 2.0 GW | 4.8 GW | 6.9 GW | 8.5 GW |
| Published seasonal-peak method, 2016-2024 pooled | 10.1 GW | | | |

1. **A few gigawatts fit, not ten.** For 2025 the defensible range is about 2 to 6 GW, and
   only half a gigawatt of that needs no notice and no batteries. The seasonal-peak method
   of Norris et al. (*Rethinking Load Growth*, 2025), applied to ERCOT, gives 10.1 GW. That
   is more than measured reserves supported in any year, and most of it comes from pooling
   a growing system: on the same thresholds 2016 alone "has room" for 24 GW and 2024 for
   4.5 GW. The method also reports about 30 GW of room during the Winter Storm Uri load
   shed.
2. **More than half of the reserve, and all of the recent growth, is batteries.** In the
   100 tightest hours of 2025, thermal plants on line were producing 45.1 of the 46.6 GW
   they could. Batteries were 56% of what ERCOT reported as reserves and interruptible
   customers another 16%. Room on thermal plants was flat from 2024 to 2025 (0.6 and 0.5 GW
   on line; 2.1 and 2.3 GW if every available cold unit could be started in time). Room
   counting spare battery power went from 3.5 to 5.8 GW.
3. **The 3,000 MW figure is an outer bound.** An 8.5 GW load sized that way would have held
   2025 reserves under 6,500 MW for 832 hours, against 1 hour in reality.
4. **The tight hours moved from summer afternoons to evenings after sunset**, and since 2024
   most are in spring and autumn, when plants are out for maintenance. In 2019, 64 of the
   year's 100 tightest hours fell in the window that 4CP transmission charges reward loads
   for avoiding (June to September, 3 to 6 pm). In 2024 and 2025, none did. In 2025 the hour
   of monthly peak demand typically had about 21 GW in reserve.
5. **Curtailments are short, except in a winter storm.** Two to four hours is typical in
   every year but 2021, and a 4 GW load in 2025 would have been asked to move 72 times on
   71 days. About two hours of battery at the load covers that. From February 15 to 17, 2021
   reserves were below 6,500 MW for 67 of 72 hours.
6. **The emergency record is thin outside Uri.** PRC was below 2,500 MW (today's Level 1
   emergency line) for 5.8 hours in eleven years outside Uri, never by more than 450 MW,
   with a combined shortfall of about 730 MWh. The proposed Large Load Demand Management
   Service (PUC Project 58482) is budgeted for 10,800 MWh a year.

7. **In 2026 the added room is battery power, and it does not last.** ERCOT stopped
   publishing reserve figures in December 2025, so 2026 uses a total rebuilt from the
   unit-level files (about 1 GW below ERCOT's own basis). Over January 24 to October 25,
   with 6,500 MW held back, room counted by power went 1.3, 2.8, 6.2 GW in 2024, 2025,
   2026. Battery power on line went 4.8, 9.2, 14.9 GW; other reserves in the tight hours
   stayed near 4 GW. The 2026 files give each battery's state of charge. If a battery's
   share of the reserve must last, on top of what it is already delivering, the 2026 room
   (December 6 to October 25, counting off-line plant that could be started) is:

   | Batteries counted | Room |
   |---|---|
   | by power, as ERCOT does | 8.8 GW |
   | with half an hour of energy | 4.7 GW |
   | with one hour | 1.2 GW |
   | with two hours | 0 |

8. **The short hours are running later.** Of the 100 most expensive hours of each January to
   October, 87 fell between 1 and 6 pm in 2019 and 9 in 2026. Between 9 pm and 2 am it was
   0 in 2019, 5 in 2024, 22 in 2025 and 30 in 2026. Requiring an hour of battery energy
   moves the tightest reserve hours the same way.
9. **The transmission rule adopted December 17, 2026 does not reward flexibility when the
   grid is short.** Twelve monthly peaks of total demand replace four summer ones (PUC
   Project 58000). Applied to October 2025 to September 2026, the typical billing hour was
   the 399th tightest of its month, with 24 GW in reserve; the hour of peak demand net of
   wind and solar was typically the 5th. New large loads are billed on at least 85% of
   contracted demand for 15 years whether or not they curtail. Being off in the tightest
   0.5% of hours saved a load about $5 per kW in 2025 and $8 through October 25, 2026,
   against a transmission rate of $75.53 per kW-year.
10. **West Texas draws the most requests, and much of it runs dear when the grid is tight.**
    Data centers told ERCOT they want 73 GW in the West zone, of 177 GW in all. Using
    day-ahead prices at every generator and battery in the 100 tightest hours of each of two
    years (to October 25, 2026), 138 of 204 West sites were squeezed both times (priced more
    than $5/MWh above the hub average far more often than below), mostly around the Permian
    Basin. In the South 102 of 163 were relieved, along the coast, around Laredo and in the
    Rio Grande Valley, and 31 around San Antonio, the Hill Country and Del Rio were squeezed.
    In real time the West zone was that dear in 45 of the 100 hours, against 80 day-ahead.
    These are a few recurring bottlenecks: the sites amount to about 2 to 4 independent price
    patterns.
11. **Unused wind and solar is large but absent when it is needed.** 10.8 TWh was held back
    in the year to October 25, 2026, 1,236 MW on average and 77 MW in the 100 tightest hours.

`BRIEF.md` applies these findings to PUC Project 58482 and to what Project 58000 left open.
`REVIEW.md` records five independent reviews and what changed because of them.

## What it does not show

- **Whether a site can connect.** The amounts are system-wide. Site prices show which side
  of past congestion a place was on, not how much could be added there. They are prices at
  generators and batteries, which run lower than load prices behind an export limit, so
  "relieved" is overstated for a load. North and Houston results depend on the hours chosen.
- **The future.** Each figure describes one past year. 2026 is covered to October 25 and
  misses the end of the autumn maintenance season.
- **How long a reserve must last.** 6,500 MW was chosen for totals counted by power. Asking
  it to last an hour is a stricter test than ERCOT applies. The figures leave actual battery
  behaviour unchanged; operators who saw a shortage coming could have held some back.
- **Whether cold plants could start in time.** The thermal row that includes off-line
  units assumes perfect foresight; the on-line row assumes none. Outside the tight hours
  far more plant is available than either shows.
- **The cost of hourly bookkeeping.** An hour counts as its worst five-minute reading.
  Counting every reading separately gives 5.3 GW instead of 4.0 at the 6,500 MW floor in
  2025. The unit-level rows sample one run per 15 minutes, which flatters them by 6 to 10%,
  and for 2024 they start on January 24, after that month's winter storm.
- **Weather outside the sample.** Eleven years, with mild summers in 2024 and 2025. More
  than half of the gain in reserves at high-demand hours between 2023 and 2025 came from
  lower net demand.

This is an analysis of the historical record. It is not a reliability study or an
interconnection study.

## How it works

A *margin* is the extra demand the system could have served in an hour. A flat load of size
L curtails `min(L, max(0, L - margin))` in each hour. Its curtailment rate is curtailed
energy over `L x hours`. Headroom at a given rate is the largest L that stays within it.

| Margin | Definition | Years |
|---|---|---|
| `reserve` | RTOLCAP + RTOFFCAP (lowest five-minute reading in the hour) minus a floor | 2015-2025 |
| `spare_online` | per-unit `HSL - base point - ancillary-service award`, summed over thermal plant on line, plus curtailed wind and solar | 2024-2025 |
| `spare_thermal` | the same plus thermal plant that is off but available | 2024-2025 |
| `spare_all` | the same plus batteries | 2024-2025 |
| `peak_pooled` | highest summer / winter hourly demand of 2016-2024 minus demand | 2015-2025 |
| rebuilt total | unit-file generation headroom + off-line plant with a reserve award + interruptible load, minus a floor; see `analysis.quarter_hours` | 2024-2026 |
| energy-backed | the same, with each battery counted only for `min(HSL, stored energy / hours) - output`; see `batteries.py` | Dec 2025-Oct 2026 |

## Reproduce

```
pip install -r requirements.txt
python -m pytest                              # 51 tests, including Python/JavaScript parity
PYTHONPATH=src python -m headroom.fetch       # ~410 MB of ERCOT files into data/raw/
PYTHONPATH=src python -m headroom.ingest      # -> data/processed/*.parquet  (about 5 minutes)
PYTHONPATH=src python -m headroom.composition # unit-level disclosure, ~25 GB streamed, 1-2 hours
PYTHONPATH=src python -m headroom.batteries   # per-battery energy, from the cache composition builds
PYTHONPATH=src python -m headroom.analysis    # -> results/*.json and site/*.json
PYTHONPATH=src python -m headroom.sites_reference  # plant -> county and zone, data/reference/
PYTHONPATH=src python -m headroom.sites_fetch      # node prices and unit output, ~25 GB streamed, ~20 minutes
PYTHONPATH=src python -m headroom.sites            # -> results/sites.json and site/sites.json
```

`hourly.parquet`, `prices.parquet`, `composition.parquet` and `battery_backed.parquet` are
committed. The analysis step also reads
the interval-level file (`sced.parquet`, 46 MB, rebuilt by `ingest`).

| File | What it holds |
|---|---|
| `src/headroom/fetch.py` | Downloader for the ERCOT source files |
| `src/headroom/ingest.py` | Parsers for each file layout ERCOT has used; glitch filter; hourly join |
| `src/headroom/composition.py` | Reduces each day's unit-level disclosure to headroom by resource class; keeps per-battery records |
| `src/headroom/batteries.py` | How much battery reserve has energy behind it, battery by battery |
| `src/headroom/model.py` | Margins, curtailment, headroom, events, battery simulation |
| `src/headroom/analysis.py` | Every system-wide number in the report, written to JSON |
| `src/headroom/sites_fetch.py`, `sites_reference.py`, `sites.py` | Site prices, unused wind and solar, and plant locations, by site and county |
| `src/headroom/county_shapes.py` | County outlines for the map, from the `us-atlas` npm package |
| `site/` | The explorer page and a JavaScript port of the model |
| `tests/` | Unit tests for the model and parsers, and a parity test between Python and JavaScript |

## Data notes

- Time is Central Prevailing Time, hour beginning. The repeated autumn hour is averaged.
- ERCOT's reserve fields exclude nuclear units, units starting up, shutting down or under
  test, and RUC/RMR units. RTOLCAP includes about 2 GW of interruptible load.
- ERCOT's Watch and emergency thresholds are defined on PRC, a narrower quantity than the
  total used for the `reserve` margin. That is why two floors are shown and why the
  unit-level measures, which need no floor, are the preferred reading for 2024-2025.
- Telemetry glitches (a reserve value or on-line capability that collapses for one
  dispatch run and snaps back, or reads zero or hugely negative) are blanked by `clean_sced`.
- The unit-level disclosure has one dispatch run per 15 minutes. Units count as on line in
  the statuses listed in `composition.ONLINE`. The unit sum runs a median 1.0 GW below
  RTOLHSL over the period (0.4 GW in the tightest runs); the components sum to within 3%
  of the reported reserve total in the tight hours. A reviewer matched the reducer to the
  raw files exactly on two days.
- Validation against known events: the 2023 hourly peak is 85,464 MW (ERCOT's record was
  85,508 MW); the 2026 peak is 91,134 MW on July 22, matching ERCOT's figure; the days with
  PRC below 2,500 MW include the Level 1 emergencies of August 13 and 15, 2019, Winter
  Storm Uri, and the Level 2 emergency of September 6, 2023.
- The published method's ERCOT figure is our replication. Testimony by its lead author to
  the U.S. House (March 5, 2025) gives the same 10 GW at 0.5%. The paper's own table could
  not be reached from the build environment.
- The hours used for 12CP come from hourly data; the rule uses 30-minute intervals. The four
  2025 peak days match the official ones in PUC Docket 59080. A reviewer's check on
  half-hour data gave a median rank of 413 instead of 399 for 2025-26.
