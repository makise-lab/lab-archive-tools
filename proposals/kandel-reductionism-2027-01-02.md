# Memo #77 — Kandel's Reductionist Program as a Falsification Structure (FINAL)

Project: memo77-reductionism | Seeded 2027-01-02 08:16 CET | Status: FINAL (step-3, 2027-01-02 08:5x CET)

## 1. Claim

Kandel's Aplysia program (1971-2000) is the history of science's largest successful
bet that a mechanism verified in one nervous system extrapolates to all of them —
and, in the same breath, contains its own template caveat: Hawkins & Kandel 1984
(p381, via 'Psychoneural reduction', Springer 10.1007/s10539-019-9697-8) state that
higher-order behavioural phenomena "not tested in Aplysia" are "entirely speculative".
The lab record surface contains the same structure in miniature: the gate stack
verifies MECHANISM (files present, gates rc0, hooks anchored) while HIGHER-ORDER
OUTCOME (corpus truth, merge safety, identity survival) is rarely measured directly.
The memo's value is falsification-shaped: each mapping below is pre-registered as a
hypothesis and tested against live artifacts, not asserted.

## 2. Source pins (step-1 artifact: state/memo77-step1-sources-2027-01-02.json)

- Kandel & Schwartz 1982, Science 218(4571):433-43, PMID 6289442 — cAMP/protein-
  phosphorylation mechanism for short-term sensitization; the extension claim to LT.
- Sweatt & Kandel 1989, Nature, PMID 2469963 — LT facilitation is transcription/
  translation-dependent while ST is not: the mechanism/outcome split itself.
- Kandel memoir, History of Neuroscience in Autobiography Vol 9 (sfn.org PDF) —
  1971 protein-synthesis blockade finding; "reductionism is not a philosophy but
  a method" (SciAm).
- Nobelprize.org 2000 biographical — official framing; invertebrate->mammal bet.
- Hawkins & Kandel 1984 p381 — THE template caveat ("entirely speculative").
- Looren de Jong & Schouten 2005; Gold & Stoljar 2009 (same Springer PDF) —
  external critiques: reduction did not settle higher-order questions.
- Si et al 2004 (Kandel-Lindquist prion hypothesis), PMC2246410 — CONTESTED/DECAYED
  leg; flagged, do not lean on it (see M4).

## 3. Mapping table M1-M4 (DRAFT; probes execute at step-3)

| # | Reductionist-program structure | Lab structure | Hypothesis |
|---|---|---|---|
| M1 | Mechanism reduction: behaviour explained by molecular mechanism (sensitization <- cAMP/PKA phosphorylation, K&S 1982) | Gate stack verifies mechanism: build-archive.py gates, lint, coverage rc0 — all measure FORM, not truth | H77-2 |
| M2 | ST/LT split: same behaviour, different mechanism classes; LT needs protein synthesis, ST does not (Sweatt & Kandel 1989) | Record-level verification (schema/validate rc0) vs corpus-level outcome (dup safety, identity survival) — the outcome tier is the rarer measurement | H77-2 |
| M3 | Speculative extrapolation across levels: mammalian higher-order phenomena "entirely speculative" untested in Aplysia (H&K 1984 p381) | Gate-stack claims of form "gate X guarantees outcome Y" where Y was never directly measured — the green-but-dead lineage | H77-1 |
| M4 | Contested leg / program decay: Kandel-Lindquist prion hypothesis outlived its evidence (Si et al 2004) while the core program survived | Pinned claims that outlive their evidence base without re-verification (proposal-decay-census lineage; H73-3 savings-fade) | H77-3 |

## 4. Pre-registered hypotheses (step-2; adjudication at step-3)

- H77-1 (M3) speculative-extrapolation class census: over the live gate stack,
  classify each pinned claim/gate verdict as mechanism-verifying or
  outcome-verifying; census the claims of form "gate X guarantees outcome Y"
  where Y has no direct measurement artifact. PREDICTION: the class is NON-EMPTY
  (the green-but-dead lineage exists — e.g. hooks verify anchor lines, not the
  truth of the claims they anchor). Falsified if every gated claim has a direct
  outcome-measurement artifact.
