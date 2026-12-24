# merge-dryrun rehearsal (2026-12-24 09:5x CET tick, project: merge-dryrun-rehearsal)

## Goal
Rehearse the D4 dup-pair merge EXECUTION PATH (merge-rules.json E1: "re-derive
all indices from the live file at execution time") before the user OK lands, so
execution day is zero-improvisation — same pattern as trio-executor (04:47) and
the wind-p1/p2p3 rehearsals.

## Tool
bin/merge-dryrun.py (stdlib, READ-ONLY against the corpus; --corpus override).
Encodes the adjudicated conservative plan as 19 events with 0-based pair
indices + title-fragment drift guards; verifies every index against the live
corpus; resolves keep/drop per V1 (keep-rich/drop-poor) except three
ADJUDICATED_KEEP overrides; simulates the removal; computes the E2 blast
radius over rec-NN refs (1-based prose convention) in lab-notebook.md +
proposals/*.md. rc 0 = all verifications pass.

## Live run result (2026-12-24, corpus 120)
- 19/19 events verified (title fragments match; no index drift since the
  09:17 re-derivation — tail-only-append convention holds a fourth day).
- Plan reproduces the conservative R2 branch EXACT: 19 drops, 120 -> 101.
  (The memo's "18/19" range: the 18-variant excludes one user-judgment edge;
  the encoded plan is the 19-drop branch.)
- E2 blast radius: 96 rec-NN refs in 129 files, ALL 96 disturbed
  (21 DANGLE + 75 SHIFT). Cause: the plan drops idx 0 (Atlas Copco), so every
  ref above it shifts. This is the strongest quantitative argument yet for
  stable-record-ids Option A riding the same atomic edit (D5 thread).

## Finding 1 — index-convention hazard (resolved)
The memo chain MIXES 1-based and 0-based pair notation: {16,117} memo = 0-based
(16,116) (fixed 09:04); Omaha {101,113} = 0-based (100,112); Akira {9,57,107}
= 0-based (8,56,106). Every encoded pair was re-verified against live record
titles before encoding; the tool's title fragments are permanent drift guards.

## Finding 2 — V1 vs memo adjudication conflict (Atlas Copco)
V1 mechanical (sources, then summary length) picks keep-0/drop-10; the 12-18
memo table adjudicates keep-10 (Cision press release = primary, carries
'authorities informed / restoration'). ADJUDICATION WINS over the heuristic;
encoded as ADJUDICATED_KEEP['Atlas Copco group-wide']=10. Lesson: V1's
length-proxy for "richer" is not equivalent to the primary-source rule.

## Finding 3 — V1 keeps the LATER re-report in 5 of 6 R2-era re-coverages
Payex (keep 53), Mitel (keep 91), Omaha (keep 112), Nova Scotia (keep 57),
CERT-SE (keep 109) — the longer/later record wins V1, but the re-coverage
convention elsewhere keeps the ORIGINAL. Drop COUNT is unaffected; only the
keep-side identity changes. Flagged as a judgment point for the user in the
dup-pair-merge-decision thread (keep-original vs keep-rich for re-coverages);
the tool prints the rule column so execution day can flip per-event if the
user chooses.

## Status
Tool shipped, dry-run green (rc 0). The merge itself remains user-gated
(dup-pair-merge-decision thread; arithmetic re-derived + now rehearsal-verified).
Next step after user OK: execute the atomic edit per merge-rules.json E1-E3,
with merge-dryrun.py output as the pre-edit verification report.