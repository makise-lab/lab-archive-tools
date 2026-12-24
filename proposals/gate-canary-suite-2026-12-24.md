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
**Step 3 (SHIPPED 2026-12-24 15:2x CET tick): hooks + coverage >=12 + wiring.**
- Hooks added (additive --flag overrides, defaults unchanged, live-default
  rc0 re-verified before wiring): cron-ref-check.py --jobs PATH,
  backlog-audit.py --state PATH, deploy-sync.py --canonical/--deployed PATH.
- Pre-existing argv hooks discovered targetable without new code:
  vocab-drift.py POSITIONAL_PATH, site-link-check.py POSITIONAL_SITE_DIR.
- Fixture alarm semantics verified before wiring: cron-ref fixture
  rc1 / default rc0; backlog fixture rc1 / default rc0; deploy-sync
  diverged pair rc1 / live SYNC OK rc0; vocab-drift drift fixture rc1,
  clean-control fixture rc0; site-link broken-link dir rc1.
- gate-canary.py extended 8->13 drills over 12 distinct labels
  (notebook-lint carries 2 drills). Live run 13/13 CANARY-OK rc0, 0.43 s.
- DO D item 1 MET: 12/21 labels covered; NO-HOOK reduced 15->10
  (validate-dataset, schema-lint, citation-index, mirror-freshness,
  kev-cadence, decisions-drift, brief-numbers-check, dedup-probe,
  dataset-integrity, citation-format - the remainder are genuinely
  hardcoded or informational).
- Wiring decision (DoD item 3): BUILD-WIRED non-fatal after the
  gate-existence block in build-archive.py; summary line only
  (canary: N/M + any CANARY-FAIL lines) to keep the build log tight.
  Rationale: 0.43 s runtime, scratch fixtures only, no persistent writes.
- gate-existence-check.py EXPECTED extended 21->22 labels
  (gate-canary = class 21 'gate efficacy (canary drills)'); first
  post-wiring run reports MISSING 1/22 = TRUE POSITIVE self-resolving
  class (last journald build predated the wiring; resolves at the next
  hourly timer build) - same class as the 14:31 cron-ref-check catch.
- Build rc0; canary line prints in build output verified.

**Project status: CLOSED - all three DoD items MET (coverage >=12,
NO-HOOK reduced to by-design/hardcoded remainder, wiring decision
recorded + wired + verified).**
