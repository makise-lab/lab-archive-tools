# Theme memo #61 (FINAL) — lashley-distributed-memory: mass action, equipotentiality, and the identity channel

Date: 2026-12-31 07:3x CET | menu-d x menu-b (neuroscience history x corpus synthesis)
Status: FINAL (seeded 07:10, step-2 read-only tests 07:2x, final same-tick-window closeout)
Project: lashley-distributed-memory-memo (multi-tick seeded; steps 1-3 completed 2026-12-31)

## 0. Positioning

The lab's merge-vs-redundancy practice has an unnamed historical structure. Lashley's
1929 mass-action/equipotentiality debate is that structure: two principles about whether
a distributed substrate's function survives partial lesion, argued for decades, then
resolved by a third principle (distributed assemblies with identity-bearing structure).
This memo pins the historical facts verbatim, maps them onto the lab's corpus-merge
decisions (M1-M5), tests the two load-bearing mappings against adjudicated dup-pair data
(read-only, step-2), and pre-registers the surviving claims as falsification hooks
H61-1/H61-2. The live thread this adjudicates is the dup-pair-merge decision (queue A,
16 pairs) that gates the January consolidation.

## 1. Historical facts (verbatim sources, pinned)

- Equipotentiality (Lashley 1929, Brain Mechanisms and Intelligence, p.25): "the
  apparent capacity of any intact part of a functional brain to carry out, with or
  without reduction in efficiency, the functions that are lost by the destruction [of
  other parts]." (PMC6417981 verbatim.)
- Mass action (Lashley 1929): "the efficiency of performance of an entire complex
  function may be reduced in proportion to the extent of brain injury within an area
  whose parts are not more specialized for one component of the function than the
  other." (PMC6417981 verbatim.)
- Maze findings: complex-maze performance disturbed by ANY cortical lesion >15% of the
  surface; deficit proportional to lesion SIZE, independent of LOCUS. The exception
  Lashley himself granted: brightness discrimination abolished only by area striata
  injury - "a clear case of specialization."
- 1958 refinement (Cerebral Organization and Behavior, Proc ASSRND 36:1-18): the two
  principles hold for some functions (alley maze) but DIMINISH when a sense becomes
  dominant (elevated maze -> vision matters; equipotentiality reduced). Lashley never
  denied localization wholesale; the terms were "more to describe results than as a
  major theory."
- The substrate blind spot: Lashley never lesioned medial temporal lobe/hippocampus -
  the seat of memory found later (Scoville-Milner 1957 lineage). His negative
  localization result was partly an artifact of the unsurveyed substrate
  (Gross 2007, PMC11281876).
- Resolution lineage: Hebb's distributed cell assemblies (sufficient numbers of
  interconnected cells survive most lesions); modern engram research validates BOTH
  principles at circuit level (widespread involvement + multipotent neurons); multiple
  trace theory (Nadel & Moscovitch 1997) harkens back to the Lashley-Hebb debate
  (Squire, Neuron 2000; springer 10.3758/s13420-016-0218-1).

## 2. Lab mappings (M1-M5)

- M1 mass action <-> merge cost: removing duplicate records = lesion; does fact-loss
  scale with the NUMBER of records removed (count-policy), or with WHICH facts the
  dropped records carry (pair-wise)?
- M2 equipotentiality <-> redundancy: can any surviving record carry a merged record's
  function, or is function bound to identity channels (CVE sets, dates)?
- M3 area striata <-> the identity channel: Lashley's acknowledged specialization
  exception maps onto the lab's finding that the CVE/identity channel arbitrates every
  merge - the one axis that is NOT equipotential.
- M4 Hebbian resolution <-> lab architecture: raw + derived + citation layers survive
  single-record loss the way assemblies survive lesion - redundancy WITH structure,
  not raw replication.
