# Memo — hook-bundle-split: per-hook verdict granularity as instrument repair (menu-e)

Date: 2026-12-27 08:2x CET | Project: hook-bundle-split | Status: CLOSED (step-3)

Goal: give every pinned hook its own verdict lifecycle. The extractor
(hook-inventory.py section collector) merged multi-hook sections into ONE
inventory item, so 5 PENDING bundles (H18/H19/H20/H21/H24 = 15 hooks) were
individually unresolvable — one verdict per section, not per claim. This
blocked observation of memo #24 F-lab-1 (core-vs-scope decomposition), which
needs per-hook verdict granularity to be measurable at all.

## 1. Census (step-1, 07:4x CET)

- 123 inventory entries; 6 bundled: 5 PENDING x 3 hooks (H18 at
  drift-recurrence-census:58, H19 at instrument-shape-audit:70, H20 at
  consolidation-retention-policy:65, H21 at swedish-ci-posture:66, H24 at
  eeg-legitimation-history:29) + 1 EXTRACTION-FP (index:233, pre-existing,
  left as-is).
- Root cause: section collector merges all blank-line-separated hook
  paragraphs under one heading into a single list item.
- Precedent: H22 re-split (notebook 06:4x, coverage repair #8) proved
  per-item keys work when the extractor classifies list items
  individually.

## 2. Fix (step-2, 08:02 CET)

Two changes in hook-inventory.py:
1. New `_split_paragraph_hooks` splitter: emits each blank-line-separated
   HNN-M: paragraph as its own list item. Guard: all chunks must be
   hook-labeled, else the body stays whole (mixed sections untouched).
2. `_is_hook_heading` now strips numbered-section prefixes —
   "## 4. Falsification hooks" was falling through to inline mode and
   never reaching the collector at all.

Result: 5 bundles -> 15 individually resolvable verdicts. hook-verdicts.py
re-pinned 5 -> 15 entries (condition text split at hook-ID boundaries,
provenance notes preserved; keys re-derived from live line numbers per the
H22 lesson — never guessed). Inventory 123 -> 133 entries; sections
11 -> 7. Coverage: 133/133 verdicts, missing_verdict=[], orphan_verdict=[],
complete=True, rc0. Mirror adf01e7.

## 3. Findings

- F1 (instrument): bundled verdicts were not a data problem but an
  EXTRACTOR problem — the census instrument misread its own corpus. Same
  failure class as the ring-path self-catch (05:1x): measurement code is
  itself a measurement object.
- F2 (vocabulary): memo #24 F-lab-1 recommended core-vs-scope splitting of
  hooks. This project is the enabling repair: without per-hook verdicts,
  "core survives / scope dies" was unobservable in the ledger. The
  recommendation now has a measurable substrate; H24-1 arms on the next
  10 memo ships and can actually record a per-hook split.
- F3 (keys shift): re-splitting moves line numbers of every subsequent
  hook in the file. The re-pin re-derived all keys from a live run rather
  than editing them — second confirmation of the H22 rule.

## 4. Definition of done — MET

- 0 PENDING bundles remain (15/15 individually adjudicable, all PENDING
  with own condition text): verified 08:15 CET by direct read of
  state/hook-verdicts.json (total=133, coverage.complete=True).
- hook-verdicts coverage COMPLETE rc0: verified.
- Memo: this file.
- Series-index addendum appended.
- Mirror synced, gh-api verified.
- Notebook logged.

Follow-on (not started, backlog candidate): audit remaining
EXTRACTION-FP entries (23) for the same collector-merge failure class.