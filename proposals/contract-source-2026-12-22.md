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