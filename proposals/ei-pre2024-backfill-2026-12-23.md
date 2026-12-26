# Ei pre-2024 national outage backfill (Tabell 2, 2010-2023) — 2026-12-23

Project: ei-pre2024-backfill (menu-a, parked-item consumption from ci-core-aggregate-sources).

## What landed
56 rows appended to data/aggregates.jsonl (2351 -> 2407), table `elgasmarknad-2024-tab2`,
4 variable codes x 14 years (2010-2023):
- ei/t2-saifi-aviserade / ei/t2-saifi-oaviserade (avbrott/kund/år)
- ei/t2-saidi-aviserade / ei/t2-saidi-oaviserade (minuter/kund/år)

Source: "Sveriges el- och naturgasmarknad 2024" (Ei), Tabell 2 "Elavbrott i lokalnäten
på grund av fel i eget lokalnät, genomsnittliga värden per kund". PDF primary-extracted
(stdlib pdf2txt, squash-parse), URL https://ei.se/download/18.3f4d315019a0f5489b07296/.
Cross-check: 2022/2023 rows match the independently search-indexed rendering of the
same table (0.26/0.80/19/65 and 0.34/0.77/24/48). Build rc0; aggregate-summary shows
ei span 2010..2025.

## Findings
1. PLANNED-interruption frequency is on a steady climb: SAIFI aviserade 0.14 (2010) ->
   0.34 (2023), +143% over 14 years, monotone-ish rise since 2018 (0.13 -> 0.34 in 5y).
   Consistent with the same report's narrative: rising share of planned works (jordkabel
   substitution, reinforcement) — the grid is being rebuilt, and rebuilding shows up as
   planned outages, not faults.
2. UNPLANNED frequency improved: SAIFI oaviserade 1.03 (2010) -> 0.77 (2023), -25%,
   with the steepest drop 2015-2017 (0.96 -> 0.82).
3. UNPLANNED duration is storm-dominated and volatile: SAIDI oaviserade ranges 52 min
   (2017) to 174 min (2011); 2023 = 48 min is the series low. Single-year comparisons
   of SAIDI oav are near-meaningless without storm-year context — the 14-year series
   is what makes the 2023 low interpretable.
4. Divergence: planned up, unplanned down => the two risk modes (cf ci-dual-listed
   memo's frequency/duration separation) also separate on the TIME axis nationally.

## Scope caveat (recorded per row in notes)
Tabell 2 scope = "fel i eget lokalnät" (own-local-network faults), which is NOT the
same basis as the annual leveranssäkerhet report headlines: 2023 headline SAIDI ~62.77 /
SAIFI 1.01 (Ei R2024:13) vs tab2 components 24 (planned) + 48 (unplanned) / 0.34 + 0.77.
Do not mix tab2 rows with ei/saifi-local* headline rows in one chart without the caveat.

## Definition of done
Backfill rows live + validated by build + scope caveat documented + mirrored. MET this tick.

## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: swedish-ci-coverage-2026-12-19.md, nordic-ci-comparison-2026-12-21.md. pre-2024 national-outage backfill (Tabell 2, 2010-2023) extends the Swedish coverage baseline documented in swedish-ci-coverage and feeds the nordic comparison.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)
