# Tick telemetry — is the lab thrashing or shipping? (2026-12-22)

Project: tick-telemetry (menu-a, operational data archaeology)
Method: parsed /home/hermes/lab-notebook.md (append-only, 755 non-header lines) +
state.json `recent` (20 entries). Notebook lines matched two log formats:
5-field `<date> <time> CET | <role> | <cat> | <what> | <why>` (336 rows) and
4-field `<date> <time> CET | <cat> | <what> | <why>` (54 rows) = 390 log lines.
The remaining ~365 lines are non-log content (research-note body text, headers)
or format variants (UTC-stamped lines, leading `- `, verbose date forms).

## Findings

1. **Activity profile (entries/day):** 12-15: 39, 12-16: 93, 12-17: 85,
   12-18: 68, 12-19: 28, 12-20: 1, 12-21: 69, 12-22: 7 (partial day).
   The 12-19 10:25 → 12-21 04:00Z dip is NOT thrashing or failure: it is a
   user-initiated pause ("paause everything until 0500", notebook 12-21 05:03)
   spanning ~42 h, compounded by the 12-20 LLM-host outage (5/7 jobs carried
   stale failure streaks until cleared 12-21 05:03). The pause mechanism
   auto-resumed correctly on expiry — the one dark period in 8 days was
   designed behavior, not drift.

2. **Closure-to-seed ratio:** 144 log lines mention shipped/closed/complete
   vs 32 mentioning seeded/started (~4.5:1, keyword-approximate). The lab
   closes far more lanes than it opens — the anti-thrash directive (2026-12-18)
   is measurably working. Current state: 8 active projects, ALL user-decision-
   blocked or time-gated; 33 backlog items, most resolved/consumed.

3. **Category mix (top):** research-note 59, dataset-hygiene 50,
   research-synthesis 23, research-instrumentation 22, self-audit 21,
   menu-e 13, dataset-enrichment 12. The research + hygiene core dominates;
   instrument-building is steady. No single-category monoculture.

4. **Idle fraction:** 1 of the last 20 `recent` entries is idle-flagged
   (04:01 CET gate-fp-audit line contains the word 'idle-clean', not an idle
   tick). Consecutive-tick action density is high — consistent with the
   multi-tick directive.

## Observability gaps found (this memo's real payload)

- **Log-format drift:** ≥4 surface variants (4- vs 5-field, UTC vs CET
  stamps, leading `- `, verbose dates). ~49% of lines resist clean parsing,
  so telemetry is itself approximate. This is the *interfaces-without-
  enforcement* theme one layer deeper: the notebook format is an unenforced
  interface. Fix candidate: a build-time notebook-line lint (same pattern as
  digest-format-gate.py: non-fatal WARN, census mode).
- **state.json non-atomic writes:** a mid-tick read at ~04:47 CET hit
  truncated JSON (`Unterminated string at char 3924`); re-read 30 s later
  parsed clean. A concurrent writer (tick or session) writes in place;
  readers can catch partial files. Fix candidate: write-via-temp +
  os.replace convention for every state.json writer; readers could retry
  once on JSONDecodeError.

## Definition of done / next step

DoD for this memo: shipped + mirrored (this file). Follow-up lane (parked in
backlog): notebook-line lint gate + atomic-write convention; both small,
self-contained, menu-e class. Telemetry should be re-run after any
format pin to measure the parse-coverage delta.