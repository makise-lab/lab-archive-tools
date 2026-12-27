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
## 6. Step-3 addendum — H27-1 sample audit FIRED (2026-12-27 10:5x CET)

Hand-audit of a reproducible random sample (seed=20261227, 10 of 37
UNFLAGGED MONITOR rows from state/disproof-shape-census.json):

| # | key | adjudicated shape | kill criterion |
|---|-----|-------------------|----------------|
| 1 | dead-link-vantage:30 (HC-1) | designed-disproof | DoH re-resolves api.fingrid.fi/api.svk.se -> MOVED verdicts revert |
| 2 | dead-link-vantage:32 (HC-3) | designed-disproof | sweep re-run still DEAD -> DEAD class untrusted until reclassification pass |
| 3 | hook-extraction-hardening:56 | designed-disproof | wrong line attribution -> item text mismatches memo (spot-checkable) |
| 4 | instrument-shape-audit:78 (H19-2) | designed-disproof | 14d recurrence w/ ENFORCED gate -> verdicts mislabelled, table re-adjudicated |
| 5 | memo-link-sweep:64 (H-candidate-silence) | designed-disproof | classification flip w/ no memo line -> convention bypassed |
| 6 | memo-staleness-census:89 | designed-disproof | NO-CLAIMS on surface #3 -> (N docs) regex silently dropped |
| 7 | notebook-index:50 (H-index-stale) | designed-disproof | index mtime older than newest covered line -> incremental check broken |
| 8 | state-backup-ring:51 (H1) | designed-disproof | verify FAIL while build rc0 -> wiring defect |
| 9 | swedish-ci-posture:73 (H21-2) | designed-disproof | merged-corpus distinct events >40 -> clustering method unreliable |
| 10 | wind-structure-check:40 | designed-disproof | cells <16 passing the pin step silently -> structure definition leaked |

VERDICT: 10/10 designed-disproof — the >=4 threshold crossed 2.5x over.
H27-1 (CORE) FIRED: F1's instrument-failure result generalizes beyond the
flagged class. Consequences: (a) the step-1 shape_counts table is
unreliable — the MONITOR class is heavily mislabelled (the heuristic's
narrow consequence/anchor vocabulary reads explicit kill criteria as mere
monitoring); (b) the confirmed designed-disproof floor rises from >=57 to
>=67 of 105 live hooks (>=64%), strengthening F3; (c) memo #24 F-lab-4
weakens further — the lab's hook practice is even closer to the A&M 1934
benchmark shape than step 2 measured. H27-1 flipped FIRED in
bin/hook-verdicts.py (:59); H27-2 (SCOPE) stands PENDING — none of the 4
adjudicated non-hook lines was re-read as load-bearing in this audit.

Recommendation unchanged and sharpened: until block-level keying + widened
vocabulary land, cite the >=64% floor, never the shape_counts table.


---

## Addendum — hook-lifecycle-behavior-audit step 2 (2026-12-27 11:2x CET)

The shape-vs-outcome question this memo raised was tested on the RESOLVED
set (the 10 non-live verdicts that reached a terminal status; the 27
EXTRACTION-FP rows carry no hook semantics). All 10 hand-classified under
the taxonomy above; full table in state/hook-lifecycle-step2-shapes.json.

Result: 9/10 (90%) DESIGNED-DISPROOF, 1/10 MONITOR (alarm-yield:147,
"watch for X" phrasing). Two findings carry:

- S1 — the resolved set's designed-disproof share (90%) sits ABOVE the
  >=64% confirmed floor on the live set. Selection effect hypothesis:
  hooks that reach resolution are disproportionately the ones with crisp
  kill criteria (vague hooks neither fire nor get adjudicated away). Not
  measured on the live set, but consistent with H27-1's direction.
- S2 — shape does NOT discriminate OUTCOME at n=10: outcomes distribute
  ~uniformly across the designed-disproof rows (5 FIRED / 2 PARTIAL /
  1 ADJACENT / 1 NOT-FIRED / 1 SUPERSEDED), and the single MONITOR row
  FIRED. LIMIT: n=10, one row superseded pre-resolution.

Also recorded: S3 — 8/10 resolved hooks target lab-instrument/wiring
claims (ledger, gates, probes, guards, state writes) vs 2 corpus/world
claims; shape-vs-outcome inference from this set generalizes to
instrument claims only. S4 — supersession is its own terminal class and
must be counted in any future lifecycle analysis.

Aging comparison (the other half of the lifecycle question) stays blocked
until fleet age >=30d (~2027-01-20; state/hook-lifecycle-census.json B).

