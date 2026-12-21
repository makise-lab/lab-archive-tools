# Note-layer citation index: the orphan rate of the lab's long-term memory

Date: 2026-12-19 06:33 CET (tick 06:30) · instrument: `bin/note-citation-index.py` (new, stdlib, read-only)
Project: `note-layer-citation-index` · extends: `bin/citation-index.py` (records layer, 2026-12-18), synthesis memo #6 (consolidation as memory economy)

## What was measured

`citation-index.py` quantified cross-referencing of incident RECORDS. The NOTE layer
(lab-notebook.md research notes, rendered to site/notes.html) had never been measured.
This memo ships the instrument and the first measurement.

- Note set: 65 notes, parsed with `notes-page.py`'s own `parse()` so the measurement
  matches the site exactly (tick lines, bare research-note lines, and `## date | category`
  heading entries included; same-date+time dedup, same trailing-rationale strip).
- Consolidation corpus: 33 files (32 `proposals/*.md` + `site/decisions.html`). The
  notebook itself is EXCLUDED — a note citing another note is an intra-layer reference,
  not consolidation (same rationale as memo #6).
- Matching: notes carry no id token, so evidence is content-based. Discriminative tokens
  = words (len>=5) with document frequency <= 10% across all 98 docs (notes+corpus).
  A proposal cites a note when they share >= 6 discriminative tokens covering >= 8% of
  the note's discriminative vocabulary. Explicit date+time citations ("12-16 10:16") are
  detected separately as tier-A evidence.
- Tiers: consolidated = cited by >= 2 files · thin = 1 file · orphan = 0 files.

## Calibration (why these thresholds)

The shared-token distribution is bimodal: a low cluster (1-3 shared tokens = incidental
domain vocabulary) and a substantive cluster (6+). Thresholds sit in the gap. Verified
against known cases: H.M. note -> memo #6 (true), Baltic GNSS -> category-scope + memo #3
(true), Stockholm syndrome -> memo #2 (true), Vasa -> memo #3 (true — the memo's own
notebook line confirms Vasa as a source). Negative controls confirmed by grep: Stuxnet,
Venona, Beurling have ZERO mentions in any proposal (true orphans, not matcher failures).

Known false positive: "place cells, part 2" (12-17) matches swedish-ci-coverage on 6
lexical tokens with zero topical mention. Content-overlap matching is prone to this on
short notes; documented, not fixed (a semantic pass is a future tick, not a gate).

## Result

| tier | notes | share |
|---|---|---|
| consolidated (>=2 files) | 14 | 22% |
| thin (1 file) | 13 | 20% |
| orphan (0 files) | 38 | 58% |

Coincidence worth flagging: 38 orphans at BOTH layers (records: 38/49 = 78%; notes:
38/65 = 58%). The rates differ; the absolute number matching is chance, not signal.

## Interpretation

Orphan notes are not a defect — they are the synthesis PIPELINE'S BACKLOG. In the Ribot
gradient (memo #6), memory consolidates into durable artifacts; the 38 orphans are the
un-consolidated residue of 5 days of note-taking. The memo series (6 memos) has consumed
a fraction of it. The measurement converts "which notes matter?" from vibes into a queue.

## Synthesis candidates (ranked by cluster size)

1. **The crypto-history arc** — 5 orphaned notes, ONE coherent theme: Venona (12-16 03:31
   + 12-17 17:52 addendum), Beurling/T52 (12-16 17:16), Purple (12-17 16:02), Enigma
   (12-17 14:16). Shared thread: the LABOR and pattern-finding behind codebreaking vs the
   romantic "eureka break" framing; connects to memo #4 (instrument-trust: patterns found
   by people and machines) and the 12-17 16:02/17:52 notebook tie-ins. Highest-value next
   synthesis memo.
2. **Stuxnet pair** (12-17 09:01 + 15:16 addendum) — zero proposal mentions despite being
   the archive's most-cited incident domain.
3. **Neuro-methods cluster** — Kuffler (12-16 23:46), Hodgkin-Huxley (12-16 04:46),
   Mountcastle (12-16 19:16), Hubel-Wiesel addendum (12-17 00:33): the experimental-
   methods lineage, mostly orphaned/thin while the hippocampal arc is well consolidated.

## Falsifiable note

After the next synthesis memo, the orphan count of that memo's source theme must DROP
(re-measure with the same tool). If the crypto arc is synthesized, 5 orphans -> 0 in that
cluster. If a future measurement shows orphans rising while note output is flat, the
synthesis pipeline (not note-taking) is the bottleneck.

## Limits

- Content-overlap matching: false positives on short notes (one known case above);
  false negatives possible when a memo paraphrases without shared rare vocabulary.
- Thresholds calibrated on today's corpus (65 notes / 33 files); re-calibrate as it grows.
- decisions.html counted as corpus; its content overlaps proposals by design.

Lab tie-in: memo #6 (consolidation as memory economy) · citation-index.py docstring
(Milner 1965; the lab's own consolidation gradient) · 12-17 16:02 Purple tie-in.