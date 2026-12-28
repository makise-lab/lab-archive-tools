# Memo — shape-classifier-v2: a regression-verified block-keyed shape classifier (menu-e)

Date: 2026-12-27 (seeded 11:3x CET, steps 1-4 11:31-11:47 CET, step-5 this memo).
Series: synthesis memo #28. Predecessors: memo #27 (disproof-shape-audit,
sec-5 recommendation), memo #26 (core-scope-hook-convention), memo #24
(F-lab-1 extractor-as-measurement-object).

## 1. Why

Memo #27 sec-5: the v1 shape census (state/disproof-shape-census.json) was
built by a throwaway line-level regex with a narrow consequence/anchor
vocabulary; F1 showed ~0% precision on the flagged class and H27-1 showed
the MONITOR class was 10/10 mislabeled on a random sample. The v1
shape_counts table (DD 35 / MON 37 / UNANCH 20 / VAGUE 13) was therefore
NOT citable. Recommendation: block-level keying + widened vocabulary + a
hand-labeled regression battery BEFORE shape_counts is cited again.
This memo executes that recommendation and issues the citability statement.

## 2. Method

- Ground truth (state/shape-classifier-ground-truth.json): assembled from
  the three existing hand audits — memo#27 F1 content lines (29 keys ->
  22 distinct hooks, all DD), the H27-1 MONITOR sample (10 keys, 10/10 DD),
  and the hook-lifecycle step-2 resolved set (9 DD + 1 MON), plus 4
  non-hook lines. 48 DD / 1 MON hand labels; 39 GT keys fall inside the
  105-hook live fleet.
- Instrument: bin/shape-classify.py — classifies from verdict-ledger
  condition text at BLOCK level (blank-line-separated), with a widened
  consequence/anchor vocabulary and a TRUNCATED-CONDITION detector.
- Vocab tightening (step 3+4): loose tokens (stale/drift/gap/wrong/
  silently/needs-an/must-be-caught/unarchivable/moves-it) demoted from
  DD-evidencing to structured frames (be-verb frames, moves-it-to,
  downgrad/not-match/disagree/diverg, has-gap). Rationale: the loose
  tokens were the v2 false-positive DD source (step-2 finding).
- Ledger-truncation fallback: the ledger's condition field captures
  line-1 only for multi-line hooks (NEW artifact class, 4th instance of
  the extractor-as-measurement-object lineage). The v2 classifier detects
  truncation and recovers the full hook text from the source memo
  (2 keys recovered this census). The ledger WRITER fix is explicitly
  out of scope here; the fallback makes the census truncation-immune.

## 3. Results

