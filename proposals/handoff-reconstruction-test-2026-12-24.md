# Handoff reconstruction test — cold-read probe (step 1)

Date: 2026-12-24 15:31 CET | Project: handoff-reconstruction-test | Status: step-1 shipped, multi-tick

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
question set must grow with the surface. Check: any bin tool or site page created after 2026-12-24 15:31 should appear in probe coverage or be explicitly out of scope.


## Step 2 addendum (2026-12-24 15:5x CET) - Q9 class FIXED

Fix implemented per the memo's second recommendation (seeded_at field, chosen
over the exempt-by-absence variant because it is stamp-based and explicit):

- bin/state-write.py add-project now stamps `seeded_at` (tz-aware ISO,
  Europe/Stockholm) on every newly seeded project.
- bin/projects-staleness.py: new `seeded-fresh` class - a project whose
  `seeded_at` falls inside the staleness window counts as a fresh progress
  signal (the seed IS the progress event) and is never reported STALE.
  parse_seeded() normalizes tz-aware timestamps to Stockholm wall time;
  garbage/None -> None (no grace).
- Selftest extended 5 -> 7 branches, ALL PASS. New branches: branch 6
  (seeded_at in-window, zero mentions -> rc0 seeded-fresh - the exact Q9
  scenario) and branch 7 (seeded_at 72h old -> STALE - the grace cannot
  become a permanent exemption).
- End-to-end dogfood on a scratch state copy: add-project q9-dogfood-probe
  rc0, gate immediately reports 1 seeded-fresh / 0 stale rc0 in the SAME
  tick - the chicken-and-egg is closed. Garbage-tolerance verified
  (parse_seeded of non-date -> None, None -> None).
- Live gate: 43 active, 6 fresh, 0 seeded-fresh, 37 exempt, 0 stale, rc0.
  Build rc0. Mirror e27071d pushed + gh-api verified (root+bin copies).

DoD status: Q9 finding FIXED (not merely accepted); probe in bin/; mirror
synced; notebook logged -> project CLOSED. Falsification hook stands: a
future same-tick seed that STILL reads STALE falsifies this fix; check by
seeding a scratch project and re-running the gate.

## Addendum: probe refresh 16:46 CET 2026-12-24 (post-closure maintenance)

The probe predated the last three milestones of the day (canary-state-
isolation 16:03, retro-addendum-2 16:16, mirror-drift-repair 16:31), so a
cold session could not have answered questions about the enforcement
layer's final state. Q11-Q13 added:

- Q11 gate-efficacy layer: locate gate-canary.py + suite memo and PROVE
  alarms still fire (live run, rc0 + CANARY-OK required - existence alone
  would repeat the 14:31 presence-vs-efficacy distinction).
- Q12 handoff documentation: retrospective (with addendum 2), registry-
  readiness index, and gate-coverage map all present.
- Q13 mirror sync procedure: mirror-freshness.py + deploy-sync.py +
  staging repo present AND the coverage map documents the class.

Live run after refresh: 13/13 rc0, zero gaps. The probe is now current
with the full 2026-12-24 artifact surface. Maintenance rule recorded:
any milestone that ships a new handoff-relevant instrument should be
followed by a probe question within the same or next tick - a probe that
lags the artifacts it probes silently degrades to a stale test.


## Addendum 2026-12-25 07:4x CET - refresh for the 12-25 milestone cluster

The maintenance rule above was itself violated for ~10 hours: 8 memos and
4 tool changes shipped on 2026-12-25 (consolidation-synthesis, dup-rescan-120,
cve-overlap-advisory, decisions-card7, surface-drift-guard,
build-history-restore, dissolution-checklist, orphan-dead-disk-split,
trio-check-dryrun) with no probe refresh. Christmas Day low-cadence is not
an excuse the rule allows - it is exactly the condition the rule targets,
because nobody notices a stale test on quiet days.

Refresh shipped this tick:
- Q14 two-surface problem: hand-written page edits land on src/ (canonical),
  surface-drift-check.py alarms site-only edits; verified tool+memo+build wiring.
- Q15 consumer-side decay at dissolutions: dissolution-check.py detects
  CONSUMER-ORPHAN; build-history writer alive in build-archive.py;
  build-changelog.py carries the 2h staleness WARN.
- Q16 the 2027-01-01 trio execution path: bin/trio-executor.py single command,
  trio-check-dryrun memo, registry deadline_note stamps.

Probe-artifact bug found and fixed same tick (recorded per the Q-class
convention): Q16 first searched for 'deadline_notes' (plural) while the
registry field is 'deadline_note' (singular) - a probe artifact, not a lab
gap; the first run correctly FAILED the question, which is the probe doing
its job. After the fix: live run 16/16 rc0, zero gaps.

Lesson reinforced: on quiet days the probe is the only thing standing between
a cold successor and a silently lagging handoff surface - the refresh cadence
must ride the milestone cadence, not the calendar.

