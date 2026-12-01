# Headroom

How much new load can the Texas grid take if the load can step back when the grid is short?

This folder answers that from ERCOT's own public record: hourly demand, 15-minute
generation by fuel, real-time prices, the operating reserves ERCOT reported at every
five-minute dispatch run from January 2015 to December 4, 2025 (1.16 million readings),
and unit-by-unit dispatch for every day from January 24, 2024 to December 4, 2025.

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
| Unpromised capacity on thermal plants only | n/a | n/a | 2.1 GW | 2.3 GW |
| Reported reserves kept above 6,500 MW | 0 | 0 | 2.0 GW | 4.0 GW |
| Unpromised capacity, spare battery power included | n/a | n/a | 3.5 GW | 5.8 GW |
| Reported reserves run down to 3,000 MW (outer bound) | 2.0 GW | 4.8 GW | 6.9 GW | 8.5 GW |
| Published seasonal-peak method, 2016-2024 pooled | 10.1 GW | | | |

1. **A few gigawatts fit, not ten.** For 2025 the defensible range is about 2 to 6 GW. The
   seasonal-peak method of Norris et al. (*Rethinking Load Growth*, 2025), applied to ERCOT,
   gives 10.1 GW. That is more than measured reserves supported in any year, and most of
   it comes from pooling a growing system: on the same thresholds 2016 alone "has room"
   for 24 GW and 2024 for 4.5 GW. The method also reports about 30 GW of room during the
   Winter Storm Uri load shed.
2. **The room is made of batteries.** In the 100 tightest hours of 2025, thermal plants on
   line had 1.3 GW of headroom, with 11 GW of thermal capacity on outage. Three quarters of
   what ERCOT reported as reserves was battery power or interruptible customers. Thermal
   plants alone supported 2.1 GW of new load in 2024 and 2.3 GW in 2025; counting spare
   battery power, 3.5 and 5.8 GW.
3. **The 3,000 MW figure is an outer bound.** An 8.5 GW load sized that way would have held
   2025 reserves under 6,500 MW for 832 hours, against 1 hour in reality.
4. **The tight hours moved from summer afternoons to evenings after sunset**, and since 2024
   most are in spring and autumn, when plants are out for maintenance. In 2019, 64 of the
   year's 100 tightest hours fell in the window that 4CP transmission charges reward loads
   for avoiding (June to September, 3 to 6 pm). In 2024 and 2025, none did. In 2025 the hour
   of monthly peak demand typically had about 20 GW in reserve.
5. **Curtailments are short, except in a winter storm.** Two to four hours is typical in
   every year but 2021, and a 4 GW load in 2025 would have been asked to move 72 times on
   71 days. About two hours of battery at the load covers that. In February 2021 reserves
   stayed below the floor for most of three days.
6. **The emergency record is thin outside Uri.** PRC was below 2,500 MW (today's Level 1
   emergency line) for 5.8 hours in eleven years outside Uri, never by more than 450 MW,
   with a combined shortfall of about 730 MWh. The proposed Large Load Demand Management
   Service (PUC Project 58482) is budgeted for 10,800 MWh a year.

`BRIEF.md` puts findings 4 to 6 in the form of comments on the two open PUC rulemakings.
`REVIEW.md` records an independent review of the method and what changed because of it.

## What it does not show

- **Location.** This is a system-wide count. Local transmission decides whether a given
  site can connect.
- **The future.** Each figure describes one past year. ERCOT's December 2025 market
  redesign stopped publishing these reserve fields, so 2026 is not included. Through
  October 2026 demand net of wind and solar peaked about 5 GW higher than in 2025 and
  battery output about 5 GW higher; part of the 2025 room has been used.
- **How full the batteries were.** The disclosure gives power, not state of charge. The
  "thermal only" and "batteries included" rows bracket the answer; a sustained evening
  event sits nearer the lower one.
- **How generators would respond** to load they know is coming. Outside the tight hours
  more plant would be committed than the record shows. In the tight hours the unit data
  shows almost none was left.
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
| `spare_thermal` | per-unit `HSL - base point - ancillary-service obligation`, summed over thermal plant on line or off but available, plus curtailed wind and solar | 2024-2025 |
| `spare_all` | the same plus batteries | 2024-2025 |
| `peak_pooled` | highest summer / winter hourly demand of 2016-2024 minus demand | 2015-2025 |

## Reproduce

```
pip install -r requirements.txt
python -m pytest                              # 33 tests, including Python/JavaScript parity
PYTHONPATH=src python -m headroom.fetch       # ~410 MB of ERCOT files into data/raw/
PYTHONPATH=src python -m headroom.ingest      # -> data/processed/*.parquet  (about 5 minutes)
PYTHONPATH=src python -m headroom.composition # unit-level disclosure, ~7 GB streamed, ~45 minutes
PYTHONPATH=src python -m headroom.analysis    # -> results/*.json and site/*.json
```

`hourly.parquet`, `prices.parquet` and `composition.parquet` are committed, so the analysis
step runs without downloading anything except for the emergency-record table, which needs
the interval-level file (`sced.parquet`, 46 MB, rebuilt by `ingest`).

| File | What it holds |
|---|---|
| `src/headroom/fetch.py` | Downloader for the ERCOT source files |
| `src/headroom/ingest.py` | Parsers for each file layout ERCOT has used; glitch filter; hourly join |
| `src/headroom/composition.py` | Reduces each day's unit-level disclosure to headroom by resource class |
| `src/headroom/model.py` | Margins, curtailment, headroom, events, battery simulation |
| `src/headroom/analysis.py` | Every number in the report, written to JSON |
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
  the statuses listed in `composition.ONLINE`, which reproduces RTOLHSL to within about
  0.5 GW; the components sum to within 3% of the reported reserve total in the tight hours.
- Validation against known events: the 2023 hourly peak is 85,464 MW (ERCOT's record was
  85,508 MW); the 2026 peak is 91,134 MW on July 22, matching ERCOT's figure; the days with
  PRC below 2,500 MW include the Level 1 emergencies of August 13 and 15, 2019, Winter
  Storm Uri, and the Level 2 emergency of September 6, 2023.
- The published method's ERCOT figure is our replication. The paper could not be reached
  from the build environment to confirm its own table.
