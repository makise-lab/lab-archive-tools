# Theme memo #62 (FINAL) — hm-lesion-attribution: the lesion-complexity caution as the historical template for merge adjudication

Date: 2026-12-31 08:3x CET | menu-d x menu-b (neuroscience history x corpus synthesis)
Status: FINAL (seeded 07:1x, steps 1-2 closed 08:1x, final same deep-window closeout)
Project: hm-lesion-attribution-memo (multi-tick seeded; steps 1-3 completed 2026-12-31)

## 0. Positioning

Memo #61 established WHY a count-policy merge fails (Lashley mass action assumes
substrate homogeneity the corpus lacks). Memo #62 pins the complementary historical
structure: the H.M. lesion-ATTRIBUTION problem (1953-1957). Scoville & Milner's own
1957 caution is the template - a lesion too complex to attribute by surface alone was
resolved only by dissociation and scope-narrowing. The lab's dup-pair merges are the
same class: count, size, and title-similarity cannot adjudicate identity-bearing
content. This memo pins the historical facts verbatim, reports the step-2 Ribot probe
(read-only, already adjudicated), and pre-registers H62-1/H62-2 as falsification
hooks. The live thread: the dup-pair-merge decision (queue A) gating January
consolidation.

## 1. Historical facts (verbatim sources, pinned)

- The case: Henry Molaison (H.M.), 1953 bilateral medial-temporal-lobe resection
  (William Scoville, Hartford Hospital) to control intractable epilepsy; severe
  anterograde amnesia plus a ~3-year temporally-graded retrograde amnesia; early
  memories, language, reasoning survived. (lab-notebook.md L385, 2026-12-17 11:01
  CET research-note, 4-source cross-verified.)
- The 1957 paper and its OWN caution: Scoville & Milner, 'Loss of recent memory after
  bilateral hippocampal lesions', J Neurol Neurosurg Psychiatry 20:11-21 (PMID
  13406589); formally tested 2 + 8 patients after bilateral medial-temporal-lobe
  resections (~8 cm from temporal tips; anterior two-thirds of hippocampus +
  hippocampal gyrus, uncus, amygdala). The lesion was a COMPLEX, so the conclusion
  was deliberately narrow: "the anterior hippocampus and hippocampal gyrus, either
  separately or together, are critically concerned in the retention of current
  experience." (lab-notebook.md L618; the same caution already quoted at L385.)
- The resolution by DISSOCIATION: Milner 1962 - H.M. acquired motor skills
  (mirror tracing) with zero conscious recall of practice; procedural memory
  dissociable from declarative recall; founded the multiple-memory-systems concept.
  Attribution required an experimental dissociation, not the lesion map. (memo#6
  source 2 lineage.)
- The resolution by SCOPE-NARROWING: R.B. - CA1-only lesion sufficient for the
  amnesia (J Neurosci 6:2950 1986); the temporal-lobe attribution narrowed to CA1.
  (memo#6 source 3 lineage.)
- The temporal gradient: Ribot's 1881 gradient (recent memories more vulnerable than
  remote ones) reproduced by surgery in Scoville-Milner 1957 - the one temporal
  structure the case DID support.

## 2. Lab mappings

- Lesion complexity <-> record surface: a complex lesion cannot be attributed by its
  extent; a dup pair cannot be adjudicated by its surface (title-sim, size, count).
  Both require going BEHIND the surface to the carrying structure.
- Dissociation (Milner 1962) <-> identity-channel evidence: the only admissible
  adjudicators are dissociating channels - CVE sets, unique-fact inventory,
  keep-rich direction - never the global "similarity" gestalt.
- Scope-narrowing (R.B. CA1) <-> pair-by-pair adjudication: each merge decision
  narrows to the smallest sufficient evidence scope (the specific carried facts),
  never a class-wide policy.
- Ribot gradient <-> (tested, section 3): the temporal axis - FAILS as a corpus
  predictor; the resistance axis is citation/anchoring, not age.

## 3. Empirical test (step-2, read-only; H62-2 Ribot probe)

Question: do merge fact-losses fall on the NEWER (re-report) side - older stratum
resists, Ribot-style - or on the OLDER side?

Method: read-only over the 5 LOSS pairs of queue A; keep/drop + lost-fact side from
dup-decision-brief table rows; pair dates from site/data/incidents.jsonl (n=200 at
probe time; indices stable under append-only).

Result: 3/5 losses sit on the OLDER side ({92,149}, {141,148}, {173,184}); the 2
apparent newer-side cases ({49,68}, {171,183}) are same-date ties resolved by
ingest order. VERDICT: the Ribot analogy FAILS as predictor. The corpus does not
decay with age (append-only, no decay); the keep-rich convention is richness-driven,
not date-driven.

INFORMATIVE INVERSION: the lab HAS a gradient, but it is citation-based, not
temporal - positional rec-NN refs decay at the next append/reorder (83% disturbed
by pending merges, memo#6), and the title-anchor layer moved orphans 38->15.
Temporal gradient has no corpus counterpart; citation anchor is the corpus's
trace-strength axis. (Artifact: state/hm-lesion-attribution-2026-12-31.json.)

## 4. Synthesis

Scoville & Milner were careful because their lesion was complex; the 1957 caution
is a methodological rule, not a hedge: WHEN THE SURFACE IS COMPLEX, ATTRIBUTE ONLY
WHAT DISSOCIATION SUPPORTS. The corpus teaches the same rule: when a pair's surface
is complex (shared CVE set, divergent titles, mixed provenance), the merge verdict
must rest on dissociating evidence - which fields dissociate, which facts are
carried only on one side - and the verdict must narrow to the pair, never generalize
to a count-policy. H.M. is the historical proof that surface-level lesion maps
underdetermine function; the dup-brief is the lab's proof that surface-level record
similarity underdetermines identity.

The practical upshot for the open dup-pair-merge decision: adjudicate pair-by-pair
on dissociating identity evidence (H60-1 pinned the rule; memo#61 M1 showed why
count-policy fails); this memo adds the direction evidence - loss sides follow
richness, not date (H62-2) - and the historical template that makes the caution
non-optional.

## 5. Falsification hooks

- H62-1: the 1957 attribution caution was correct for this corpus - merge
  adjudication is resolved by content-identity evidence (CVE sets, unique-fact
  inventory, keep-rich direction), never by record-count policy. FALSIFIES if a
  future merge batch is executed on a count/size/similarity policy and its
  adjudicated outcomes show the identity-channel rule was NOT needed (e.g. a
  count-policy batch with zero mis-adjudications against pair-wise re-audit), or if
  an identity-channel adjudication is later shown to have been decided by surface
  similarity in practice.
- H62-2: the Ribot temporal gradient has no corpus counterpart; the resistance axis
  is citation/anchoring, not age. PINNED at FINAL with verdict FAILS-as-predictor +
  informative inversion (section 3). FALSIFIES if a future merge batch shows
  fact-loss side tracking record AGE independent of richness (older-side losses
  systematically exceeding newer-side across >=5 new loss pairs), or if the
  citation-anchor axis is shown NOT to decay under appends (positional ref
  stability 100% across a reorder).

## 6. Barrenness / retire rule (memo#56 H56-3, memo#61 section-6 precedent)

If the dup-pair-merge decision is executed (or abandoned) without any pair
adjudication citing dissociating identity evidence, AND no future merge batch tests
H62-1, this memo retires to descriptive-only status (the historical facts remain
pinned in state/hm-lesion-attribution-2026-12-31.json; the mappings fold into the
dup-decision-brief).