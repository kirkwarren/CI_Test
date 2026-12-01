# Headroom

How much new load can the Texas grid take if the load can step back when the grid is short?

This folder answers that from ERCOT's own public record: hourly demand, 15-minute
generation by fuel, real-time prices, and the operating reserves ERCOT reported at every
five-minute dispatch run from January 2015 to December 4, 2025 (1.27 million intervals).

Open `site/index.html` through a local web server to explore the results:

```
cd headroom/site && python3 -m http.server 8000     # then http://localhost:8000
```

## What it found

All figures use reserves as ERCOT measured them (on-line reserve capacity plus off-line
capacity that can start in 30 minutes, lowest reading in each hour) and a 3,000 MW floor,
which is close to the level at which ERCOT issues a Watch.

| | 2019 | 2023 | 2024 | 2025 (to Dec 4) |
|---|---|---|---|---|
| Largest flat load that curtails 0.5% of its energy | 2.0 GW | 4.8 GW | 6.9 GW | 8.5 GW |
| Same, not counting idle batteries | 2.0 GW | 3.6 GW | 5.3 GW | 5.3 GW |
| Same, with a 6,500 MW floor | 0 | 0 | 2.0 GW | 4.0 GW |
| Same, by the peak-load method used in most published estimates | 5.4 GW | 3.1 GW | 4.9 GW | 3.6 GW |
| Median / longest curtailment event at that size | 3 h / 6 h | 2.5 h / 10 h | 2 h / 7 h | 2 h / 5 h |
| On-site battery that covers all of it | 4.8 h | 5.1 h | 3.3 h | 1.6 h |
| Share of the year's 100 tightest hours inside the 4CP window (Jun-Sep, 3-6 pm) | 64% | 27% | 0% | 0% |

1. **Room for flexible load roughly quadrupled between 2019 and 2025**, and the range of
   honest answers for 2025 is about 4 to 8.5 GW depending on how much reserve must stay
   untouched and whether idle battery power counts.
2. **The peak-load method misses this entirely.** It compares demand with the year's peak
   and never looks at reserves, so it cannot see solar, storage or outages.
3. **Curtailments are short.** Two to four hours is typical in every year but 2021. A few
   hours of battery at the load covers them. Winter Storm Uri (February 2021) is the
   exception: reserves stayed below the floor for most of three days.
4. **The tight hours moved from summer afternoons to evenings after sunset**, and since 2024
   most are in spring and autumn. The 4CP transmission charge still rewards switching off
   on summer afternoons, when in 2025 the grid typically had about 20 GW in reserve.
5. **The emergency record is thin outside Uri.** PRC was below 2,500 MW (today's Level 1
   emergency line) for 5.8 hours in eleven years outside Uri, with a combined shortfall of
   about 800 MWh. The proposed Large Load Demand Management Service (PUC Project 58482) is
   budgeted for 10,800 MWh a year.

## What it does not show

- **Location.** This is a system-wide count. Local transmission decides whether a given
  site can connect.
- **How long batteries last.** Reserve figures include battery power that may have little
  energy behind it. The two battery rows above bracket the truth.
- **How generators would respond** to load they know is coming. A sensitivity that lets
  anything on line that week stay on line raises 2025 from 8.5 to 9.8 GW, but that
  assumption breaks when plants fail together.
- **Weather outside the sample.** Eleven years, with mild summers in 2024 and 2025.
- **2026.** ERCOT's December 2025 market redesign stopped publishing these reserve fields.
  Through October 2026 demand net of wind and solar peaked about 5 GW higher than in 2025,
  so part of the 2025 headroom has been used.

This is an analysis of the historical record. It is not a reliability study or an
interconnection study.

## How it works

A *margin* is the extra demand the system could have served in an hour before reserves
reached a floor. A flat load of size L curtails `min(L, max(0, L - margin))` in each hour.
Its curtailment rate is curtailed energy over `L x hours`. Headroom at a given rate is the
largest L that stays within it.

Four ways of measuring margin are implemented in `src/headroom/model.py`:

| Name | Margin | Reading |
|---|---|---|
| `asop` | reserves as measured, minus the floor | No generator behaves differently because the load exists |
| `blind` | same, minus an estimate of idle battery power | Idle batteries are assumed empty |
| `week` | rolling 7-day maximum of (net load + on-line reserves), minus net load and floor | Anything on line that week could have stayed on |
| `peak` | year's peak demand minus demand | The method of Norris et al., *Rethinking Load Growth* (2025), applied per year |

## Reproduce

```
pip install -r requirements.txt
python -m pytest                      # 27 tests, including Python/JavaScript parity
PYTHONPATH=src python -m headroom.fetch      # ~410 MB of ERCOT files into data/raw/
PYTHONPATH=src python -m headroom.ingest     # -> data/processed/*.parquet  (about 5 minutes)
PYTHONPATH=src python -m headroom.analysis   # -> results/*.json and site/*.json
```

`data/processed/hourly.parquet` and `prices.parquet` are committed, so the analysis step
runs without downloading anything except for the emergency-record table, which needs the
interval-level file (`sced.parquet`, 46 MB, rebuilt by `ingest`).

| File | What it holds |
|---|---|
| `src/headroom/fetch.py` | Downloader for the ERCOT source files |
| `src/headroom/ingest.py` | Parsers for each file layout ERCOT has used; glitch filter; hourly join |
| `src/headroom/model.py` | Margins, curtailment, headroom, events, battery simulation |
| `src/headroom/analysis.py` | Every number in the report, written to JSON |
| `site/` | The explorer page and a JavaScript port of the model |
| `tests/` | Unit tests for the model and parsers, and a parity test between Python and JavaScript |

## Data notes

- Time is Central Prevailing Time, hour beginning. The repeated autumn hour is averaged.
- ERCOT's reserve fields exclude nuclear units from on-line capacity and base points; the
  identity `RTOLCAP = RTOLHSL - RTBP + RTCLRCAP + RTNCLRRRS` typically holds to within 200 MW.
- A handful of telemetry glitches (a reserve value that collapses for one dispatch run and
  snaps back, or reads zero or hugely negative) are blanked by `clean_sced`.
- "Other" in the fuel-mix files is almost entirely battery discharge from 2021 on and is
  used as the storage series.
- Validation against known events: the 2023 hourly peak is 85,464 MW (ERCOT's record was
  85,508 MW); the 2026 peak is 91,134 MW on July 22, matching ERCOT's figure; the days with
  PRC below 2,500 MW include the Level 1 emergencies of August 13 and 15, 2019, Winter
  Storm Uri, and the Level 2 emergency of September 6, 2023.
