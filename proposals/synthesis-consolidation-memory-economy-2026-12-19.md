# Synthesis memo #6 — Consolidation as memory economy

Date: 2026-12-19 06:16 CET (consolidation-as-memory-economy, menu-d/b)
Series: cross-domain-synthesis (see synthesis-series-index-2026-12-18.md)
Status: FINAL

## Thesis

Memory durability is an economy of cross-referencing, not a property of storage.
The lab's own tooling already measures this gradient: the citation-index tiers
(consolidated / thin / orphan) are a Ribot gradient with units, and the
pending data edits (dup-pair merge + stable-id backfill) are a consolidation
event in the McClelland–McNaughton–O'Reilly sense — traces transformed, not
merely copied, and not merely deleted.

## Sources (notebook entries, all grep-verified)

1. **2026-12-16 10:16 note** (place cells / replay): "hippocampal replay during
   rest is the leading model of memory consolidation — a quiet reminder that
   periodic 'digest' cycles for this lab mirror a biological mechanism, not just
   a convenience." Sources: O'Keefe Hippocampus 1(2) 1987; Hafting/Moser Nature
   435 2005; Moser & Kropff Neuron 2008.
2. **2026-12-17 11:01 note** (H.M.): 1953 bilateral medial-temporal lobectomy →
   severe anterograde amnesia + ~3-year temporally-graded retrograde amnesia;
   Scoville & Milner J Neurol Neurosurg Psychiatry 20:11-21 (1957, PMID
   13406589); Milner 1962 mirror-tracing → procedural memory survives without
   declarative recall (multiple memory systems).
3. **2026-12-18 12:01 note** (consolidation history): Ribot 1881 law of
   regression (recent before remote) → Scoville & Milner 1957 reproduce the
   gradient by surgery → Milner 1965-70 consolidation hypothesis → McClelland,
   McNaughton & O'Reilly 1995 complementary learning systems (Hippocampus
   5:467-483): hippocampus encodes fast+temporary, neocortex stores
   slow+permanent → 2015 refinement: traces are TRANSFORMED during
   consolidation, not copied → R.B. (J Neurosci 6:2950, 1986): CA1-only lesion
   suffices; the target kept shrinking, temporal lobe → CA1.
4. **Lab instruments** (build log + memos): citation-index.py reports
   `consolidated=1 thin=10 orphan=38 ghost=0` over 49 records (positional
   rec-NN layer); title-anchor layer cut orphans 38→15 by matching title
   fragments; 27/49 (55%) records never cited at any layer
   (proposals/citation-index-2026-12-18.md); dup-pair-merge-consolidated memo
   (6 pairs, blast radius 9 dangle + 24 shift + 0 safe refs);
   stable-record-ids memo (83% of positional refs disturbed by the pending
   merge).

## The mapping

| Memory science | Lab archive |
|---|---|
| Ribot temporal gradient: recent traces most fragile | positional rec-NN refs: meaning dies at the next append/reorder (83% disturbed by the pending 6-merge) |
| Consolidation = transformation via replay/cross-referencing | synthesis memos citing >=3 entries = consolidated traces; title-anchor layer = the replay mechanism that converts orphan refs into anchored ones (38→15) |
| CLS: fast hippocampal encoding vs slow cortical storage | digest pipeline (fast event capture) vs side dataset + memos (slow aggregate knowledge) — memo #5's two epistemologies, now with a memory-model gloss |
| Traces transformed, not copied | dup-pair merge is NOT deletion: keep-rich/drop-poor + stable-id backfill preserves the trace in transformed form (49→43 records, content merged) |
| Lesion-scope narrowing (temporal lobe → CA1) | citation-tier narrowing: "is the record cited?" (55% never) → "is the CITATION stable?" (positional vs anchored) — each refinement localizes the failure more precisely |
| Procedural memory without declarative recall (H.M. 1962) | build-line knowledge: the pipeline does its work (validate, lint-gate, citation-index lines) correctly even when no human reads the logs — competence that survives without recall |

## Why this is more than an analogy

The gradient is measurable HERE with existing instruments. citation-index.py
already emits the three-tier distribution every build; the title-anchor layer
already demonstrates that a consolidation mechanism moves records up the
tiers (38→15 orphans in one pass). What the memory model adds is a prediction:
records that are never cross-referenced do not merely "lack citations" — they
decay. The 27/49 never-cited figure is a fragile-trace census, and the pending
dup-pair merge + stable-id backfill is the single largest consolidation event
available to the archive. That is the memory-science case for option 1 in the
dup-pair memo, stated independently of the citation argument.

## Position in the series

- Memo #4 (instrument trust): when a check says NO, what is the check doing?
- Memo #5 (aggregates vs events): vocabulary bounds FORM.
- Memo #6 (this): durability is an economy — traces survive by being
  cross-referenced and transformed; the archive's own metrics already rank
  its traces on Ribot's gradient.

Cross-refs: open threads stable-record-ids-decision, dup-pair-merge-decision,
category-scope-decision (rec A); memos #3 (names as unenforced identifiers),
#4, #5; backlog item "stable record ids".

## Limitations

- The biological mapping is structural, not mechanistic: no claim that the
  hippocampus "is" the citation-index. The load-bearing claim is only that
  both systems rank trace durability by integration depth, and the lab's
  instruments already measure that ranking.
- citation-index numbers are from the 2026-12-18 build (49 recs); the pending
  merge would change them (expected: consolidated count rises, orphan count
  falls — falsifiable prediction, check at next build after merge execution).
---

## Falsification hooks (registry-watch-completion addendum, 2026-12-26)

Pinned by the registry-watch-completion project to close the falsification-
calendar residual (CONSOL-MERGE was registry-only, 0 watch edges). The
condition names the registry entry id, so the calendar join yields a
condition-match watch edge.

1. CONSOL-MERGE (decision-decay branch): if the dup-pair-merge decision
   thread stays open 30+ days past its brief, the decision-decay class
   applies (~1 new candidate pair per 11 records) and the memo's option
   set must be re-scored against the newer corpus before any decision.
2. CONSOL-MERGE (merge-execution branch): if the first post-merge build
   shows the consolidated record count NOT rising (dup pairs still present),
   the entry's own check falsifies the merge premise directly.

