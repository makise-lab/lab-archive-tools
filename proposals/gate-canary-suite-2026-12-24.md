# gate-canary-suite — 2026-12-24 15:01 CET (tick 15:00)

**Goal:** one command proving the build-wired gate cascade can still ALARM,
not merely that its labels are still printed.

**Why:** gate-existence-check.py (14:31, gate-coverage-map step 2) verifies
label PRESENCE in build logs. The 12:17 state-surface-contract-repair found
three gates degrading simultaneously behind non-fatal try/except — a gate
can keep printing its label while its alarm path goes deaf (returns OK on
garbage). Presence != efficacy. This project closes that layer.

**Step 1 (SHIPPED this tick): hook inventory.** All 21 build-wired labels
mapped to machinery (scan of bin/*.py add_argument/sys.argv/environ):
- 4 selftest/fixture carriers: notebook-lint-selftest.py (--fixtures, 23
  cases), projects-staleness.py (--selftest), contract-extract.py
  (--selftest), contract-matrix-gate.py (--selftest)
- targetable via path args: state-lint (--state), notebook-lint (--notebook),
  digest-format-gate (--file/--dir), gate-existence-check (--log),
  validate-dataset/vocab-drift/schema-lint/citation-index/mirror-freshness/
  kev-cadence/decisions-drift/site-link-check/dedup-probe/brief-numbers-check
  (argv present — per-gate verification of arg semantics is step 3 work)
- hardcoded inputs, NO-HOOK: cron-ref-check, backlog-audit, deploy-sync,
  dataset-integrity (partially), citation-format label source
Alarm semantics empirically verified before wiring drills: state-lint on
broken state rc=3; notebook-lint extra-pipe fixture count=1; digest-format-gate
garbage rc=3; gate-existence-check stripped log rc=1.

**Step 2 (SHIPPED this tick): bin/gate-canary.py.** 8 drills over 6 labels
(4 selftest rc0 + 4 fixture alarms), expectations declared per drill
(rc0 / rc-nonzero / detect:<json-key>). Live run: 8/8 CANARY-OK, rc0.
15 labels reported NO-HOOK (recorded, not failed).

**Falsification (step 2 control):** deaf-state-lint.py (label-printing copy
forced to exit 0) drilled through the same rc-nonzero expectation -> drill
FAILS as designed. A gate whose alarm path dies shows as CANARY-FAIL.

**Step 3 (next):** add target/selftest hooks to the NO-HOOK class
(cron-ref-check, backlog-audit, deploy-sync first — cheapest), extend
canary coverage, then wire `gate-canary.py` non-fatal into
build-archive.py (or keep on-demand; decision recorded in step 3 memo).

**Definition of done:** canary covers >= 12 of 21 labels; NO-HOOK class
reduced to genuine no-argument-by-design gates; wiring decision recorded;
memo + mirror + log.

**Standing rule:** canary drills must never write to persistent paths —
fixtures live in scratch/tempfile only.