# Holiday-vacuity-audit — zero-growth vacuity in the 12-23 quintuple

Date: 2026-12-23 04:1x CET | Lane: menu-e/f | Status: SHIPPED (one-tick)
Companion to: falsification-runbook-12-23-2026-12-22.md (vacuity addendum appended there).

## The gap

The deferral rule (12-22 14:01, registry-deferral-timing-fix) fixed TIMING vacuity:
pre-digest ticks executing the 5 due entries against a corpus that had not grown yet.
corpus-gate.py (12-22 15:47) then closed the digest-delay hole. A second, ORTHOGONAL
vacuity class remains:

corpus-gate branch (b) opens the gate when the digest job completed ON the target
date, with reason "quiet day: baseline holds ... a meaningful pass condition"
(corpus-gate.py docstring lines 16-17; reason string line 113). The runbook PASS
criteria require NO SAMPLE ("findings for records appended AFTER 12-23 07:30 = 0",
runbook lines 41-42). On a day where the digest completes but appends ZERO records:

- n_postpin = 0, so "0 findings" is trivially true;
- the executor would flip SECTOR-PIN / CONTRACT-PIN to RESOLVED — but the pin claim
  ("future appends arrive correctly typed") was never exercised. n=0 is UNTESTED,
  not CONFIRMED;
- DEDUP-RECOV / SUPPLIER-FANOUT: no new append -> no event to judge; same
  flip-without-evidence problem.

This is memo #14's anti-vacuous-reactivation principle (synthesis-reactivation-
persistence-2026-12-22.md) applied to SAMPLE SIZE: the deferral rule gated WHEN to
reactivate; this gates whether the reactivation had anything to reactivate against.

## Evidence

- Cadence: corpus appends on every observed day 12-14..12-21, declining toward
  weekends (Mon 8, Tue 13, Wed 9, Thu 23, Fri 20, Sat 5, Sun 3, Mon 8). A zero-append
  day is rare but structurally possible; the Christmas window (12-23..12-26) is the
  highest-risk period for Swedish-source news flow.
- RECURRENCE: KEV-DEC, FRR-RERUN and SC-CONC are all due 2027-01-01 — New Year's Day,
  the quietest day of the year for security news. Whatever guard is not wired now
  will be needed again on 01-01.
- PRECEDENT: FALSI-WIRE already accepts "deferred-with-rationale" as a legitimate
  recorded outcome — registry philosophy supports VACUOUS as a first-class outcome
  rather than forcing a verdict.

## Fix (shipped this tick)

1. RUNBOOK ADDENDUM — VACUOUS-NO-GROWTH outcome class. After GATE-OPEN the executor
   reads corpus-gate's postpin_recs (= recs - baseline 94). If postpin_recs == 0
   (vacuous_risk=true): record "VACUOUS (n=0 post-pin samples; digest ran, no
   appends)" for the corpus-scoped entries, do NOT flip to RESOLVED, leave PENDING
   with a deferral note, re-execute on the first day with postpin_recs >= 1.
   FALSI-WIRE is unaffected (a VACUOUS record satisfies its "resolved or
   deferred-with-rationale" criterion).
2. corpus-gate.py — adds postpin_recs + vacuous_risk fields to output (text and
   JSON); verdict/rc semantics unchanged (GATE-OPEN 0 / GATE-CLOSED 1 / error 2),
   so quintuple-preflight.py and the runbook executor one-liner stay compatible.
   --baseline-recs (default 94) tracks the baseline snapshot's record count.

## Definition of done

- [x] Residual gap documented with tool-line evidence
- [x] Runbook addendum wired (VACUOUS-NO-GROWTH class)
- [x] corpus-gate reports vacuous risk; live + simulated quiet-day verification
- [x] Notebook line + mirror sync

## What would revise this memo

- User rules that a quiet-day PASS is sufficient evidence for RESOLVED (weaker
  evidentiary standard) -> retract the no-flip rule.
- Baseline re-snapshot -> --baseline-recs must track the new record count.