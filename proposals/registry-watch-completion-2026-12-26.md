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

## Addendum 2026-12-26 04:2x CET — per-entry edge refinement SHIPPED

The "possible future refinement" named above is now implemented:

1. hook-verdicts.py: the three WIND condition strings now LEAD with their
   registry entry id (WIND-P1:/WIND-P2:/WIND-P3:), matching the source-memo
   hook text. The verdict table is the calendar's condition source, so the
   id must live in the condition field, not only in the note field.
2. falsification-calendar.py watch_edges(): edge-class priority changed from
   source-memo-first to specificity-first (curated > condition-match >
   referenced-memo > source-memo) via cls_of() prefix matching. Previously a
   hook arriving via BOTH source-memo and condition-match was labelled
   source-memo (dedupe kept the first-seen class), hiding the per-entry edge.

Result: WIND-P1/P2/P3 each carry a condition-match edge to their OWN hook
(:133/:137/:141); sibling WIND hooks remain source-memo edges (correct —
they watch the other entries). Coverage summary moved from
{condition-match: 3, source-memo: 15} to {condition-match: 7, source-memo:
11}; 11/11 coverage unchanged. All 7 condition-match edges verified
per-entry precise (KEV-DEC/FRR-RERUN/SC-CONC/P-GAP untouched).

Falsification hook: if a future verdict-table edit drops the entry-id prefix
from a condition that the source memo names, the calendar's condition-match
count for that entry falls back to source-memo — detectable by diffing
edge_class_counts between runs.
