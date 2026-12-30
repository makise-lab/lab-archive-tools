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
## ADDENDUM — v3.5 Class A fix SHIPPED 2026-12-30 12:1x CET (sidecar-open-audit step-3)

Fix: bin/notebook-lifecycle.py v3.5 - events now carry a 'mentions' list (all
non-noise project tags on the line besides the primary); pair_projects credits
CLOSED events to primary AND mentioned tags. SEEDED deliberately stays
primary-only: experiment crediting seeded-by-mentions flooded the open list to
452 (the word 'seeded' occurs in meta-lines like 'seed from menu'), so the
asymmetric rule is the validated one.

Result: --open 26 -> 14. Resolved via mentions: quintuple-preflight,
subsea-cable-representation, sidecar-coverage-gate, dedup-at-ingest,
wind-p1-rehearsal, actor-normalization-census, digest-1229-runbook (7/10).
Residual open = 12 Class-B parked + 2 NEW residual classes (not Class A):
- national-exercise-cadence: close line L1358 token is 'project;national-exercise-cadence'
  (semicolon-joined, PROJ_RE fails) - punctuation-join class.
- drift-trajectory-archaeology: close line L1365 says 'FINAL / DoD MET', no
  'closed' token - close-phrasing-variant class (same family as v2 fixes).
Side effect (documented): trio-0101-r4-preanchor now false-CLOSED - the audit
line 1454 that discusses it as ACTIVE also contains 'CLOSED' (ci-core), so
mention-credit closed it. state.json remains authoritative for true-active.
Paired projects 84 -> 153; actor-vocab-drift duration extends to 8d via
mention-credit on later lines (last-close semantics, documented).
Gates: coverage 6/6 rc0, error paths rc2 x2 (--closed-since bad-date; missing
sidecar), --open rc0 14 entries, extract rc0 1228 events 0 no-project.
VERDICT: sidecar-open-audit DoD MET - audit recorded, Class A fix shipped and
verified, mirror synced, CLOSED.

## ADDENDUM (2026-12-30 13:1x CET) — residual classes CLOSED (v3.6)

Both residual classes from the 12:02 adjudication fixed in bin/notebook-lifecycle.py v3.6:

1. Punctuation-join class (L1358): project_tags now splits tokens on
   whitespace AND semicolons. 'project;national-exercise-cadence' yields
   'national-exercise-cadence' ('project' fails PROJ_RE, no hyphen).
   Corpus-wide scan: exactly 1 line carries a semicolon-joined lowercase
   token -> scope-bounded, no collateral.
2. Close-phrasing-variant class (L1365): new CLOSED_VARIANT_RE = FINAL +
   DoD MET must CO-OCCUR on the same line (case-insensitive). Corpus-wide
   scan: lines matching (FINAL & DoD MET, no 'closed') = exactly 1 (L1365).
   'DoD MET' alone rejected as rule basis: L1182 energy-data-fallback
   mentions it mid-step-3 without closing.

Verification: --extract rc0 (1235 events, 0 no-project); --coverage 6/6
rc0; --open 14->12 (both residuals paired, verified at source lines
L1358/L1365 via --closed-since); error paths rc2 x2 (bad date, bad mode);
--duration-stats rc0. Open-12 set == audit's Class-B parked set exactly.
Documented side effects unchanged: trio-0101-r4-preanchor false-close
(state.json authoritative); 428 unparsed continuation lines (known limit).
