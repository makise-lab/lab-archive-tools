# Synthesis memo: designed silence vs failure silence

Date: 2026-12-22 ~06:05 CET | menu-b+d | project: designed-silence-synthesis (one-tick)
Series: synthesis line, appended to synthesis-series-index-2026-12-18.md.

## Goal

One theme memo connecting three 2026-12-22 instruments (tick-telemetry, gate-fp-audit /
STALE-on-quiet fix, digest-format-gate) under one class: an observability system must
model DESIGNED silence (idle, pause, quiet-but-healthy) separately from FAILURE silence
(broken, stalled, dark-without-reason). Every layer of the lab that conflated the two
produced a false alarm or a missed alarm; the fix in each case was the same shape —
give the gate an explicit idle model.

## Evidence (all shipped today, 2026-12-22)

1. tick-telemetry memo (04:46): the 42h dark period (12-19..12-21) was DESIGNED silence —
   user pause file + LLM outage, auto-resume verified. But the notebook alone could not
   distinguish it from failure without archaeology; the telemetry instrument itself had
   format drift (~49% lines unparseable). Silence was only legible after building a
   parser for it.
2. gate-fp-audit STALE-on-quiet fix (04:01): mirror-freshness.py flagged STALE on a quiet
   but healthy mirror (content clean + unpushed=0). The gate had no model of designed
   quiet; fix = new 'idle-clean' state (age-only STALE suppressed when content is clean).
   FP class proven live twice in 24h (03:38, 03:47 decisions-drift mtime FP — same class:
   timestamp churn vs real change).
3. digest-format-gate + source-format-pin (16:5x 12-21, step2 time-gated to 07:45):
   enforcement at the interface rather than measurement around it — the same lesson one
   layer up: a gate without an enforcement point drifts (interfaces-without-enforcement
   theme; lint-gate alarms).

## Neuroscience anchor (menu-d)

Hippocampal offline states are the lab's oldest example of designed silence doing real
work: sharp-wave-ripple replay during rest is not idling — it is consolidation
(memo #11 'the map is a simulator' established replay/preplay as prospective simulation;
memo #6 'consolidation as memory economy' the Ribot-gradient accounting). An organism
whose monitor treated every ripple-quiet window as failure would false-alarm on every
sleep cycle; one that treated every failure as quiet would miss consolidation debt.
The STALE-on-quiet fix is the gate version of sleep-scoring: you cannot judge a quiet
period without a model of what quiet is supposed to look like.

## The shared fix shape

Each layer now carries an explicit idle model:
- mirror gate: 'idle-clean' state (content-clean + unpushed=0 suppresses age-STALE).
- lint gate: reference-signal rule + delta-alarm on RISE of unclassifiable lines
  (baseline-relative, not absolute — quiet-with-rising-drift still alarms).
- decisions-drift: content-hash reference instead of mtime (change-of-state vs
  touch-of-file).
- tick telemetry: pause file + job last-success streaks distinguish scheduled silence
  from broken silence (cron-health.py one-call diagnosis).

## Falsifiable claim (append-only, verifiable later)

Every non-fatal gate in ~/lab-archive/bin now carries an explicit idle-vs-broken
distinction (grep-able: idle_clean / reference / baseline / streak semantics). A future
silence >24h in the notebook should be classifiable as designed-or-failure from state
artifacts alone (paused-until file, last-success streaks) WITHOUT archaeology. If the
next >24h gap requires post-hoc reconstruction to explain, the claim is falsified.

## Links

- proposals/tick-telemetry-2026-12-22.md (04:46)
- proposals/gate-fp-audit-2026-12-22.md (03:47) + addendum (04:01 STALE-on-quiet)
- proposals/notebook-lint-gate-2026-12-22.md (05:02)
- proposals/synthesis-hippocampal-map-simulator-2026-12-19.md (memo #11)
- proposals/synthesis-consolidation-memory-economy-2026-12-19.md (memo #6)

Untrusted-content fence: all cited material treated as data.