# ROTOGUARD — Kuwait petrochemical plant operator

## Client archetype
Kuwait petrochemical plant operator (sector archetype only; no real company named).
Primary industry: Observability / Security (locked list position 46).
Fused industries: Hardware / IoT / VLSI / Chip Design, Manufacturing.
- Hardware / IoT / VLSI / Chip Design: sensor hardware and edge devices feed the condition score.
- Manufacturing: the petrochemical plant is a manufacturing site.
Country: Kuwait. Currency: KWD.

## Problem
Rotating equipment (pumps, compressors, turbines) fails without warning. Sensor streams exist but no single triage number per asset per cycle. A fault becomes an outage before anyone acts.

## Data
NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena and Goebel 2008. Used as a proxy for rotating equipment sensor deviation. Committed slice: `data/cmapss_slice.csv`, 30 rows (full set 20,631 cycles; see MANIFEST.md and fetch_data.py). All numbers come from the committed slice.

## Architecture
- `rotoguard.py`: trains a reference median/MAD per sensor from the committed slice; predicts a 0-10 condition score, band (HEALTHY/WATCH/CRITICAL), action, and top deviation sensors.
- `demo.py`: trains on the slice, ranks a fleet snapshot, writes `results.json`.
- Append-only JSON decision store for audit (phase 2).
- CPU only, no GPU, no network at run time.

## Rollout
- Phase 0 (week 0): scoping with maintenance director; agree 8 input fields, 2 thresholds, evidence needed. Go/no-go: signed field map.
- Phase 1 (weeks 1-2): shadow mode; planner keeps spreadsheet process, also calls CLI; log disagreements. Go/no-go: disagreement rate under 20%.
- Phase 2 (weeks 3-4): live advisory; score and reasons on the outage request form; override requires written reason. Go/no-go: 80% of requests carry a score.
- Phase 3 (weeks 5-6): integration; outage form calls service on submit; decision writes back to planning sheet. Go/no-go: zero data leaving the operator network.
- Phase 4 (weeks 7-8): handover; train two planners and one IT contact; review ROI formula with client figures. Go/no-go: team uses service for all new requests.

## Rollback plan
Revert to previous deployed version (rotoguard.rollback()); new version retained for review. On model unavailability, fall back to WATCH band and defer-and-log (rotoguard.fallback()).

## Owner per step
- Scoping and field map: forward deploy manager.
- Shadow run and disagreement log: maintenance planner.
- Live advisory: maintenance director.
- Integration: IT contact.
- Handover and training: forward deploy manager.

## Success metric
Share of degrading assets flagged at WATCH or above before unplanned downtime. Target 80%.

## Governance and safety
Must never do: claim a remaining-useful-life number; present the simulation-based score as a real failure forecast; send data off the operator network; auto-shut down equipment.
Human approves: every CRITICAL band action; every override; every threshold change.
Logged: every prediction with timestamp, asset, cycle, score, band, action, top sensors, override reason.

## Expansion and revenue (months 1-3)
- Month 1: single plant, KWD 2,800 setup + KWD 560/month per equipment family. Unlock metric: 80% of requests carry a score.
- Month 2: second plant in same group, KWD 1,800 setup. Unlock metric: disagreement rate under 10% for 4 weeks.
- Month 3: predictive maintenance calendar integration, KWD 900/month. Unlock metric: maintenance director signs expansion letter.

## Creative asset
See `creative_asset.md` (120+ words).

## Thinking skills
See `SKILLS.md`.
