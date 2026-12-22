# contract-source: machine-readable validator contract + drift gate

Date: 2026-12-22 09:2x CET | Project: prompt-validator-contract-audit step 4 (menu-e) | Tick

## Problem

Step 4 of prompt-validator-contract-audit (non-fatal build gate re-extracting
the prompt/validator matrix) was parked 09:02 on one blocker: it needed a
machine-readable contract source first. Without one, any gate comparing
prompt pins against the validator would have to re-parse validate-dataset.py
ad-hoc and could itself drift.

## Shipped

1. `bin/contract-extract.py` — extracts the validator-side contract DIRECTLY
   from validate-dataset.py via module import (constants REQUIRED, LIST_FIELDS,
   DATE_RE, CVE_RE cannot drift from the validator that enforces them).
   Rules embedded in check() logic (non-empty string fields, sources URL rule,
   (date,title) unique key, near-dup threshold) are encoded as named constants
   with source references. Producer-side pin registry (SECTOR-PIN,
   CONTRACT-PIN, due 2026-12-23) is included as a static section — the prompt
   side cannot be extracted; it lives in jobs.json Step-2b text.
2. Baseline `state/prompt-validator-contract.json` (atomic tmp+replace).
   Drift semantics per the gate-fp-audit reference-signal rule: hash change
   -> WARN DRIFT + baseline refreshed (reference signal advances with the
   asserted change; warn fires once, never churns on quiet ticks).
3. Wired non-fatal into build-archive.py (lint-gate pattern). Verified:
   - selftest 3-branch (SEEDED / ok / forced-DRIFT) + prompt_pins invariant: ok
   - live seed 1b0a27435c79; second run "ok (unchanged)"
   - build rc0, gate line prints "contract-extract: ok 1b0a27435c79"

## Contract (extracted 2026-12-22, sha 1b0a27435c79)

- required: date, category, title, actors, sector, countries, cve_ids, sources, summary
- list_fields: actors, sector, countries, cve_ids, sources
- date: ^\d{4}-\d{2}-\d{2}$ ; cve: ^CVE-\d{4}-\d+$
- unique key: (date, title) ; near-dup containment threshold 0.6 advisory

## What this unblocks

Step 4's full matrix gate (re-extract + alarm on new UNPINNED cells) can now
consume the contract source. Parked as residual step 4b — it additionally
needs a machine-readable record of which prompt fields are pinned, which is
exactly what the prompt_pins section starts to carry; completing it requires
deciding how prompt-side pins are persisted (schema-lint lane decision).

## Falsifiable

If validate-dataset.py changes without a prompt re-audit, the next build
prints WARN DRIFT; if the contract is unchanged, quiet ticks print only
"ok (unchanged)" — no churn (gate-fp-audit class covered by design).

## ADDENDUM 2026-12-22 09:3x CET — step 4b: matrix gate SHIPPED

The parked blocker ("needs prompt-pin persistence decision") dissolved on
inspection: the prompt side is not extractable as STRUCTURE but it IS
extractable as EVIDENCE. contract-extract.py now carries FIELD_EVIDENCE
(9 required fields -> verbatim Step-2b annotation substrings) +
RULE_EVIDENCE (append-only, empty-array convention, pre-append dup check)
and checks every contract cell against the LIVE prompt (jobs.json
f4e3df0aaee7) on every run:

- PINNED — evidence substring present in the live prompt.
- UNPINNED — contract field/rule with no prompt evidence (not in registry).
- REGISTRY-DRIFT — PROMPT_PINS claims a pin the live prompt lacks (the
  exact class the 08:03 sector fix addressed: registry/prompt divergence).

Build gate now prints "contract-matrix: ok 12/12 cells pinned" (non-fatal;
build-archive.py print-filter widened to pass contract-matrix: lines —
the filter itself was an interfaces-without-enforcement instance: a new
line class silently dropped by a startswith check).

Selftest extended 3->7 branches (matrix: live-all-pinned regression guard,
registry-drift via sector-pin strip, unpinned via countries-strip,
empty-prompt). All pass. Live verdict: 12/12 PINNED — every validator-
enforced cell has a verbatim prompt pin as of 09:3x.

Falsifiable (rides CONTRACT-PIN): at the 12-23 07:30 digest, if the prompt
lost any pin, the build prints REGISTRY-DRIFT/UNPINNED; validate DRIFT
vs baseline 16 remains the corpus-side check.