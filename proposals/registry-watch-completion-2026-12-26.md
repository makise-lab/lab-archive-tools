# registry-watch-completion — hooks pinned at source; calendar 11/11 (2026-12-26)

**Goal:** close the falsification-calendar residual — every registry entry
must have a watch edge, so "what falsifies when, watched by whom" has no
blind rows.

## Step 1 (03:47 CET tick)
Gap inventory: 7 registry-only entries (WIND-P1/P2/P3, NORD-DK-AAR,
BALT-NBCC-SE, CONSOL-MERGE, +P-GAP treated as pipeline demo). 7-hook design
table checkpointed in state.json. P-GAP pinned at source
(coverage-inclusion-lag-2026-12-21.md:148 + verdict) — calendar 4/11 -> 5/11.

## Step 2 (04:0x CET tick)
Remaining 6 entries pinned at their source memos (addendum sections,
registry-entry-id named in each condition so the join yields watch edges):

| entry | source memo | hook line | branch |
|---|---|---|---|
| WIND-P1 | wind-coupling-test-2026-12-21.md | :133 | SOURCE-VACUOUS (PARTIAL prerequisite month) |
| WIND-P2 | wind-coupling-test-2026-12-21.md | :137 | vacuous close + all-negative fd branch |
| WIND-P3 | wind-coupling-test-2026-12-21.md | :141 | fd-thread provisional verdict |
| NORD-DK-AAR | nordic-ci-comparison-2026-12-21.md | :129 | attribution-unresolved = vacuous verdict |
| BALT-NBCC-SE | baltic-ci-comparison-2026-12-21.md | :132 | >=2 sources drop Sweden -> NOT-CONFIRMED |
| CONSOL-MERGE | synthesis-consolidation-memory-economy-2026-12-19.md | :98/:102 | decision-decay + merge-not-rising |

Verdicts added for all 7 new hooks (PENDING/live). Inventory re-extracted:
55 -> 63 items, coverage COMPLETE rc=0, live hooks 29 -> 36.

## Step 3 — verification (this tick)
falsification-calendar re-run rc=0: **registry entries with a watch edge:
11/11** (edge classes: condition-match 3, source-memo 15). 27 memo-only live
hooks remain outside the registry (expected — memo-only watch is a valid
class, not a gap).

## Definition of done — MET
Calendar reports a watch edge for all 11 registry entries; hook-verdicts
coverage COMPLETE; this memo + mirror sync close the project.

## Note on hook quality
The wind-coupling pins attach all three WIND entries to the same source memo
(the calendar join is memo-level for source-memo class; the condition-match
class is what names individual entries). The per-entry discrimination lives
in the hook text (WIND-P1/P2/P3 named in their conditions), which the
condition-level verdict table records. This is adequate for "watched by
whom"; tightening to per-entry edges is a possible future refinement, not a
gap.
