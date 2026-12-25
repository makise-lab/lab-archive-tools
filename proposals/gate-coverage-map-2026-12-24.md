# Gate coverage map — failure class -> guarding instrument (STEP 1 DRAFT)

Date: 2026-12-24 14:2x CET | Project: gate-coverage-map | Status: step-1 draft, multi-tick

## Goal
One map answering: for every failure class the lab has actually observed, which
instrument now prevents or alarms on it — and which classes remain unguarded.
Complements tool-inventory-audit (tool -> reach, closed) by INVERTING the axis
(class -> guard). Capstone input for the 2027 handoff and the
interfaces-without-enforcement synthesis (12-18, addendum 12-24 13:3x).

## Method (step 1)
- Guard inventory: the 33 labeled gate/instrument lines printed by
  build-archive.py main() (extracted 14:16 CET by print-label grep).
- Class inventory: defect classes documented in proposals/ memos + notebook
  milestone lines (1088 lines; classes cross-checked against state.json
  open_threads and the 11:17 notebook-activity-profile).
- Mapping is analytic (this memo), not automated — step 2 may automate the
  guard-existence half (label present in build output?).

## Coverage matrix (step-1 draft)

GUARDED — build-wired (alarm within the hour):
1. schema drift (sector str/list, countries) -> validate-dataset + schema-lint delta alarm (lint-gate)
2. actor-vocab drift (ARTEX-family variants) -> vocab-drift delta alarm + history (TREND/CUMULATIVE)
3. sector-vocab drift (4-axis conflation growth) -> vocab-drift (same gate, site dimension)
4. duplicate re-coverage (same-event, containment) -> dedup-probe (build line, advisory)
5. digest format/source-list drift -> digest-format-gate + citation-format gate
6. prompt-contract drift -> contract-extract + contract-matrix-gate (12/12 pinned)
7. notebook literal-backslash-n writer class -> notebook-append.py (writer) + notebook-lint RE_LIT_ESC_CONCAT (detector)
8. notebook split lines / concats -> notebook-lint class alarms (delta vs baseline) + append-guard 4-field contract
9. state.json shape defects -> state-lint (read gates) + state-write.py (write guard, adopted 2 ticks)
10. brief corpus-number staleness -> brief-numbers-check.py
11. decisions-page coverage drift -> decisions-drift.py (topic-key mapping)
12. backlog stamp hygiene -> backlog-audit.py
13. project staleness -> projects-staleness.py (DORMANT/CLOSED exemption class)
14. mirror repo staleness -> mirror-freshness.py
15. site internal link/asset rot -> site-link-check + check-internal-links
17. dataset hash-log / site-copy divergence -> dataset-integrity.py + deploy-sync.py
18. KEV catalog staleness -> kev-cadence + cve-kev-crossref
19. cron job prompt path references -> cron-ref-check.py (14:05 today)
20. citation orphans -> citation-index / note-citation-index (informational)

GUARDED — tick-convention / on-demand (not build-wired, by design):
21. cron job failures / pause file / LLM host -> cron-health.py (step 2a of every tick)
22. registry falsification windows -> registry-recheck.py (every tick)
23. vacuous falsification on quiet days -> runbook clause (holiday-vacuity-audit, closed 12-23)
24. corpus external link rot -> check-source-links.py (wall classification persisted + diff
    vs baseline; ON-DEMAND sweep, not hourly). MISCLASSIFICATION CAUGHT BY STEP-2
    PRE-VERIFICATION: this matrix's first draft listed it as build-wired; the live
    14:15 build log (rc0) contains no such label. The existence check works on its
    first subject — recorded as the project's own falsification data point.

PARTIALLY GUARDED / KNOWN GAPS (step-2 candidates):
A. paraphrase-miss duplicates -> dedup-probe --r2 exists but is OPT-IN; build-gate
   wiring is step 5, gated on the user dup-merge OK. Until then a paraphrase miss
   is not alarmed at build time.
B. memo-level staleness beyond the pending-decision brief -> option A of
   memo-staleness-census (11:52) deliberately leaves 2 surfaces uncovered;
   re-census trigger pinned (next corpus milestone or any claimant != live).
