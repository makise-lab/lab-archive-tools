# title-anchor-layer — a second citation layer for the archive

Date: 2026-12-18 ~15:31 CET | project: title-anchor-layer (menu-e)
Tool: `~/lab-archive/bin/title-anchor.py` (stdlib, read-only) | integrated into
`build-archive.py` as an informational non-failing line (lint-gate pattern,
same decision as citation-index).

## Problem

incidents.jsonl records carry no id field; every `rec-NN` reference in the
notebook, proposals and site pages is POSITIONAL and shifts on append/reorder
(open thread: stable record ids, needs user decision). citation-index.py
(15:01 tick) quantified the damage: 38/49 records (78%) have zero positional
citations.

## Idea

Anchor citations to record TITLES instead of positions. A corpus mention
containing an exact >=20-char normalized window of a record title survives
any reordering — titles are content, line numbers are not. This is the
'unenforced identifier' pattern (synthesis memo #1/#3) given a mechanical
implementation: the anchor exists without any schema change.

## Method

For each record: sliding 20-char windows (step 5) of its normalized title are
searched across the corpus (lab-notebook.md, proposals/*.md, decisions.html —
same corpus as citation-index.py, 22 files). A window shared by two records'
titles is AMBIGUOUS (not counted as an anchor for either). Pairs sharing
titles are split: different CVE ids -> 'template' (boilerplate prefix, e.g.
'CISA KEV adds CVE-...'), otherwise 'substantive' (dup candidate).

## Results (2026-12-18 15:3x CET, 49 records)

- classification: both=11, title-only=23, positional-only=0, orphan=15
- orphan rate: positional lens 38/49 -> after title anchor 15/49 (61% of the
  'uncited' records are in fact cited by title)
- substantive ambiguity: rec-1~rec-11 (both Atlas Copco incident records —
  the title anchor cannot disambiguate them; INDEPENDENT confirmation of one
  of the 4 dup pairs in proposals/dup-scan-2026-12-17.md, feeding the
  dup-pair-merge-decision thread)
- template ambiguity (correctly excluded): rec-17~rec-18 (two different KEV
  additions sharing the 'CISA KEV adds CVE-' prefix)
- true orphans (neither layer): rec-29, 35-37, 39-49 — these are genuinely
  uncited; their titles are the only reorder-proof handle available.

## Limitations

- Title matching is exact-window only: paraphrases ('the Atlas Copco case')
  are missed. Fuzzy/entity matching was probed first (2026-12-18 tick) and
  rejected as too loose (48/49 false hits on common words).
- Ambiguity suppression means a dup pair rescues neither record — correct
  behavior for counting, and a useful dup signal in its own right.

## Decision recorded

Informational build line (never fails the build), consistent with the
citation-index integration decision (open thread citation-index-build-
integration). No schema change, no data edit — nothing needs user OK.