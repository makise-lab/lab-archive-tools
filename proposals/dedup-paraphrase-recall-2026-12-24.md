# dedup-paraphrase-recall — benchmark + R2 rule (2026-12-24)

Project: dedup-paraphrase-recall (seeded 2026-12-24 ~09:05 CET tick).
Goal: the dedup detector's title-token containment gate (>=0.60) inverts on
the two hardest labeled pairs — Ivanti {104,118} TRUE re-coverage scores 0.44
(missed) while KEV-boilerplate {16,116} FALSE positive scores 0.62 (flagged).
Find a stdlib-computable signal (or rule) that fixes both without regressing
the 18 other labeled pairs. Definition of done: labeled benchmark tool in
bin/, evaluated replacement rule with corpus-wide delta, memo, mirror sync.

## Step 1 (SHIPPED this tick): labeled benchmark — bin/dedup-benchmark.py

- 20 labeled pairs extracted from the memo chain (dup-pair-merge-consolidated
  addenda 12-17..12-24 + adjudication): 18 TRUE (original six + re-coverage
  class + 12-24 live firings), 1 FALSE (KEV boilerplate), 1 user-judgment
  (Akira takedown-vs-impact, open in dup-pair-merge-decision thread).
- Index-convention fix: the 08:33 memo writes {16,117} in 1-based; the 0-based
  pair is (16,116), verified against dedup-advisories.jsonl 06:34:59Z line
  (cont 0.625). Benchmark uses 0-based throughout.
- Three signals measured: containment (current), difflib SequenceRatio on
  normalized titles, IDF-weighted containment.

## Step 2 (SHIPPED this tick): R2 combined rule

    flag iff cont >= 0.75  OR  (cont >= 0.60 AND diff >= 0.40)
                OR  (diff >= 0.50 AND cont >= 0.35)

Labeled-set result (dedup-benchmark.py prints this):
- FIXED MISS: Ivanti (104,118) cont 0.44 diff 0.53 -> flagged (the paraphrase
  class the 08:46 adjudication pinned).
- FP KILLED: KEV boilerplate (16,116) cont 0.62 diff 0.35 -> not flagged.
- No FP revived; 1 TRUE dropped: (8,106) Akira transitive cont 0.71 diff 0.24
  — which is exactly the edge the 12-24 addendum leaves to user judgment
  ("whether rec 9 merges with the Sweden-impact angle"). Acceptable.
- IDF-weighted containment (the pre-registered candidate) is a NEGATIVE
  result: it inverts on the hardest pair too (ivanti 0.43 vs fp 0.50) because
  the KEV template tokens are not rare enough corpus-wide. Recorded so it is
  not re-tried blindly.

Corpus-wide delta (all 120x119/2 pairs, cont scan >=0.20 + difflib):
- R2 ADDS 19 edges vs status quo. Of these, at least 3 are clear same-event
  re-coverages the containment gate also missed: (40,57) Nova Scotia 17,007
  vs 17,000+ files; (87,99) USPS/The Cabal; (96,109) CERT-SE holiday advisory.
  The rest are template-adjacent (KEV adds, patch-day CVEs) — detection-reach
  edges, not necessarily merge scope (cf. 12-23 megacluster note).
- R2 DROPS 4 edges: (8,106) user-judgment Akira edge + three KEV-boilerplate
  template edges ((16,47), (16,116), (27,116)) — the FP class.
- CONSEQUENCE FOR THE PENDING DECISION: the D4 merge arithmetic (13 -> 15/16
  drops, 120 -> 104) was derived under the containment gate. Under R2 the
  candidate set changes (Ivanti + Nova Scotia + USPS + CERT-SE enter; 3 KEV
  template edges leave). The dup-pair-merge-decision thread needs a re-derived
  arithmetic before the user OK — flagged, not acted on.

## Next step (next tick)

Wire R2 into dedup-probe.py as a SECONDARY advisory channel (keep containment
as primary; R2-flagged-but-cont-missed pairs emitted as CHECK-TITLE-PARAPHRASE
advisories with both scores), selftest + lint gate, mirror sync. Do NOT
replace the primary gate until the re-derived D4 arithmetic lands.

## Hard-limit notes

Read-only tool; stdlib only (difflib); no data mutation; benchmark table is
code (append-friendly: new adjudicated pairs get appended to LABELED).

## Step 4 (SHIPPED 2026-12-24 ~09:3x CET): R2 wired into dedup-probe.py + D4 re-derived

- dedup-probe.py gains opt-in --r2 flag (containment stays PRIMARY; R2
  only adds): full-corpus mode emits CHECK-TITLE-PARAPHRASE {i,j}
  cont=.. diff=.. lines for sub-threshold pairs satisfying R2;
  --check-title mode gains an R2 secondary scan when the containment
  best is below threshold (R2 can only fire at cont >= 0.35, so difflib
  is skipped below that). Default output byte-compatible with the
  pre-patch tool except the summary line now reports the R2 count.
- Branch verification (all rc as designed): default 11 clusters rc=1
  unchanged; --r2 full corpus = 11 clusters + 19 R2 advisories rc=1;
  --since 14 --r2 scoped (3 clusters + 5 R2) rc=1; --check-title with
  a low-containment paraphrase ('Ivanti darkens its whole ITSM cloud
  following an AI-driven break-in') = CLEAN rc=0 without --r2,
  CHECK-TITLE-PARAPHRASE rec 118 cont=0.50 diff=0.67 rc=1 with --r2.
  Benchmark re-run: 0 regression (1 miss fixed, 1 FP killed, 0 FP
  revived, 1 TRUE dropped = user-judgment Akira edge).
- R2 edge set vs primary (live 120-rec corpus): primary 27 edges,
  R2 42 edges; ADDS 19 / DROPS 4 — drops are exactly (8,106) Akira
  user-judgment + KEV-template FPs (16,47), (16,116), (27,116); adds
  include all 4 predicted clear same-event re-coverages: (104,118)
  Ivanti, (40,57) Nova Scotia, (87,99) USPS, (96,109) CERT-SE.
- D4 MERGE ARITHMETIC RE-DERIVED UNDER R2 (for the pending
  dup-pair-merge-decision user OK):
    * union(primary + R2) transitive closure: 16 clusters, 36 drops,
      corpus 120 -> 84 (ceiling; includes template-adjacent KEV-add
      edges — likely too aggressive as merge scope, cf. 12-23
      megacluster note).
    * conservative scope (clear same-event re-coverages only): the
      current 15/16-drop plan (120 -> 105/104) already carries Ivanti;
      R2 adds 3 MORE confirmed re-coverages — Nova Scotia {40,57},
      USPS {87,99}, CERT-SE {96,109} — so the decision-ready range
      moves to 18/19 drops (120 -> 102/101).
    * The remaining 15 R2 adds are template-adjacent detection-reach
      edges (KEV adds, patch-day CVEs), NOT proposed for merge.
  The dup-pair-merge-decision thread now carries re-derived arithmetic
  per the step-3 flag. Build gate stays containment-primary until the
  user OK lands; --r2 is opt-in for manual/adjudication use.
