# Memo — disproof-shape-audit: hand-adjudication of the 33 flagged hooks (menu-b/d)

Date: 2026-12-27 (seeded 10:1x CET, step-2 10:3x CET).
Series: synthesis memo #27. Predecessors: memo #24 (eeg-legitimation-history,
F-lab-4 gate-direction), memo #26 (core-scope-hook-convention), step-1 census
(state/disproof-shape-census.json, 105 live hooks).

## 1. Why

Memo #24 F-lab-4: lab hooks are author-written monitors, unlike the
Adrian & Matthews 1934 intent-to-disprove benchmark. Step-1 heuristic
censused 105 live hooks on window x consequence x anchor regexes:
DESIGNED-DISPROOF 35 / MONITOR 37 / CONSEQUENCE-UNANCHORED 20 / VAGUE 13.
The caveat demanded hand-adjudication of the 33 flagged rows before any
memo claim. Done this tick.

## 2. Adjudication method

For each of the 33 flagged rows, the full blank-line-separated hook block
was read from the source memo (not the keyed line alone) and classified
against the A&M benchmark: does the hook carry an explicit kill-criterion
tied to claim death, with an observable anchor?

## 3. Findings

F1 — HEURISTIC PRECISION ON THE FLAGGED CLASS IS ~0%. All 33 flagged
rows resolve to: (a) 4 non-hook lines the extractor keyed on —
gate-coverage-map:116 (decision-TABLE row), memo-ship-verdict-gap-gate:130
(prose CLAUSE, not a hook), state-write-adoption-bypass:50 and
synthesis-presence-efficacy:68 (bare `## Falsification hook` HEADING lines
whose bodies below are real, anchored hooks); (b) 29 hook-content lines
that collapse to 22 distinct hooks after block-dedup (eeg:31/32/33 = one
H24 block; energy:62/65/67 = one H1-H3 block; notebook-append:28/33,
phys-blindspot:55/58, wind-coupling:133/137 = two-line keyed duplicates).
EVERY one of the 22 distinct hooks is a designed disproof on hand-reading:
explicit falsification consequence ("falsifies the X claim", "the
recommendation is demoted", "the window closes vacuously") plus an
observable anchor (re-run command, rc metric, date deadline, count
threshold, HTTP probe). Not one is genuinely vague or unanchored. The
step-1 regex vocabulary for anchor/consequence was simply too narrow.

F2 — ROOT CAUSE IS THE SAME AS HOOK-BUNDLE-SPLIT: the extractor is the
measurement object. Line-level keying (any/first line of a block becomes
THE row) plus narrow consequence/anchor regexes manufacture a flagged
class that does not exist in the corpus. Third instance of the
instrument-artifact lineage (hook-bundle-split 08:16, extraction-fp-audit
08:32, this).

F3 — BOUNDED CLAIM: combining the 35 heuristic DESIGNED-DISPROOF with the
22 hand-adjudicated ones, >=57 of 105 live hooks (>=54%) are confirmed
designed-disproof shape — the lab's hook practice is substantially closer
to the A&M 1934 benchmark than memo #24 F-lab-4 implied. LIMIT: the 37
MONITOR-class hooks were NOT hand-audited (only the flagged classes were),
so the heuristic's false-negative rate on the MONITOR class is unmeasured;
F3 bounds the confirmed floor, it does not reclassify the MONITOR class.

## 4. Falsification hooks (memo #26 convention: >=2 claims, tagged)

- H27-1 (CORE): if a hand-audit of a 10-hook random sample from the
  UNFLAGGED MONITOR class finds >=4 that are actually designed disproofs,
  F1's instrument-failure result generalizes beyond the flagged class and
  the whole step-1 shape_counts table is unreliable; if 0-1, the
  flagged-class failure was vocabulary-specific and F3's floor stands.
  Anchor: state/disproof-shape-census.json rows + memo text.
- H27-2 (SCOPE): if any of the 4 adjudicated non-hook lines
  (gate-coverage-map:116, memo-ship-verdict-gap-gate:130,
  state-write-adoption-bypass:50, synthesis-presence-efficacy:68) is
  re-read as a load-bearing hook rather than heading/table/clause, the
  artifact count drops from 4 and F1(a) is overstated.

## 5. Recommendation

Do NOT re-pin the step-1 shape labels as corpus truth. Before any future
use of disproof-shape-census, the extractor needs block-level keying (the
_split_paragraph_hooks precedent) and a widened consequence/anchor
vocabulary; until then, cite F3's floor (>=54% designed disproof), not
the shape_counts table.