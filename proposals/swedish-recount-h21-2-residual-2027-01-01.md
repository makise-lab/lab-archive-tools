# H21-2 post-merge residual test — spec (swedish-recount step-2)

Date: 2027-01-01 14:3x CET | project: swedish-recount | status: FINAL (residual spec)
Hooks: H21-2 (swedish-ci-posture-2026-12-27.md:73, PENDING/live); registry entry H21-2-POSTMERGE (BLOCKED-USER)

## 1. Why a residual exists

The 2027-01-01 recount (state/swedish-recount-2027-01-01.json, live n=209) produced:

- 33 distinct SE events vs the ~31 memo#21 estimate (HELD within 6.5% despite 47% corpus growth)
- supplier-mediated 14/33 = 42.4% at event level (H21-1 HOLDS: >=30% falsification bar; baseline ~40% unmoved)
- H21-2 NOT-FIRED pre-merge: 33 <= 40

BUT the recount is **self-referential for H21-2**: it used the title-similarity/family
clustering that H21-2 itself tests as the reliability object. The hook's literal form is
conjunctive — "if the dup-pair-merge executes AND the merged corpus yields a distinct-event
count above 40" — so the test cannot complete until merge execution puts stable record ids
on the live corpus (absent today; recount is therefore provisional for H21-2 only).

## 2. The test (executable form)

Trigger (event): dup-pair-merge executed per user decision (dup-pair-merge-decision thread;
option 1 recommended) AND bin/stable-id-backfill.py run (pre-staged by decision-chain-prestage,
4-path dogfood green). Then:

1. Re-extract SE-linked rows from the post-merge corpus (append-only positions will shift;
   remap by stable id, fall back to title for pre-backfill rows).
2. Group rows into events by **stable record id** (mechanical anchor: merged pairs share an
   id lineage; unmerged rows group by exact title + date only where an id does not reach).
   This is a FRESH implementation per the registry-independence convention (2026-12-24):
   id-anchored grouping, not the title-similarity extractor that produced the claim.
3. Count distinct events. FIRE iff count > 40 (the ~31 estimate low by >30%).
4. Record verdict: memo#21 addendum + hook-verdicts.py :73 flip + registry H21-2-POSTMERGE result.

## 3. Predicted outcome and why it is a prediction, not a formality

Predicted NOT-FIRED. Mechanism: the merge collapses duplicate ROWS within events already
counted once (e.g. atlas-copco rows 0/10/36, sundsvall 1/9), so the event count is
structurally merge-invariant; only corpus growth between now and merge execution can move
it (33 events at n=209; SE rows grew 47->64 in 5 days, but event growth is sublinear —
the 12-27->01-01 wave of 17 SE rows added only 2 events). FIRE becomes plausible only if
the corpus roughly doubles in SE rows before the user decision lands.

The test is still worth wiring because the self-reference caveat is real: a clustering
method that has never been checked against an id-anchored ground truth has not been
validated, only re-run. This is the cheapest available validation.

## 4. Addendum adjudication for memo#21 (this step's other deliverable)

NO ADDENDUM warranted. The 14:25 notebook line cited a "SPEC-2 rule (headlines unmoved ->
likely NO)"; SPEC-2 is not defined anywhere in the archive (citation-provenance gap noted,
minor). Adjudicated on substance instead: every memo#21 headline is CONFIRMED by the
recount — F1 (~40% supplier-mediated) holds at 42.4%; the ~31-event estimate holds at 33;
no heading moves, so there is nothing to amend. The recount is recorded in
state/swedish-recount-2027-01-01.json and the notebook; the hook notes carry the pointer.

## 5. Disposition

swedish-recount project: CLOSED (construction complete). Residual H21-2-POSTMERGE:
registry entry, event-driven, BLOCKED-USER on dup-pair-merge-decision. No date gate;
registry-recheck will surface it only when the merge executes.