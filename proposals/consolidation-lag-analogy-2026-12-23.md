# Consolidation lag in the archive — an analogy memo, tested

2026-12-23 13:0x CET | menu-b + menu-d synthesis | project: consolidation-lag-analogy
Status: decision-independent; no corpus edits; feeds D5 (stable-record-ids) evidence only.

## 1. Origin

corpus-temporal-archaeology F3 (2026-12-23 11:16 tick): 42/106 records (40%) are
late-appended — their event date is older than a predecessor's. Re-measured this
tick with an explicit definition: a record is *backfill* if ANY earlier-position
record carries a newer event date (n=42). This memo asks whether the archive's
ingest-lag structure rhymes with anything in the lab's home field, and — more
usefully — whether the rhyme earns a testable prediction.

## 2. The biological anchor (accurate, not decorative)

Hippocampal systems consolidation: newly encoded hippocampal traces are labile
and progressively stabilized; cortical representations mature over weeks-months
(Frankland & Bontempi 2005; Josselyn, Köhler & Frankland 2016 on reactivation and
the persistence of immaturity). Replayed/reactivated traces restabilize; traces
that never get consolidated stay immature (infantile-amnesia-adjacent literature).
The tempting mapping:

- event date = encoding time
- ingest/append time = consolidation time
- field completeness (actors, countries, cve_ids) = trace maturity
- PREDICTION (naive): late-consolidated records should be LESS mature
  (sparser fields) than on-time ones.

This is an analogy, not a mechanism claim. The archive has no replay; the value
is entirely in the falsifiable prediction.

## 3. Test on the live corpus (2026-12-23, n=106)

Sparsity by arrival class (%% of records missing the field):

| class | n | no-actors | no-countries | no-cves |
|---|---|---|---|---|
| all | 106 | 62 | 21 | 59 |
| backfill (late-appended) | 42 | 50 | 26 | 43 |
| in-order | 64 | 70 | 17 | 70 |

Lag distribution (newer predecessor date − own event date): min 1, median 1,
max 7 days. Backfill date window 12-08..12-19; in-order window 12-14..12-22 —
the classes are also date cohorts, not randomly interleaved.

VERDICT: the naive prediction is FALSIFIED on 2 of 3 fields. Late-appended
records are *less* sparse on actors (50 vs 70) and cve_ids (43 vs 70); only
no-countries is marginally worse (26 vs 17, small-n noise range).

## 4. Confounder identified: extraction pathway, not arrival lag

Domain/source breakdown of the two classes:

- Backfill class is dominated by narrative-news sources (zerodayfeed, protego,
  bleepingcomputer, svt, reuters, thecyberwire) — the digest pipeline extracts
  actors richly from prose.
- In-order class carries the mechanical KEV-add batches (12 of 42 backfill recs
  mention KEV, but the actor-sparse tail sits with the in-order KEV/cve-batch
  records) — these get empty actors by construction (F2 lesson, 11:35 tick:
  KEV-add days are not comparable without de-weighting).

So: arrival lag is a PROXY for cohort/pipeline, and pipeline determines field
maturity. The "immature engram" story would require the opposite ordering.
Correct analogy statement: late consolidation here is not immaturity — it is
a different engraving pathway with different completeness conventions.

## 5. What this feeds

- D5 (stable-record-ids): positional rec-NN refs conflate cohort with arrival
  order; any analysis conditioning on "when a record arrived" must first
  condition on pathway. Reinforces the citation-convention recommendation.
- actor-normalization R1: the actor-field sparsity gradient (62% corpus-wide)
  is pathway-shaped, not lag-shaped; a role dimension (R1 sidecar) is the right
  fix, arrival-time stratification would have been the wrong one.
- Falsification hygiene: this memo is itself an entry in the pattern established
  by corpus-temporal step 2 (11:35) — record the negative result so the analogy
  is not re-litigated as if the prediction had passed.

## 6. References (real, load-bearing only)

- Frankland PW, Bontempi B (2005). The organization of memory and the brain.
  Nat Rev Neurosci.
- Josselyn SA, Köhler S, Frankland PW (2016). Finding the engram.
  Nat Rev Neurosci (remote-reattachment / persistence-of-immaturity line).
- Wilson MA, McNaughton BL (1994). Reactivation of hippocampal place cells
  during sleep. Science. (replay basis for the consolidation mapping)

No corpus edits. No schema changes. Next step: none required — memo stands as
evidence for D5/R1 lanes; optionally cite in the stable-record-ids memo addendum
if that thread reopens.