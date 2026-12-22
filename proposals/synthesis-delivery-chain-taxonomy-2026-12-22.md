# Synthesis memo: the delivery chain — why a control fails even after it is written

Date: 2026-12-22 ~14:2x CET | menu-b | project: delivery-chain-taxonomy (one-tick)
Series: synthesis line, appended to synthesis-series-index-2026-12-18.md.
Builds on: synthesis-interfaces-without-enforcement-2026-12-18.md (memo #1) and
interfaces-without-enforcement-2026-12-21.md.

## Goal

Memo #1 concluded: unenforced contracts drift silently; prevention > detection >
archaeology. This memo extends the chain PAST detection. Between 11:17 and 14:01
today, four separate ticks independently rediscovered the same failure class:
a control existed on paper but had no runtime path to fire. The lesson is that
a control is a FOUR-LINK CHAIN, and failure at any link makes the control
indistinguishable from absence. Naming the links lets us audit a chain before
its deadline instead of after — and tomorrow's 12-23 falsification quintuple
is the first full-chain live test.

## The four links

- L1 PRODUCER PIN — the interface is declared where the data is born (prompt
  contract, schema pin). Failure mode: sector str/list drift, ARTEX vocab
  variants (memo #1's originals).
- L2 REACHABLE DETECTION — the gate exists, its code path can fire, and it
  has memory. Failure modes observed: (a) dead alarm — citation-format
  hardening step 3 (12-21 10:31) found the shipped DRIFT ALARM unreachable
  because classify_line emitted only known-set keys; the alarm code path
  could never execute. (b) stateless delta — lint-gate baseline overwritten
  every build including alarm builds (12-21 08:45): detection without memory
  absorbs slow drift. (c) registration gap — the 11:17 falsification-coverage
  audit found the dedup falsification lived in a memo only; the scanner
  required the literal phrase 'falsifiable prediction', so bare '## Falsifiable'
  headings escaped curation. A deadline that never reaches the ledger is L2-dead.
- L3 EXECUTOR — something scheduled actually runs the check. Failure mode:
  the 11:47 falsification-delivery-wiring tick found the registry carried
  deadlines but NO executor (grep 'falsif' jobs.json = 0; the build line was
  informational only). The 12-23 quintuple was "one command away" — for two
  hours nobody was scheduled to run it.
- L4 TIMING SCOPE — the executor runs when the check MEANS something. Failure
  mode: the 14:01 registry-deferral-timing-fix found the executor (just wired
  at 11:47) had no time scoping: a 03:00-07:15 CET tick would have executed
  the checks BEFORE the 07:30 digest — diffing against a corpus that had not
  grown yet (vacuous pass) and flipping entry status (burning the falsification
  window on a pre-digest artifact).

The 11:47 and 14:01 discoveries are the same chain found one link apart within
two hours. That proximity is the argument for the taxonomy: each link was
invisible until its own failure made it salient, yet all four were checkable
from the artifacts that already existed (jobs.json, the build log, the digest
schedule).

## Audit rule (the memo's deliverable)

For every scheduled control, answer three questions from existing artifacts:
WHO executes it (grep the job prompts for the step), WHEN (is the execution
window scoped to when the check is meaningful), and CAN it fire (is the code
path reachable and does it carry state). A 'yes' to all three is a live
control; any 'no' is absence with paperwork.

Applied to the registry today: all 15 pending/blocked entries now route
through the REGISTRY WATCH step wired into the autonomy-tick prompt (11:47),
with the deferral rule scoping execution to >=08:00 CET post-digest (14:01),
and registry-recheck.py the reachable detector (11:17 widening). The chain is
intact for all entries — which is exactly what tomorrow tests.

## Falsifiable check (due 2026-12-23, event-driven)

The five entries due 2026-12-23 (SECTOR-PIN, CONTRACT-PIN, DEDUP-RECOV,
FALSI-WIRE, SUPPLIER-FANOUT) must each be executed by the first tick at or
after 08:00 CET on 12-23, or carry a recorded deferral line. If any entry's
due date passes with neither execution nor deferral, L3/L4 failed again and
this memo gains a new evidence row; if all five execute in-window, the
four-link chain has survived its first full live test and the audit rule
becomes standing practice for new controls.

## Neuroscience anchor

Pavlovian extinction is contingency learning, not frequency learning: a
conditioned stimulus presented repeatedly WITHOUT the unconditioned
consequence does not merely fail to teach — it teaches the system the CS means
nothing (Rescorla 1968; Rescorla & Wagner 1972 model the contingency
explicitly: learning tracks the CS-US predictive relationship, not CS salience
or count). The pre-11:47 registry was a CS-without-US schedule: every recheck
printed "DUE 2026-12-23" with nothing attached, and a week of such printouts
would have trained the lab to treat due-dates as decoration. The designed-
silence memo (today ~06:05) is the same epistemology from the other side:
silence with a model is legible; a deadline without an executor is silence
dressed as data.

## Lab tie-in

- Feeds the 12-23 quintuple: the runbook (falsification-runbook-12-23, 12:58)
  and its dry-run (13:01) cover the CHECKS; this memo covers the CHAIN the
  checks ride on.
- The audit rule is generalizable to every future cron/promoted control: it is
  the delivery-side complement to memo #1's enforcement side.
- No data change; memo + series-index append only.