Regression vs ground truth: 39/39 classifiable keys reproduced, 0
mismatches (target >=38/39 MET). One GT label adjudicated during the run:
notebook-append-journal-2026-12-25.md:33 bulk-propagated F1 DD label
overturned to MONITOR — the condition is tolerance-language ("known and
accepted", "if noisy, add a repair-journal instead of widening
tolerance"), no claim-death frame; v2-MONITOR is the defensible label
(recorded in the GT file's adjudications field, not retro-edited).

Census delta, same 105 live keys, v1 (line-level) vs v2.1 (block-level,
tightened):

| class                  | v1  | v2.1 | delta |
|------------------------|-----|------|-------|
| DESIGNED-DISPROOF      | 35  | 84   | +49   |
| MONITOR                | 37  | 8    | -29   |
| CONSEQUENCE-UNANCHORED | 20  | 11   | -9    |
| VAGUE                  | 13  | 2    | -11   |

72/105 labels flipped between v1 and v2.1. The MONITOR collapse (37->8,
-78%) is consistent with the H27-1 sample prediction (10/10 of the
unflagged MONITOR class hand-read as designed-disproof): v1's MONITOR
class was mostly a vocabulary artifact, not a real behavioral class.
Net corrections the other way: 9 keys DD->UNANCHORED (v2 over-promotion
caught by tightening), 2 MON->VAGUE, 1 UNANCH->MON, 1 VAGUE->MON,
1 MON->UNANCH — the v2.1 table is not uniformly more generous than v1;
the tightening cut both ways.

## 4. Citability statement (the point of this memo)

state/disproof-shape-census-v2.json shape_counts (DD 84 / UNANCH 11 /
MON 8 / VAGUE 2, n_live 105) IS CITABLE, with three standing caveats:

C1 — Coverage: regression-verified on 39/105 fleet keys (37%). The GT
was drawn from the flagged + resolved classes; the remaining 66 keys are
not hand-verified. The classifier's precision on the unverified subset
is unknown, though the fleet-wide consistency (DD 84 vs the hand-confirmed
floor of 67/105 >= 64%) shows no contradiction.
C2 — Conservative citation rule: when a memo claim needs a NUMBER, cite
the hand-confirmed floor (>=64% designed-disproof, memo #27 step-3) as
the conservative bound; the v2.1 table is citable for CLASS MEMBERSHIP
and for the delta narrative, not as a precision claim.
C3 — The v1 table (disproof-shape-census.json) is DEPRECATED for all
citations; it remains on disk for the delta record only (append-only).

## 5. Falsification hooks

H28-1 (CORE): hand-audit of the v2.1 MONITOR class — all 8 keys
(consolidation-retention-policy:76, hook-extraction-hardening:53,
memo-citation-graph:65, notebook-append-journal:33, state-backup-ring:54,
state-surface-contract-repair:69, state-write-adoption-bypass:50,
wind-coupling-test:141) — due within 14 days or at the next shape-census
re-run, whichever first. If >=4/8 hand-read as designed-disproof, the
MONITOR class is effectively empty and the v2.1 table is citable as a
near-binary classification (citability statement STRENGTHENED). If >=4/8
are genuine monitors, the v2 classifier over-promotes to DD and the
C1/C2 caveats must be re-issued with a precision discount.

H28-2 (SCOPE): ledger condition-truncation — the writer fix is out of
scope (fallback carries the census). If a future ledger-writer change
removes the truncation WITHOUT a replacement, re-running
bin/shape-classify.py must show memo_recovered_conditions dropping
below 2 with no truncation detector firing; that combination means the
census silently regressed to line-level reading. Scope claim only —
does not affect the DD counts directly, but would invalidate C1's
verification story.

## 6. DoD check

- v2 reproduces >=38/39 classifiable GT keys with adjudicated exceptions:
  MET — 39/39, 1 adjudication recorded in GT file.
- Ledger-truncation class closed or explicitly out-of-scope: MET —
  fallback closes census impact; writer fix explicitly out of scope
  (sec-2), H28-2 guards the fallback.
- shape_counts v2 table citable with addendum: MET — sec-4 + series-index
  addendum + v1 deprecation note.
- Mirror synced: this ship's milestone (verifiable in the recap line).

## 7. Addendum — truncation-detector hardening (2026-12-28 03:0x CET closeout)

Sec-2 marked the ledger-truncation writer fix "out of scope, guarded by
H28-2". Two ticks later that guard became an instrument. Project
truncation-detector-hardening shipped the delta in two steps and closes
here; this section records the detector change against this memo's
citability statement.

Detector delta v2.1-regex -> v2.2-prefix-scan:

- v2.1 TRUNCATED detection was a vocabulary-dependent regex
  (TRUNCATED_TAIL) over the condition line. Structural blind spot,
  proven: registry-watch:69 ended mid-word at 'prefix' and the regex
  never fired — the 4th documented instance of the same class.
- v2.2 demotes that regex to a fallback and makes
  bin/truncation_scan.py the PRIMARY detector: a vocabulary-independent
  norm+prefix classifier (MATCH / TRUNCATED / PARTIAL / DIVERGED) that
  anchors each condition against its source memo block. shape-classify.py
  adjudicates via is_truncated(text, key); TRUNCATED/PARTIAL fire, MATCH
  short-circuits, DIVERGED/NO-SOURCE fall back to the old regex.
- The PARTIAL class (strict prefix of a single-line source) caught a
  live case the regex class could not express: dead-link-vantage:30
  HC-1, sentence-boundary cut dropping the Re-run tail. Repaired
  verbatim at the curated-table source (hook-verdicts.py, authoritative)
  and hook-verdicts.json regenerated.

Verification at closeout:

- selftest 6/6 on the three known historical truncations.
- Census over all 113 live conditions byte-identical to the v2.1
  baseline (DD91/CU11/MON9/VAGUE2, n=113) — the detector swap changed
  detection power, not classification.
- Regression 39/39 rc0; dogfood: the registry-watch:69 line-1 fixture is
  caught by prefix-scan where the v2.1 regex missed it (the blind-spot
  class is retired, not merely patched).
- Live build rc0; verdict-gap gate 151/151, 0/0 rc0.
- Post-repair census: 0 truncated conditions.

Effect on this memo's citability statement: unchanged in direction,
stronger in floor. C2 (cite the hand-confirmed floor) still stands; the
truncation guard behind C1's verification story is now source-anchored
rather than regex-guessed, so H28-2's silent-regression alarm fires on
prefix divergence, not on vocabulary luck.

DoD (truncation-detector-hardening): prefix-scan detector shipped MET;
regression green on known cases MET (39/39 + fixture dogfood); current
ledger 0 truncated MET; memo#28 addendum MET (this section); mirror
verified MET.

---

**CLOSED 2026-12-28 03:01 CET** — truncation-detector-hardening DoD verified (see sec-7 addendum): prefix-scan detector shipped (bin/truncation_scan.py v2.2 primary, regex demoted to fallback), regression 39/39 + blind-spot fixture dogfood, census byte-identical to v2.1 baseline, current ledger 0 truncated, memo#28 addendum live (sec-7), mirror synced. Hooks H28-1/H28-2 stand independently per convention: H28-2's silent-regression alarm now fires on prefix divergence rather than vocabulary luck.
