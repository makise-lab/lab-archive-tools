# note-matcher-shortnote-calibration: the MIN_SHARED floor was the defect, not paraphrase

Date: 2026-12-21 ~11:4x CET (tick 11:30) · instrument: `bin/note-citation-index.py` (patched)
Project: `note-matcher-shortnote-calibration` · extends: `note-layer-citation-index-2026-12-19.md` (the matcher's own memo)

## The defect

The 12-16 00:17 place-cells discovery note was a **known matcher false-negative**, parked
twice in the record: the series-index 08:03 addendum (12-19) lists it among residual
orphans, and the 08:35 addendum closed it by **injecting the note's discriminative
vocabulary into memo #11** ("the addendum now shares the note's own discriminative
vocabulary"). That fix made the pair match — but it fixed the TEXT, not the MATCHER.
The citation still depends on an addendum having happened to repeat the note's words.

Step 1 (11:17 tick) corrected the root cause. The note-layer memo's Limits section
(12-19) blames "memos [that] paraphrase without shared rare vocabulary". Wrong
mechanism: the 00:17 note has a 7-token discriminative vocabulary, and the
pre-addendum memo #11 shared **5 of 7 exact tokens (cov 71%)** — missed by ONE token
against the `MIN_SHARED = 6` absolute floor. The matcher was never defeated by
paraphrase; it was defeated by an absolute count floor applied to short notes.

Corpus-wide, exactly 3 notes have short disc-vocab (nd <= 8): the 00:17 place-cells
note (nd=7), the 17:52 VENONA note (nd=7), and the 18:02 Sweden grid-alert note (nd=8).
All three are systematically exposed to the floor.

## The rule (dual criterion, shipped this tick)

A proposal cites a note under EITHER branch:

- **standard** (unchanged): shared >= 6 AND coverage >= 8%. Additive-only guarantee:
  every pair the old rule accepted still satisfies this branch.
- **short-note**: note disc-vocab <= 10 tokens AND shared >= 3 AND coverage >= 50%
  AND **at least one shared token is a rare anchor (df <= 5)**.

Condition rationale, each measured:

- `nd <= 10` — the failure mode is specific to short notes; long notes keep the
  absolute floor (a 6-token floor on a 60-token vocab is a real specificity filter).
- `shared >= 3` — below 3, "cov >= 50%" on a short vocab is arithmetic noise (2/4 = 50%).
- `cov >= 50%` — high coverage is the signal that the proposal is ABOUT this note.
- `rare anchor df <= 5` — the load-bearing filter. It separates true topical overlap
  from generic-vocabulary near-misses. Measured on the two near-miss candidates:
  - VENONA 17:52 <-> note-layer-citation-index: shared = {crypto df4, purple df5,
    venona df6, overlap df9} — anchors present. Tier-A corroboration: the memo
    carries an explicit '12-17 17:52' date-time reference to the note.
  - grid-alert 18:02 <-> nordic-ci-source-survey: shared = {alert df10, context df8,
    ukraine df10, warning df6} — NO anchor. Rejected. Note this pair sits at exactly
    cov = 50% (4/8): coverage alone would have admitted it; the anchor requirement
    is what rejects it. The anchor filter is doing real work, not decoration.

## Verification (this tick)

- Unit tests 16/16: both branches, all four short-branch conditions individually
  falsifying, boundary values (cov exactly 50%, nd exactly 10, anchor df 5-vs-6),
  empty-set edges.
- Corpus-wide diff (old rule vs new, in-process, same corpus): **181 -> 182 pairs,
  +1 added, 0 dropped**. Tiers 45/20/0 -> 46/19/0.
- Full build rc0; build line now reads `note-citation-index: 65 notes -
  consolidated=46 thin=19 orphan=0`.

### Tier delta, pair-justified (every delta)

- **VENONA 17:52: thin -> consolidated.** New pair: note-layer-citation-index-
  2026-12-19.md (shared=4 via short branch: anchors crypto df4 / purple df5;
  explicit tier-A date-ref in the memo). Existing pair synthesis-cipher-seams
  untouched (standard branch). This is the +1 flip and the only tier move.
- **grid-alert 18:02: unchanged (thin).** The nordic-ci-source-survey candidate
  pair REJECTED (no rare anchor). Existing pair synthesis-sweden-alarm-institution-
  loop untouched.
- **place-cells 00:17: unchanged (thin).** Existing pair synthesis-hippocampal-
  map-simulator (memo #11) untouched — currently shared=7 cov=100% via the
  standard branch (the addendum's injection is still doing the work TODAY).

## The R2 counterfactual, repaired

Under the new rule, the PRE-addendum memo #11 would have cited the 00:17 note:
shared 5/7, cov 71%, anchors {acceptance df2, dostrovsky df3, enabler df3}. The
citation no longer depends on the 08:35 vocabulary injection — the matcher itself
now carries the short note. The addendum remains valid as text; it is no longer
load-bearing for the citation.

## Secondary correction

The module docstring described stale thresholds (">=4 tokens / >=5%") from an
earlier calibration; it now documents the dual criterion and the current constants
(6/8% standard, 3/50%/anchor short). Docstring-only change; constants were already
6/8% in code.

## Limits + falsifiable note

- The short branch widens the false-positive surface for FUTURE short notes (the
  12-17 "place cells, part 2" FP class). The rare-anchor requirement mitigates but
  does not eliminate it; re-calibrate if a short note gains a cite whose only
  justification is generic vocab (that would be an anchor leak).
- df is computed on the current corpus (120 docs); df <= 5 is a moving target as
  the corpus grows. Re-measure after the next corpus milestone.
- Falsifiable: at the next re-measurement, any new short-note cite without an
  anchor is a rule failure; any dropped pair is an additive-only violation.

Lab tie-ins: note-layer-citation-index memo (12-19) · series-index addenda
(07:46/08:35, 12-19) · interfaces-without-enforcement memo (12-21) — an unexamined
constant as interface assumption, corrected by measurement not by text edits.