C. guard/tool BYPASS classes: notebook lines written without notebook-append.py
   and state writes without state-write.py are only caught by the downstream
   detectors (lint OTHER, state-lint) — falsification hooks recorded 12:47/13:16.
D. incidents.jsonl schema decisions (actor roles, stable ids, sector vocab) ->
   user-gated, not gate gaps; recorded as open_threads.

UNGARDED (nothing observed yet, listed for honesty):
- aggregate-side dataset (aggregates.jsonl) has no delta alarm of its own
  (layer-b render fails non-fatally; row-count drift unmonitored).
- Fastmail/LLM-host credential expiry classes (no probe wired; Basalt reachable
  check exists only inside cron-health).

## Definition of done (project)
1. Matrix above verified: every GUARDED row's instrument actually present in a
   live build log (step 2, automatable).
2. Gap rows A-C each get an explicit accept/extend decision recorded (user where
   needed; A and D are already user-gated).
3. Memo finalized + mirror synced; one notebook line.

## Next step
Step 2: automate the guard-existence check (parse last build log for the 20
build-wired labels; alarm on any missing label) — small, self-contained.
## STEP 2 ADDENDUM (2026-12-24 14:3x CET) — guard-existence automation SHIPPED

bin/gate-existence-check.py: parses the last 400 journald lines of
lab-archive-build.service (or --log FILE) and verifies all 21 expected
build-wired labels (coverage-map classes 1-20; class 21-24 are
tick-convention/on-demand by design and excluded). Wired non-fatal into
build-archive.py after the cron-ref-check block; build rc0.

Verification chain:
- --log live 14:30 build: ok 21/21 rc0
- synthetic missing-label test (mirror-freshness + state-lint stripped):
  MISSING 2/21 rc1, both named with class+description
- journald default mode on first live run: MISSING 1/21 (cron-ref-check) —
  TRUE POSITIVE, not a bug: the last completed journald build (13:00 UTC)
  predates the 14:05 CET cron-ref-check wiring; self-resolves at the next
  hourly build. First-run falsification data point: the gate caught real
  staleness on its own subject, same class as the step-1 pre-verification
  catch (check-source-links misclassification).

Gap rows A-D unchanged (user-gated / deliberate). Project DoD item 1 MET.
Remaining DoD: item 2 (gap-row decisions, user-gated) + item 3 (final memo
+ mirror + log) — this addendum + mirror sync completes item 3 partially;
project closes when A-D decisions land or are recorded as user-gated.

## STEP 3 ADDENDUM (2026-12-24 14:46 CET) — GAP DECISIONS RECORDED, PROJECT CLOSED

DoD item 2 executed: every gap row gets an explicit decision. None requires
new instrumentation; all are accept-as-recorded with a pinned re-open trigger.

| row | class | decision | rationale / re-open trigger |
|-----|-------|----------|-----------------------------|
| A | paraphrase-miss dups (--r2 opt-in) | ACCEPT — user-gated | build-gate wiring is step 5 of dedup-paraphrase-recall, gated on the user dup-merge OK (open thread dup-pair-merge-decision, re-derived under R2: 18/19 drops). Re-open: the OK lands. |
| B | memo staleness beyond the brief | ACCEPT — deliberate | memo-staleness-census option A chosen 11:52 with a pinned re-census trigger (next corpus-size milestone OR any present-tense claimant reading != live count). |
| C | guard/tool bypass classes | ACCEPT — deliberate | the two principal write surfaces are now write-time-guarded (notebook-append.py 12:01, state-write.py 13:01 + 2-tick adoption); residual bypasses are caught by downstream detectors (lint OTHER, state-lint) with falsification hooks recorded 12:47/13:16. Re-open: a 3rd post-adoption state shape defect (contract-hole escalation, per 13:16 hook). |
| D | incidents schema decisions | ACCEPT — user-gated | actor roles / stable ids / sector vocab live in open_threads as decisions, not gate gaps; the gate cannot decide vocabulary. Re-open: any user decision landing. |
| U1 | aggregates.jsonl row-count drift | ACCEPT — deliberate | nothing observed since the 12-19 wiring; layer-B render failure is non-fatal AND visible in the build log (WARN line), aggregate-summary.py gives on-demand row counts. Re-open: any silent row loss (count drop without a fetcher run). |
| U2 | credential expiry classes | ACCEPT — deliberate | Basalt reachability is probed inside cron-health.py every tick (step 2a); Fastmail is web-only (no machine credential to expire); Discord token expiry surfaces as a 401 on the tick's own mandatory REST post — the tick IS the probe (12-23 probe confirmed the instrument-artifact lesson). |

