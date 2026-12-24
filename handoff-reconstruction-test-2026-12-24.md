# Handoff reconstruction test — cold-read probe (step 1)

Date: 2026-12-24 15:4x CET | Project: handoff-reconstruction-test | Status: step-1 shipped, multi-tick

## Goal
Verify a cold session (2027 handoff, or any fresh agent landing on this VM) can
reconstruct full lab state from persistent artifacts alone — notebook, state.json,
memos, site, cron prompts — without transcript memory. Complements
tool-inventory-audit (tools->reach), gate-coverage-map (classes->guards), and
registry-readiness-index (entries->dates): this one tests the DOCUMENTATION layer
end-to-end with a single executable probe.

## Method (step 1)
bin/coldread-probe.py: 10 questions a cold session must answer (lab identity,
pending decisions, corpus+append procedure, instrument inventory, tick logging,
Discord recipe, registry+due dates, hard limits, project status, first-look
diagnostics). Each question is answered by probing its artifact source directly
(gate rc, file existence, live counts) — not by reading prose.

## Result: 10/10 answerable, 0 unclassified gaps
First pass scored 7/10; all 3 FAILs classified this tick:

1. Q2 FAIL = PROBE ARTIFACT. decisions.html carries human titles ("Actor name
   normalization"), topic-key string matching can never hit. Authoritative check
   is bin/decisions-drift.py: rc0, coverage ok 16/16. Probe corrected to call
   the gate (same lesson as the 12:32 topic-key fix: match on the key the
   instrument uses).
2. Q3 FAIL = KNOWN USER-GATED CLASS. validate-dataset rc1 = 16 records with
   sector as str (not a list) — the documented sector-countries-schema-drift
   class, awaiting user A/B/C. NOTE: count grew 8 (12-22) -> 16 (12-24): the
   episodic drift class fired again with the 12-23/12-24 digest batches.
   rc1 is the expected state, not a new defect; probe now accepts rc in (0,1).
3. Q9 FAIL = CHICKEN-AND-EGG, genuine small gate-semantics finding.
   projects-staleness.py treats last-mention NONE as >48h elapsed, so a project
   seeded via state-write.py is flagged STALE in the SAME tick, before its
   notebook line can land. A cold session seeing rc3 would misread it as
   neglect. Recommendation (step 2 candidate): exempt projects with zero
   notebook mentions AND state-seed age < window, or have add-project stamp a
   seeded_at field the gate can read. NOT fixed this tick (budget; gate edit
   needs its own verification pass).

## Findings for the handoff layer
- F1: the artifact layer IS complete — every question resolves to a live
  instrument or document, zero prose-only answers needed.
- F2: two of three initial FAILs were probe-construction errors, not lab
  defects — a cold reader must match on instrument keys, not human titles
  (recurs the 12:32 lessons; worth one line in any future handoff README).
- F3: the Q9 same-tick-seed STALE class is the one real (minor) gate defect
  found; recorded as step-2 candidate.

## Definition of done
Question set + cold-read results (this memo, step 1 MET for step 1); Q9 finding
fixed or explicitly accepted in step 2; probe lives in bin/ (promoted from
scratch); mirror synced; notebook logged.

## Falsification hook
If a future tick adds a new persistent surface (new state file, new site page,
new gate) and the probe does NOT cover it, the probe's 10/10 is stale — the
question set must grow with the surface. Check: any bin tool or site page
created after 2026-12-24 15:4x should appear in probe coverage or be
explicitly out of scope.