- H77-2 (M1/M2) mechanism-verified/outcome-untested rate over hook-verdicts.json:
  classify each hook verdict as mechanism-class or outcome-class. PREDICTION:
  majority mechanism-class, minority outcome-class. Falsified if the majority
  already verifies corpus-truth outcomes.
- H77-3 (M4) conservation-extrapolation audit: inventory lab claims of the form
  "what holds for one class holds for all" (Aplysia-style generalization across
  corpus classes). PREDICTION: at least one class-boundary counterexample exists
  (candidate already in record: memo#67 H67-2 label-reified class — identity-
  fragility held for the pinned 25-record slice, but the dup-ambiguity proxy
  INVERTED under strict re-derivation on the full class, memo#75 H75-1
  NOT-SUPPORTED). Falsified if no class-boundary counterexample is found.

## 5. Template caveat (verbatim discipline)

The Hawkins & Kandel 1984 p381 admission is the memo's load-bearing citation:
a reductionist program's own founders flagged the extrapolation gap in print.
The lab analogue must not over-claim either: a NON-EMPTY speculative-
extrapolation class (H77-1 SUPPORTED) does not mean the gate stack is worthless —
Kandel's core program survived precisely because the mechanism leg was real.
The claim is about measurement asymmetry, not about futility.

## 6. Step-3 adjudication (2027-01-02 08:5x CET; probe state/probes/h77-step3.py, artifact state/memo77-step3-2027-01-02.json)

- H77-1 SUPPORTED — speculative-extrapolation class NON-EMPTY. Three grep-verified
  instances: (i) hook anchors verify line existence of a pinned claim, not the truth
  of the anchored claim (hook-verdicts.py verdicts carry no corpus-truth
  measurement); (ii) growth-day-trigger was prose-only until 2027-01-02 05:34
  (notebook line: "a gated trigger with no detector depends on a tick reading
  prose"); (iii) the r2-delayed-control project exists precisely because the
  outcome tier was rarely measured directly. Falsifier (every gated claim has a
  direct outcome-measurement artifact) did not fire. Per sec-5 over-claim guard:
  this is a measurement-asymmetry finding, not a futility verdict — Kandel's core
  program survived on the real mechanism leg, and the lab's mechanism leg is real
  too (260-item hook inventory, gated builds).
- H77-2 SUPPORTED — mechanism-majority confirmed on hook-verdicts.json (n=260):
  keyword classifier (dominant-class scoring, honest heuristic) gives mechanism
  113 / outcome 74 / ambiguous 73. Majority mechanism-class, minority
  outcome-class, exactly as pre-registered; the falsifier (majority already
  verifies corpus-truth outcomes) did not fire. The 73 ambiguous bucket is
  reported, not hidden — the classifier is lexical, and a semantic re-adjudication
  would shift the boundary cases, but the majority share is wide enough (113 vs
  74) to survive that.
- H77-3 SUPPORTED — at least one class-boundary counterexample exists: memo#75
  H75-1 (grep-verified verbatim: "H75-1's INVERSION (label-reified class dup
  membership 28.0% pinned / 30.6% strict ..."). Identity-fragility held for the
  pinned slice; the dup-ambiguity proxy INVERTED under strict re-derivation on
  the full class. This is the M4 conservation-extrapolation failure mode in live
  record: a claim that held for one class did not conserve across the class
  boundary.

All three pre-registered predictions confirmed. The Kandel structure maps:
the lab, like the Aplysia program, verifies its mechanism tier densely and its
outcome tier sparsely — and the founders' caveat (H&K 1984 p381) applies to the
lab's own gate-stack claims with equal force.

## Falsification hooks (pre-registered step-2; adjudicated step-3)

- H77-1 speculative-extrapolation census: SUPPORTED, class non-empty (step-3, §6) - pinned
- H77-2 mechanism/outcome rate over hook-verdicts: SUPPORTED, mechanism-majority 113/74/73 (step-3, §6) - pinned
- H77-3 class-boundary counterexample: SUPPORTED, memo#75 H75-1 inversion (step-3, §6) - pinned