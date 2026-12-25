# hook-registry-census — falsification-hook inventory, status index, and verdict coverage

**Date:** 2026-12-25 · **Project tag:** hook-registry-census · **Status:** step 3 shipped

## Goal

Make the lab's falsification hooks queryable. Every hook pinned in a memo should
have a status in a machine-readable index, so a tick can answer "which
falsification hooks are still live?" in one command — instead of re-reading
memos or re-deriving conditions by hand.

## Step plan and completion state

1. **Step 1 — extraction** (shipped 2026-12-25 ~15:1x CET): `bin/hook-inventory.py`
   scans `proposals/*.md` for hook-bearing lines -> `state/hook-inventory.json`.
   Result: 36 extracted items across 20 memos. Surface-layer precision is poor
   (36/36 flagged CANDIDATE at the text level) — the extractor grabs prose
   fragments, headings, and index lines alongside real hooks.
2. **Step 2 — surface cross-check + condition-level adjudication of 8 hooks**
   (shipped ~15:3x CET): `bin/hook-status.py` cross-references the inventory
   against notebook/build evidence; 8 hooks adjudicated by hand at the
   condition level (FIRED / FIRED-PARTIAL / FIRED-ADJACENT / NOT-FIRED /
   PENDING / PENDING-UNPINNED / EXTRACTION-FP).
3. **Step 3 — full condition-level verdict table + build gate** (this memo,
   2026-12-25 ~15:5x CET): `bin/hook-verdicts.py` carries the AUTHORITATIVE
   curated verdict table for all 36 items (same convention as
   prediction-registry.py: the curated table wins, the tool joins and checks
   coverage). Output: `state/hook-verdicts.json`.

## Step-3 results (2026-12-25 15:5x CET)

Coverage: **36/36, zero drift** (no inventory item without a verdict, no orphan
verdict). Status counts:

| status | n | meaning |
|---|---|---|
| FIRED | 3 | condition observed; resolved |
| FIRED-PARTIAL | 2 | multi-hook section; >=1 sub-hook fired |
| FIRED-ADJACENT | 1 | adjacent (not exact) form observed |
| NOT-FIRED | 1 | checked, condition did not occur |
| PENDING | 13 | condition not yet observed; LIVE |
| PENDING-UNPINNED | 1 | hook precondition never satisfied; LIVE (blocked) |
| SUPERSEDED | 1 | preliminary form replaced by final |
| EXTRACTION-FP | 14 | not a self-contained hook (fragment/heading/index/DoD ref) |

**14 hooks are live** (awaiting a falsification event); 7 resolved
(FIRED*/NOT-FIRED); 15 inert (FP/superseded/unpinned-blocked).

Notable live hooks: `consolidation-synthesis:126` (CONSOL-CHAIN, event-driven,
registered in prediction-registry), `default-credential-longtail:83` (corpus
check: 0 qualifying records in 132 — lane closed), `gate-coverage-map:127`
(project-level completeness — the 12-25 self-reference and baseline-clobber
classes are NOT cleanly mapped; formal adjudication pending),
`synthesis-presence-efficacy-ladder:68` (awaiting the 9th, opposite-direction
instance).

## Build-gate decision

**Wired, non-fatal.** `build-archive.py` now runs `hook-verdicts.py` after the
kev-cadence line and records the result in the alarm ledger
(`gate: hook-verdicts`). Verified live 2026-12-25 14:48 UTC build:
`{"cls": "OK", "gate": "hook-verdicts", "msg": "LIVE hooks ... 14"}`.
Drift (rc=1: a new memo hook without a verdict, or an orphan verdict) raises a
ledger WARN, never a build failure. Rationale: the verdict table changes only
when memos change (rare, deliberate events), so a per-build STATUS line would
be noise; the drift alarm is the load-bearing signal — it catches the exact
failure mode this project exists to prevent (a pinned hook silently leaving
the index).

## Extraction-coverage finding (for step 1 hardening, backlog)

Two memos pin their hooks as NUMBERED LISTS under a heading
(`notebook-append-journal:27`, `trio-preflight-0101:57`); the extractor
captured only the heading line, collapsing 3+2 real hooks into 2 items. The
verdict table marks these EXTRACTION-FP with the sub-hooks described in the
note. Hardening hook-inventory.py to walk numbered lists under hook headings
is the natural step-4 candidate (parked in idea_backlog).

## Definition of done — met

- Every extracted hook has a status in a queryable index (`state/hook-verdicts.json`).
- One command answers "which falsification hooks are still live?":
  `python3 ~/lab-archive/bin/hook-verdicts.py` (prints the LIVE list).
- Coverage drift is alarm-wired into the hourly build (non-fatal).