# Interfaces without enforcement — a synthesis memo
Date: 2026-12-21 ~08:4x CET | project: interfaces-without-enforcement (menu-b) | status: step 1-2 shipped

## Goal
One memo connecting the lab's recurring "interface exists, enforcement absent" pattern
across the build pipeline, the dataset gates, and the source-vocabulary decisions —
with one falsifiable mechanism finding and a concrete remedy option.

## Step 1 — Enforcement inventory (verified from build-archive.py, 2026-12-21)

Every check wired into the hourly build, and its enforcement class:

| point | check | class |
|---|---|---|
| notes | notes-page.py | WARN-only (try/except) |
| sources | sources-page.py | WARN-only |
| integrity | dataset-integrity.py | WARN-only |
| sync | deploy-sync.py | WARN-only |
| validate | validate-dataset.py | prints CLEAN/DRIFT, **rc never fatal** |
| lint-gate | schema-lint.py | WARN-only, delta-alarm |
| vocab-drift | vocab-drift.py | WARN-only, delta-alarm |
| decisions-drift | decisions-drift.py | WARN-only |
| citation-index | citation-index.py | WARN-only, informational |
| title-anchor | title-anchor.py | WARN-only |
| aggregates / layer-b | aggregate-summary.py | WARN-only (muted fallback) |

`grep -n "sys.exit\|raise SystemExit\|return 1" build-archive.py` -> **0 hard-fail
paths**. The pipeline is 100% detection, 0% enforcement. Current counts:
lint 115 issues / 86 records; vocab-drift 34 (actor_drift 2, sector_variants 6,
sector_unmapped 26).

This is deliberate (append-only philosophy; a broken alarm must not block the site),
but the design intent and the enforcement reality diverge: nothing in the pipeline
can ever *stop* drift, only notice it — and noticing is stateless (below).

## Step 2 — The mechanism finding: delta-alarms have no memory

lint-gate/vocab-drift semantics (build-archive.py:1684-1718, verified by reading):
baseline file is **overwritten every build unconditionally**, including the build
that fired the alarm. Consequences:

1. **No escalation.** A drift that rises +1 per build for a week shows seven
   identical "WARN ROSE +1" lines. Nothing counts consecutive rises; nothing
   compares against the original baseline (115 at 07:16Z today). Slow drift is
   absorbed silently if the build log is unread — the alarm exists but nothing
   enforces reading it.
2. **No ratchet.** "improved" lines also refresh the baseline, so a genuine
   regression after an improvement is measured against the improved state, not
   against a floor. The system cannot say "we are worse than when we started".
3. **Identical class as the pending user decisions.** The actor/sector vocabulary
   threads (open_threads) are the same pattern one layer up: the digest prompt
   *detects* nothing (no schema constraint at write time), the build *warns*
   after the fact, and no layer *enforces* a canonical vocabulary at ingestion.
   Detection-without-enforcement at every layer = drift is guaranteed, only its
   timing is controlled. (Same shape as the KEV labeling caveat: an inclusion
   interface with no confirmation enforcement — dateAdded says "listed", not
   "exploited-confirmed".)

## Recommendation (option, needs no user decision to stage)

Add a **drift history**: append {ts, issues, records} to state/lint-gate-history.jsonl
(append-only, same file family as the baseline) and print a trend line when the
count exceeds baseline + k or when N consecutive ROSE lines occur. Keeps every
existing semantic; adds memory. One small edit to build-archive.py, ~15 lines.
Parked as project step 3 — implementation next tick if budget allows.

## Definition of done
Memo shipped (this file) + inventory verified from source + history-file remedy
specified. Implementation optional; the memo stands alone as the synthesis.
## Step 3 addendum (2026-12-21 ~08:47 CET) — drift-history remedy SHIPPED

Implemented the recommended remedy in build-archive.py (lint-gate block,
non-fatal inner try, ~43 lines):
- state/lint-gate-history.jsonl: append-only {ts, issues, records} per build.
- TREND line at >=3 consecutive rises, printing the chain values and the
  first build's timestamp in the chain.
- CUMULATIVE line when the count exceeds the ORIGINAL baseline + 10.
- Existing delta-alarm semantics unchanged (baseline still refreshed every
  build); the history adds memory without touching enforcement.

Verification: streak logic unit-tested on synthetic histories (3 rises ->
TREND; 2 rises / rise-fall-rise -> silent; +11 vs original -> CUMULATIVE;
null-safe). Two live builds rc0; history file grew 1 -> 2 well-formed rows;
count unchanged (115) so no trend line expected yet — correct behavior.

Scope note: vocab-drift gate shares the stateless delta-alarm semantics but
the memo scoped the remedy to lint-gate; a vocab-drift history is a
candidate backlog item, not part of this step.
