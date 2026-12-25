# Hook extraction hardening — numbered/dash list items under hook headings

**Date:** 2026-12-25 16:05–16:15 CET · **Project:** hook-extraction-hardening (backlog #50) · **Status:** STEP 1 SHIPPED

## Goal

Make `bin/hook-inventory.py` extract every pinned falsification hook as its own
item, including hooks written as numbered/dash lists under a hook heading
(bold `**Falsification hooks (pinned):**` and plain `Falsification hooks:`
forms included). Before this, a heading line swallowed its list and the
inventory undercounted.

## What changed

1. **`bin/hook-inventory.py`** — heading detection widened to markdown
   decoration forms (`##`, `**…**`, plain `Label:`); section bodies are now
   scanned for top-level list items (`1.`/`-`/`*`) with indented continuation
   joining; each list item is emitted as its own item with class
   `list-item` keyed at its own line. Non-list sections keep the old
   whole-section behaviour.
2. **`bin/hook-verdicts.py`** — the 5 heading-only verdict entries
   (baseline-clobber-guard:37, notebook-append-journal:27,
   orphan-state-cleanup:66, surface-drift-guard:58, trio-preflight:57) were
   replaced by 13 per-sub-hook verdict entries carrying the conditions that
   were previously compressed into one note each; 3 new verdicts added for
   hook-registry-census prose mentions (:7, :9, :82 — EXTRACTION-FP).

## Measured effect

- Inventory: **36 → 47 hooks** (7 sections, 27 inline, 13 list-item).
- The 2 known collapse cases are fixed: notebook-append-journal now yields
  3 individual hooks (:28/:31/:33); trio-preflight yields 2 (:58/:61).
- Three more collapses were found and fixed in the same pass
  (baseline-clobber-guard, orphan-state-cleanup, surface-drift-guard).
- Verdict coverage: **COMPLETE, RC=0**; LIVE hooks 14 → 24 (the split
  surfaced 10 previously-hidden live sub-hooks; 3 prose FPs added).
- `notebook-lint` OK; `hook-status` RC=0.

## Side finding (same tick)

The 15:50 CET notebook line had drifted format (`15:50 |` instead of
`15:50 CET |`) and was written outside `notebook-append.py` (no journal
entry) — the BYPASS-SUSPECTED detector caught it (true positive). The line
was content-repaired (+4 bytes, tz-variant 5→4). The 15:50 write is
adjudicated in the notebook-append-journal:31 verdict note: raw write, not a
logic error.

## Falsification hooks

1. If the hardened extractor LOSES any key that the 36-item inventory had
   (other than the 5 intentional heading→list-item replacements), the
   refactor regressed. Verified by set-diff against the pre-change snapshot.
2. If `hook-verdicts.py` ever reports coverage ≠ COMPLETE against the
   47-item inventory, the verdict table and extractor have drifted apart
   (build-gate alarm is wired non-fatal for exactly this).
3. If a future memo's hook list is extracted with WRONG line attribution
   (continuation-join bug), the item text will not match the memo at that
   line — spot-checkable.

## Mirror

lab-archive-tools sync: bin/hook-inventory.py, bin/hook-verdicts.py,
state/hook-inventory.json, state/hook-verdicts.json, this memo.