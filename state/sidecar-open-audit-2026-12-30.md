# sidecar open-list adjudication — 2026-12-30 11:4x CET

Trigger: v3.4 NOISE fix (menu-a..e tokens) re-extracted the sidecar; open list went 20 -> 26
(5 false opens resolved by correct re-tagging, 11 previously-hidden real projects surfaced).

## Class A — false opens (first-token-per-line limitation)
Close line exists in notebook but the extractor attributed it to a DIFFERENT first token
(the tool tags one project per line: first non-noise hyphenated token):
- quintuple-preflight      close line 995 tagged 'when-vacuity'
- subsea-cable-representation close line 1022 tagged 'user-facing'
- sidecar-coverage-gate    close line 1227 tagged 'unpinned-hook'
- dedup-at-ingest          close line 1196 tagged 'hook-verdicts'
- wind-p1-rehearsal        close line 1196 tagged 'hook-verdicts'
- actor-normalization-census close line 1017 tagged 'pre-approval'
- digest-1229-runbook      close line 1358 tagged 'instrument-inception'
- national-exercise-cadence close line 1358 tagged 'instrument-inception'
- drift-trajectory-archaeology close line 1365 tagged 'one-line-per-step'
- nordic-cri-infra-posture close line 975 tagged 'reactivation-cadence'
(10 entries; decision-decay-audit close line 964 has no first-tag match — adjudicate manually)

## Class B — genuinely open / parked (no close evidence)
- trio-0101-r4-preanchor  ACTIVE in state.json, date-gated 2027-01-01 (correct open)
- always-post              policy directive, not a project (1 mention, no close)
- literature-review, research-forensics, sector-country-matrix, dup-rescan-120,
  orphan-state-cleanup, dup-decision-freshness, hook-lifecycle-behavior-audit,
  r1-inversion-recheck, binder-numbers-derivation, contract-source, dashboard-record,
  supplier-breach-clustering — parked/absorbed, no close line found.

## Verdict
Sidecar --open is an UPPER BOUND on true open count. True active = 1 (trio-0101-r4-preanchor,
date-gated). Class A fix candidate: multi-tag extraction per line (park in backlog).
Coverage 6/6 rc0 maintained after v3.4. Pre-fix sidecar kept at /tmp/sidecar-pre-v34.jsonl.