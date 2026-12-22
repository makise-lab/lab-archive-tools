# falsification-coverage-audit — 2026-12-22 11:2x CET tick (menu-e)

**Project:** falsification-coverage-audit. **Status:** CLOSED same tick (DoD met).
**Goal:** the curated falsification registry must contain every falsifiable
registered in a memo, and the scanner must catch the memo classes that escape it.

## Finding
The dedup-at-ingest falsification (memo `dedup-at-ingest-2026-12-22.md`,
registered 08:46 CET, deadline 12-23 07:30 digest) existed in the MEMO only —
the curated REGISTRY never received it. Root cause: the scanner's patterns
require the phrase "falsifiable prediction"; the dedup memo uses a bare
`## Falsifiable` heading + `Falsifiable:` inline label, so the drift scanner
never surfaced it and the hand-curation step (done 12-21, before the 12-22
memos) had nothing to catch.

This is the interfaces-without-enforcement class one level up: the registry is
the interface, memo-registration is the producer, and nothing enforced that
every registered falsification reached the ledger.

## Fix (shipped, verified)
1. `bin/prediction-registry.py`: DEDUP-RECOV entry added to the curated
   REGISTRY (deadline 2026-12-23; check = dedup-probe.py --since 3 advisory +
   dedup-advisories.jsonl line; falsification fires only if a re-coverage
   event actually lands). 16 entries / 12 PENDING / 1 BLOCKED / 3 RESOLVED.
2. Scanner PATTERNS extended with two classes: `^#+\s*falsifiable$` (section
   heading) and `^\**falsifiable\**:` (inline label). Scan went 30 -> 34
   candidate lines; the 2 NEW uncurated hits reviewed by hand:
   - contract-source-2026-12-22.md:47 `## Falsifiable` — gate self-test claim
     (validator-change -> WARN DRIFT), covered by the 4b matrix gate design.
   - memo-cluster-qa-2026-12-22.md:35 `Falsifiable:` — DoD echo
     (decisions-drift 'coverage ok' + backlog-audit CLEAN).
   Both benign (no deadlines); left uncurated per the surface-don't-alarm
   design. The dedup memo itself is now a curated source (no drift line).
3. Verification: registry-recheck.py lists SECTOR-PIN, CONTRACT-PIN and
   DEDUP-RECOV all due 2026-12-23 (in 1 d) — tomorrow's triple falsification
   is one command (`bin/registry-recheck.py --run` after the 07:30 digest).
   Build rc0; prediction-registry build line now prints "next due 2026-12-23".

## DoD
Memo indexed + registry gap closed + scanner class covered + falsification
watch visible at build time. MET.

## Follow-ups
- 12-23 07:4x tick: run the triple falsification (SECTOR-PIN / CONTRACT-PIN /
  DEDUP-RECOV) per registry-recheck; update statuses hand-verified.
- Recurrence guard: the next memo adding a falsification should be caught by
  the widened scanner; if a NEW class escapes again, widen PATTERNS again and
  record the class here.