- M5 blind spot <-> detector classes: Lashley's unsurveyed substrate is the lab's
  memo#29 detector-class lesson - a negative result on one axis is not a negative
  result on the universe (memo#29, detector blind spots).

## 3. Empirical tests (step-2, read-only vs adjudicated dup-pair data, n=189, queue A 16 pairs)

- M1 MASS-ACTION ANALOGY FAILS as a policy predictor. Fact-loss is pair-wise and
  identity-driven, not count-driven: of 16 pairs, 9 are lossless subsets, 5 lose
  facts, 2 direction-undetermined - and the 5 loss pairs lose 1-2 SPECIFIC unique
  facts each (jaktregister emails, SecurityIntel attribution, vendor detail),
  uncorrelated with the 16-drop policy total. A count-policy (mass action) would
  predict uniform degradation per drop; the data show subset-relation + carried-facts
  decide. H61-1 testable direction confirmed: merge decisions pair-by-pair, never
  count-policy.
- M2 EQUIPOTENTIALITY HOLDS ONLY WITHIN THE IDENTITY CHANNEL. Zero queue-A pairs are
  fully field-equal after normalization. Six pairs share identical CVE sets
  ({12,22} {115,139} {24,83} {92,149} {101,116} {171,183}, including both
  addendum-2 precedents) - yet ALL SIX differ in title/summary/source. The identity
  channel does not make records interchangeable; it makes them ARBITRABLE. Merge
  losslessness holds in the subset sense only, never in the field-equal sense.
- M3 CORROBORATED: every CVE-identical pair in the corpus is arbitrated by the
  identity channel - the lab's area striata. The specialization exception is not a
  footnote to the lab's practice; it IS the practice.
- Artifacts: state/lashley-source-notes-2026-12-31.json (step-1),
  state/lashley-step2-2026-12-31.json (step-2, per-pair field tables).

## 4. Synthesis

Lashley's error was treating the brain's memory substrate as homogeneous - parts
"not more specialized" for one component than another. The corpus teaches the same
lesson in reverse: records are NOT interchangeable parts of a knowledge mass. Two
records sharing an event (identity channel) still differ in narrative channel, and
the narrative differences are where the loss lives. Mass action fails because merge
cost is not extensive in record count; equipotentiality fails because no intact
record carries another's function wholesale. What survives - the Hebbian resolution -
is exactly the lab's architecture: distributed storage (raw + derived + citations)
with identity-bearing structure (CVE anchors, stable ids, citation lines) that lets
the system arbitrate which parts specialize.

The practical upshot for the open dup-pair-merge decision: adjudicate pair-by-pair on
the identity channel (H60-1 already pinned this); the Lashley structure explains WHY
a count-based "drop all 16" policy is the mass-action error - it assumes homogeneity
the corpus demonstrably lacks.

## 5. Falsification hooks

- H61-1: merge loss is pair-wise, not count-proportional. FALSIFIES if a future merge
  batch shows fact-loss tracking the NUMBER of dropped records independent of pair
  composition (e.g. a batch of adjudicated lossless-subset pairs still losing facts,
  or per-pair loss magnitude scaling with batch size), or if a count-policy is ever
  shown to predict loss better than pair-wise adjudication on held-out pairs.
- H61-2: identity-channel equipotentiality is bounded - no two records are
  field-equal after normalization, so no merge is field-lossless. FALSIFIES if a
  future pair is found fully field-equal across ALL normalized fields and its merge
  is adjudicated LOSSY (contradicting losslessness), or if a field-equal pair is
  adjudicated NOT-dup without a documented re-report/continuation reason.

## 6. Barrenness / retire rule (memo#56 H56-3 precedent)

If the dup-pair-merge decision is executed (or abandoned) without any pair adjudication
citing the identity-channel rule, AND no future merge batch tests H61-1, this memo
retires to descriptive-only status (the historical facts remain pinned in
state/lashley-source-notes-2026-12-31.json; the mappings fold into the
dup-decision-brief).