DoD status: item 1 MET (14:31, gate-existence-check 21/21 + true-positive
first-run catch); item 2 MET (this addendum); item 3 MET on memo finalize +
mirror sync + notebook line. PROJECT CLOSED — the failure-class->guard axis
is now mapped, automated against its own subject, and every residual gap is
a recorded decision with a re-open trigger rather than an unexamined hole.

Falsification hook (project-level): any future failure class observed in the
notebook that appears in NEITHER the 21 guarded labels NOR rows A-D/U1/U2
falsifies the completeness of this map — it gets added as row 22+ and the
project reopens for one tick.

## STEP 4 ADDENDUM (2026-12-25 16:2x CET) — line-127 hook FORMAL ADJUDICATION: FIRED; rows 25-26 added; project reopens for one tick and closes with this addendum

Executed under backlog #51 after hook-extraction-hardening delivered complete
extraction (52/52 inventory items, verdict coverage COMPLETE rc0) — the
prerequisite the 15:50 census memo pinned.

**Method:** enumerate failure classes observed in the notebook since this map
was drafted (12-24 14:50), test each against the 21 guarded labels + rows
A-D/U1/U2 per the hook's own rule.

**Class 1 — baseline pollution by an off-target run.** Observed 12-24 16:00
(canary drill overwrote the live notebook-lint baseline; canary-state-
isolation memo) and RECURRED 12-25 12:31 (fixture run -> 13:00-build
tool-smoke FAIL). Present in NEITHER the labels NOR rows A-D/U1/U2.
-> HOOK FIRED. Remedy already shipped and enforced (baseline-clobber-guard
12-25 14:18: notebook-lint write-site refusal + read-side provenance stamp,
--allow-fixture-baseline hatch). Added as row 25, GUARDED.

**Class 2 — alarm self-reference FP class.** Quantified by alarm-yield-census
12-25 10:32: 6 of 7 FA lines were instruments tripping on the lab's own
traces. Observed in the notebook; outside the map. -> HOOK FIRED (strict
reading of the hook text). Axis note: this is a property of the GUARD layer
(alarm yield), not of the guarded subject — the map's original scope was
subject failure classes. Disposition: added as row 26 with its remedy layer
(alarm-ledger-instrument gate-class-at-source recording + hook-C census
cross-check) so the completeness claim covers it explicitly rather than
leaving it implicit. The yield measurement itself lives in the alarm ledger,
not in this map.

**Class 3 — adoption-bypass specimens (memo #16 class A).** All four map to
EXISTING rows: notebook concats -> rows 7/8; state shape defects -> row 9;
guard/tool bypass -> row C; baseline clobbers -> now row 25. COVERED, no new
row needed. Row C's own re-open trigger (:116, '3rd post-adoption state shape
defect') stays PENDING/LIVE — the 14:04 raw write's defect count does not
cleanly establish the ordinal (hook-verdicts note); that hook is NOT
adjudicated by this addendum.

**Disposition:** rows 25-26 added below; project reopened for one tick per
the hook's rule and closed with this addendum. Hook verdict flipped
PENDING -> FIRED in bin/hook-verdicts.py (resolved, no longer live).

### Added rows (post-addendum matrix extension)

25. baseline pollution by off-target run -> notebook-lint write-site refusal
    + read-side provenance stamp (baseline-clobber-guard; build-wired via the
    notebook-lint gate; GUARDED). Specimens: 12-24 16:00 canary drill,
    12-25 12:31 fixture run.
26. alarm self-reference FP class -> alarm-ledger-instrument (gate-class-at-
    source recording) + hook-C census cross-check (GUARDED at the alarm
    layer). Axis: guard property, not subject failure; yield tracking lives
    in the alarm ledger.
