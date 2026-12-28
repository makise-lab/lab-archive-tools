# Registry-drift adjudication record - 2026-12-28

Project: registry-drift-reconciliation step 2 (memo#34 H34-1 residual).
Instrument: bin/registry-reconcile.py first run drift_total=68 (54 notebook-only / 9 variant pairs / 5 closure mismatches / 0 ghosts).

## Adjudication of the 54 notebook-only candidates (05:15-05:2x CET tick)

Method: subject-position lifecycle test (name in first 130 chars of the log 'what' field + lifecycle verb), then closure-vocab scan, state-name substring relation, and full-line context review for the flagged subset.

Result classes:
- 50 BY-DESIGN DROPOUTS: closed lifecycles (one-tick SHIPPED/CLOSED or pruned after closure) that were never in, or no longer in, state.json active_projects. Not drift requiring repair: active_projects is the working set of active multi-tick work; the notebook is the authoritative historical record (memo#34 H34-1 confirmed - registry drift runs notebook-ward, state.json is the lossy mirror).
- 1 SUBSTEP FALSE POSITIVE: contract-source = prompt-validator-contract-audit step4a (parent CLOSED 2026-12-22 09:32). The instrument's subject-position test is too loose for substep labels; LEAD_RE keyword anchoring already filters the worst noise class.
- 1 NAME COLLISION: trio-executor (shipped 12-24, follow-up to trio-executor-rehearsal) vs trio-executor-rehearsal-0101 (state.json) - substring relation is coincidental; two distinct closed lifecycles, both legitimate.
- 2 VOCAB-ARTIFACT 'OPEN' FLAGS (both already adjudicated by memo#34 step 3):
  - notebook-append-journal: 'SHIPPED (one-tick, backlog #47)' - one-tick closure without the literal CLOSED token.
  - supplier-fanout-132: step2 'lane complete pending user' (2026-12-25 08:18) - pending-user block, consistent with memo#34's 2 genuinely-open adjudication.

## Verdict

0 tool-name false positives among the 54 candidates (the feared wind-structure-check / cron-ref-check class did not materialize - those were one-tick SHIPPED projects whose names happen to match their bin tools). 0 repairs required to state.json: the 54 absences are by-design. Drift DOCUMENTED, not repaired - this satisfies the DoD 'repaired or documented' branch.

Falsification hook (from project DoD): any future notebook lifecycle shipped WITHOUT a state.json entry while ACTIVE (multi-tick, not yet closed) = instrument blind spot. The 3 open-flag names above are the test cases; both are blocked/pending, not active-seeded-and-forgotten.

Instrument improvement note (parked, not executed): registry-reconcile.py subject test could exclude substep labels by requiring the lifecycle verb to be the FIRST token after the name (SHIPPED/CLOSED/SEEDED), which would have auto-classified contract-source.

Per-name detail: see adjudication_v2 dump below (scratch copy; summary classes authoritative).
