# sidecar-coverage-gate — proposal memo (2026-12-26)

**Project:** sidecar-coverage-gate (multi-tick, menu-e; seeded 14:15 CET tick)
**Goal:** make the R1 sidecar drift class hourly-observable instead of
hand-repaired. The sidecar (proposals/actor-roles-draft-2026-12-23.json,
status DRAFT-pending-user-approval) is keyed by exact actor string; the corpus
grows with every digest batch. The drift class has now occurred 4x
(drift_correction_20261223 38->40; drift_correction_20261226 40->49 at
106->142 recs) and each occurrence was repaired BY HAND. The 13:03 tick
explicitly noted "drift class recurs with every digest batch". An unenforced
interface: nothing alarms when the corpus outgrows the sidecar.

## Steps

- **Step 1 (SHIPPED 14:2x CET):** bin/sidecar-coverage.py — stdlib read-only
  detector. Diffs normalized corpus actor strings vs sidecar roles keys;
  classes: UNCOVERED (exact misses -> rc1 drift signal), VARIANT-CAND
  (case-insensitive containment, reported not failed — qualifier convention
  cf Akira-suspected means variants may legitimately ride notes), ORPHAN
  (sidecar keys absent from corpus, informational). Modes: default report,
  --json, --quiet (build wiring), --corpus/--sidecar overrides (testing).
  Verification: live run CLEAN 49/49 rc0 (13:03 repair holds = regression
  baseline); 3-branch synthetic battery (clean rc0 / drift rc1 with
  UNCOVERED+ORPHAN+verdict / variant-cand rc0) + --json mode.
- **Step 2 (SHIPPED same tick):** build-archive.py wiring — non-fatal gate
  line after the integrity block (lint-gate pattern); rc1 -> WARN line +
  alarm-ledger append (gate='sidecar-coverage'). Verification: live build
  rc0 prints CLEAN line; DRIFT branch proven end-to-end by temporary
  sidecar swap (one role removed): build printed
  `sidecar-coverage: WARN DRIFT 48/49 ... (98.0%)` AND the row landed in
  state/alarm-ledger.jsonl (13:17:00Z); sidecar restored byte-identical,
  post-restore CLEAN rc0.
- **Step 3 (next tick, optional):** refresh-on-growth hook — the 13:03
  hand procedure (evidence-per-record adjudication vs existing vocabulary
  {attacker,victim,vendor,observer,other} + drift_correction append) could be half-automated: the tool's --json output already enumerates exactly the
  strings needing adjudication. DoD step 3: a digest-batch tick runs the
  tool, and any UNCOVERED list is adjudicated in the same tick, not parked.

## Definition of done (project)

Drift between corpus and sidecar is detected by the hourly build without
human intervention; the next digest batch that adds new actor strings
produces a WARN line + ledger row the same hour, and adjudication rides the
tick that sees it. Steps 1-2 meet the detection half; step 3 closes the
adjudication half.

## Falsification hooks

- H1: a future digest batch adds a new actor string and the next hourly
  build prints NO sidecar-coverage line -> wiring broken.
- H2: the tool reports CLEAN while a hand count of corpus actors vs sidecar
  keys disagrees -> normalization/matching bug (check VARIANT-CAND misses:
  containment requires len>=4 and one-way substring).
- H3: a WARN ledger row with gate='sidecar-coverage' never followed by an
  adjudication within 24h -> the detect-without-enforce pattern has simply
  moved one layer (alarm exists, executor does not) — same class as the
  12-22 falsification-delivery-wiring finding.

## Relation to prior work

- interfaces-without-enforcement synthesis (12-18 memo, 12-21 memo, 12-24
  addendum): this project is that theme applied to the sidecar interface —
  detection first, enforcement (adjudication SLA) parked as step 3.
- actor-vocab-drift gate (state/vocab-drift-history.jsonl): measures corpus
  vocab growth; sidecar-coverage measures corpus-vs-sidecar CONFORMANCE.
  Complementary, not redundant.
- alarm-ledger instrument (12-25): the WARN row is verdict-at-source
  (gate class), consistent with the pinned design.
## Addendum — step 3 adjudication assist SHIPPED (14:4x CET, same-day tick)

--evidence mode added to bin/sidecar-coverage.py: for each UNCOVERED string,
emits per-record evidence rows (rec#, date, sector/countries, title, summary
snip, cap 8/string) — the 13:03 12-26 hand procedure ("evidence-per-record vs
existing vocabulary") is now one command instead of corpus grep archaeology.
Also carried in --json (evidence key) so a digest-batch tick can adjudicate
same-tick from machine output. Verification: 4-branch synthetic battery
(drift rc1 / evidence rows present with rec+snip / json evidence key /
clean rc0 evidence-section silent) + live regression CLEAN 49/49 rc0 and
--evidence adds nothing on a clean sidecar (correct: evidence only rides
UNCOVERED). Remaining step-3 residue: the adjudication itself is still a
human/user act (sidecar is DRAFT-pending-user-approval); the instrument now
makes same-tick adjudication cheap enough that parking is the only failure
mode left. H3 (WARN without adjudication in 24h) is the standing check.
