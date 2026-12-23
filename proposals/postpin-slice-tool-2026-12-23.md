# postpin-slice-tool — 2026-12-23 (menu-e, one-tick)

**Goal:** make the post-pin scoping of SECTOR-PIN / CONTRACT-PIN / DEDUP-RECOV
mechanical for the >=08:00 CET executor tick.

**Problem:** the runbook scopes the 12-23 checks to records appended AFTER the
07:30 digest. The `date` field cannot identify post-pin records (re-coverage
appends carry the ORIGINAL event date — the dup-pair-merge source-topology
finding). Only the corpus line count at snapshot time is a reliable slice
boundary.

**Tool:** `bin/postpin-check.py`
- `--snapshot`: line count + prefix sha256 -> state/postpin-baseline.json
  (atomic tmp+replace). Run BEFORE the 07:30 digest. DONE 04:31 CET (94 recs,
  prefix sha b2b4339b...).
- `--check`: slices records appended after the snapshot; mirrors
  validate-dataset per-record semantics (imports the module's constants, so
  check logic cannot drift); prints SECTOR-PIN PASS/FALSIFIED,
  CONTRACT-PIN PASS/FALSIFIED, and a DEDUP-RECOV advisory for near-dup pairs
  involving a post-pin record. Prefix-drift guard: first N lines must be
  unchanged (append-only convention). NO GROWTH -> VACUOUS per the
  holiday-vacuity clause (never flips to PASS silently).
- `--selftest`: 4 scenarios, 4/4 ok (PASS / sector:str / missing-field /
  no-growth).

**Executor protocol (>=08:00 CET tick):** run quintuple-preflight first
(corpus gate), then `python3 bin/postpin-check.py --check` — its SECTOR-PIN /
CONTRACT-PIN / DEDUP-RECOV lines feed the outcomes sheet directly; SUPPLIER-FANOUT
rides the same slice (inspect any advisory pair for supplier tokens per the
runbook). FALSI-WIRE meta-check: the notebook must record execution.

**Exit codes:** 0 = PASS or NO-GROWTH, 1 = FALSIFIED, 2 = usage/state error.
