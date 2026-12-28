# Synthesis memo #18 — does detection stop drift? (2026-12-27)

Project: drift-recurrence-census (menu-a+b). Data: lab-notebook.md 2026-12-17..12-27,
state/drift-recurrence-census.json (step1: 6 classes, 52 raw events w/ line anchors;
step2: 52/52 adjudicated). Method: manual adjudication into
RECURRENCE/REPAIR/DETECTION/INSTRUMENT/PREVENTION/MENTION classes, then per-class
pre/post-instrument recurrence comparison.

## Thesis under test

Memo #1 (interfaces-without-enforcement, 12-18) asserted the ladder
prevention > detection > archaeology from three examples. The lab then shipped ~10
detection instruments in 9 days, and every one was preceded by a recurrence.
Nobody had measured whether detection-only actually stops recurrence. This memo is
that measurement.

## Per-class results (full tables in state/drift-recurrence-census.json step2)

| class | instrument | pre | post | verdict |
|---|---|---|---|---|
| hook-verdicts-coverage | 12-25 | >=4 | 2+ | RECURRENCE CONTINUES POST-DETECTION |
| sidecar-actor-drift | 12-26 14:17 | 4 hand-repairs | 0 (window <13h) | INCONCLUSIVE — window too short |
| state-write-bypass | 12-24 contract / 12-26 ring | 1 | 1 in 30h | DETECTION-CAUGHT, PREVENTION-ABSENT |
| mirror-freshness | 12-21 | 0 | ~5/6d, flat rate | DETECTION WORKING AS INTENDED |
| notebook-line-format | 12-22 lint + 12-25 prevention | 2/3d | 1/2d declining | WEAKLY SUPPORTED (small n) |
| sector-field-schema | 12-18 lint + 12-22 ingest check | burst 12-16 | 0 in 9 days | STRONGEST PREVENTION EVIDENCE |

## Verdict

Memo #1's ladder is SUPPORTED WITH ONE REFINEMENT. The refinement is the
writer-behavior / workflow-inherent split:

1. Detection-only never stops recurrence for WRITER-BEHAVIOR classes (the drift is
   produced by the lab's own write behavior). It catches fast — both bypasses were
   caught within the hour — but the behavior persists. Prevention requires
   write-time enforcement (refusal at the write site), not a read-side gate.
2. For WORKFLOW-INHERENT classes (mirror-freshness: every milestone push desyncs
   the mirror by construction), a flat recurrence rate is the CORRECT shape.
   Detection-only is the right instrument there; "stop recurrence" is the wrong
   success metric.
3. The only class with prevention-at-source (sector schema, dedup-at-ingest) is
   the only one with a clean post-instrument record. Ladder supported where the
   ladder applies.

## Design rule (the deliverable)

Before building any future gate, classify the drift:

- writer-behavior -> build ENFORCEMENT (write-site refusal), or accept the gate as
  a fast journal and plan the enforcement separately;
- workflow-inherent -> build DETECTION + FP hygiene, and measure against rate,
  not against zero.

Misclassification is the failure mode this census exposes: the lab spent 9 days
building detection for classes whose root cause was behavior, then was surprised
that the classes kept recurring.

## Falsification hooks

H18-1: If the next writer-behavior class receives write-time enforcement and still
recurs at its pre-instrument rate over a 14-day window, the refinement is
FALSIFIED — enforcement is not sufficient for writer-behavior classes and the
design rule loses its enforcement branch.

H18-2: If a class with NO detection instrument ever shows zero recurrence while a
similarly-situated instrumented class keeps recurring, the instrument-causality
reading is falsified (the classes differ for reasons unrelated to gates).

H18-3: If the sidecar-actor class (INCONCLUSIVE, window <13h) shows a post-
instrument hand-repair by 2026-12-28 14:17 CET, the class moves to
DETECTION-CAUGHT/PREVENTION-ABSENT and the writer-behavior count grows; if the
H3 24h SLA fires cleanly with no hand repair, the class becomes the second
clean-record example and the refinement's item 1 weakens.

## DoD

per-class timeline table (step2 json) + verdict memo (this file) + >=2 hooks
pinned + series-index addendum + mirror sync. MET on ship.

## Addendum 2026-12-28 11:5x CET — H18-3 adjudicated (event-horizon-watch pre-arm advance)

H18-3 FIRED (branch 1), ahead of its 2026-12-28 14:17 CET deadline — the
discriminating event already occurred inside the window, so the verdict was
determinable at the 11:45 tick rather than held to 14:17.

Evidence chain:
- Instrument (bin/sidecar-coverage.py + build gate) installed 2026-12-26
  14:17 CET; the 4 documented hand repairs (incl. the last, 12-26 13:03) all
  predate it.
- Post-instrument recurrence: the 12-28 07:30 digest batch grew the corpus
  153->166 recs with 22 new actor strings; the gate DETECTED the drift
  (hourly WARN DRIFT 49/58 = 84.5% alarm-ledger rows) -> DETECTION-CAUGHT.
- The repair was hand-performed same-tick 12-28 07:4x CET (5th drift
  occurrence: roles 49->71, coverage CLEAN rc0, drift_correction_20261228)
  with no write-time enforcement in place (sidecar still DRAFT awaiting user
  R1 approval) -> PREVENTION-ABSENT.

Consequence per the hook text: the sidecar-actor class moves to
DETECTION-CAUGHT/PREVENTION-ABSENT and the writer-behavior count grows. The
clean-record branch (second clean exemplar, refinement item 1 weakened) is
moot — a hand repair occurred inside the window. The 2026-12-28 07:4x repair
also satisfied the standing H3 24h SLA (same-tick, far inside 24h).

Verdict flip: hook-verdicts.py "drift-recurrence-census-2026-12-27.md:69"
PENDING/live -> FIRED/live=False; hook-verdicts.json regenerated rc0
(resolved count 11->12); event-horizon tracked conditions 20->19 (H18-3
dropped, as expected); build-archive rc0; mirror synced.
