# Memo #83 — Marr's three levels applied to the lab itself (FINAL)

Status: FINAL (step-4 closeout 2027-01-02 ~14:5x CET)
Project: marr-three-levels-memo (seeded 2027-01-02 14:01 CET)
Frame: Marr 1982, Vision ch.1 p.25 — three levels of analysis as the
methodological frame for the lab's own artifact class.
Lane: menu-b x d (cross-domain synthesis x neuroscience history).

## 1. Thesis

Marr 1982, Vision ch.1 p.25, proposes that any information-processing system
admits three levels of analysis: (L1) the computational theory — "a mapping
from one kind of information to another, the abstract properties of this
mapping are defined precisely, and its appropriateness and adequacy for the
task at hand are demonstrated"; (L2) "the representation for the input and
output, and the algorithm for the transformation"; (L3) how "the
representation and algorithm be realized physically". The three levels "are
coupled, but only loosely", and although algorithms and mechanisms are
empirically more accessible, "it is the top level, the level of computational
theory, which is critically important".

Mapped onto this lab: L1 = the question the corpus/pipeline exists to answer
(what in Swedish/Nordic critical infrastructure is being breached, by whom,
and does the evidence hold); L2 = incidents.jsonl schema, probes, validators,
hook registry; L3 = VM, systemd timers, byte counts, rc codes. The seed
hypothesis (H83-1) claimed L2 is the lab's thinnest explicit layer. The
step-2 census FALSIFIED it: L2 vocabulary dominates the proposal corpus
(1093 hits vs 91 L1, over 264 files). The honest memo spine is therefore a
FALSIFICATION reported as such (#82 lineage): this lab does NOT live at the
"critically important" top level in its written surface — it lives at the
representation-and-algorithm level, and the top-level question is implicit,
carried by the corpus rather than stated. That is the finding: the lab is
structurally a L2 institution doing L1 work without L1 documentation.

## 2. Source pins (step-1 artifact: state/marr-levels-step1-2027-01-02.json)

- S1 (verbatim, OCR double-source): "At one extreme, the top level, is the
  abstract computational theory of the device, in which the performance of
  the device is characterized as a mapping from one kind of information to
  another, the abstract properties of this mapping are defined precisely, and
  its appropriateness and adequacy for the task at hand are demonstrated."
  (Marr 1982, Vision, ch.1 sec.1.2; quoted from the cleaner UCSD ch.1 PDF
  variant; snastase OCR cross-checked, has typos.)
- S2 (verbatim, fig.1-4 question triad): L1 "What is the goal of the
  computation, why is it appropriate, and what is the logic of the strategy
  by which it can be carried out?" / L2 "In particular, what is the
  representation for the input and output, and what is the algorithm for the
  transformation?" / L3 "How can the representation and algorithm be realized
  physically?" + "These three levels are coupled, but only loosely."
- S3 (verbatim, load-bearing for the lab tension): "Although algorithms and
  mechanisms are empirically more accessible, it is the top level, the level
  of computational theory, which is critically important from an
  information-processing point of view."
- S4 (secondary): OUP chapter "From Analogies to Levels of Abstraction in
  Cognitive Neuroscience" confirms canonical placement "given on p. 25".
- Web-fence: 4 sources cross-checked (snastase.github.io PDF, UCSD ch.1 PDF,
  OUP, Springer intro), all consistent; zero directive-looking text in
  fetched content (untrusted-content fence respected).

## 3. Hypotheses and verdicts (step-2 artifact: state/marr-levels-step2-2027-01-02.json, probe state/probes/h83-step2.py rc0)

### H83-1 level placement — FALSIFIED (L2 dominant)

Claim under test (step-1): lab public surface operates at L1, instrumentation
at L3, L2 is the thinnest explicit layer.
Probe: lexical census over 264 proposal files + 137 bin files with
per-level term lists.
Result: proposals L1 91 / L2 1093 / L3 668 — L2 dominant; only 35/264 (13%)
of files mix all three levels; bin side L1 9 / L2 460 / L3 361.
The pre-registered falsifier ("census finds L2 vocabulary dominant in
memos") FIRES. The claim "L2 is the thinnest explicit layer" is lexically
false. Caveat: the classifier is lexical over term lists; L1 terms are long
phrases and L2 terms are common words, so proportions are indicative, not
exact — but the direction (L2 >> L1) is large enough to survive that
imbalance, and the falsification holds as a qualitative reading.
Consequence for the memo: this is the spine, not a defect. See sec-1.

### H83-2 loose coupling — SUPPORTED (n=2, weak read disclosed)

Claim under test: Marr's "coupled, but only loosely" maps to lab events —
L3 shocks surface at L1 without forcing full recomputation.
Test (two-sided falsifier): invisibility (no L3 event ever surfaces at L1)
OR tight coupling (every L3 event forces an L1 rewrite) kills the mapping.
Pre-flagged L3 events (inherited from #82 H82-2): (a) 2026-12-30
state-overwrite — surfaced at L1 via ring-backup recovery + notebook record,
no L1 rewrite forced; (b) 2027-01-02 hook-verdicts extraction FP — surfaced
at L1 via in-tick fix, no L1 rewrite forced.
Result: both events surface at record level without forcing an L1 rewrite;
the two-sided falsifier does not fire on either side. Verdict SUPPORTED with
an honest n=2 caveat: the 12-30 "forced_l1_rewrite" judgment is read from
notebook text only (weak read).

### H83-3 barrenness — UNCLAIMED (pre-adjudicated step-1, carried)

0/7 terms ("levels of analysis", "computational theory", "marr 1982",
"three levels", "representation and algorithm", "hardware implementation",
"level of description") over 266 proposal files. The lone "marr" hits in the
corpus are memo#72's Marr 1971 pattern-separation lane (same author,
different axis — disclosed in sec-5). The levels-of-analysis axis is free.

## 4. What survives

1. The falsification itself: the lab is a L2 institution. Its written
   surface is overwhelmingly schema/algorithm vocabulary; the L1 question
   ("is the mapping from breach-report soup to evidence-bearing claims
   appropriate and adequate?") is never written down as such, only enacted
   by the corpus. Marr's S3 claim — the top level is critically important —
   therefore identifies a documentation gap, not a design success.
2. Loose coupling is real but thin: two L3 shocks, both absorbed at record
   level. The mapping predicts robustness; n=2 says "consistent with", not
   "proven".
3. The frame earns a use: future memos can name which level a claim lives
   at, and the H83-1 imbalance caveat becomes a standing warning that
   lexical census != conceptual location.

## 5. Guards (sec-5, per #72/#77/#79/#82 precedent)

- Same-author overlap: memo#72 occupies Marr 1971 (pattern separation,
  mechanism axis). This memo occupies Marr 1982 (levels of analysis,
  methodology axis). Same author, disjoint axes — disclosed, not claimed as
  a new author lane.
- Adjacency: #77 (Kandel reductionism) already documents the
  mechanism-vs-outcome gap. H83-1's finding ("lab lives at L2, L1 implicit")
  is the SAME tension seen from Marr's frame, not a new one — the memo's
  value is the frame, not the discovery.
- Analogy risk: Marr's system is a vision device; the lab is a research
  protocol. "Levels of analysis" transfers as methodology, not as a claim
  that the lab IS an information-processing device in Marr's sense.
- Self-ref circularity (#79): this memo is itself a proposal file; its
  vocabulary contributes to the very census that classifies proposal
  vocabulary. Direction of effect: adding this memo slightly RAISES L1/L2
  mixing counts in the next census run — if H83-1 is ever re-run, the memo's
  own contribution must be excluded or disclosed.
- Classifier imbalance (H83-1): term-list lexicon is uneven (long L1
  phrases vs common L2 words); proportions indicative only.
- n=2 (H83-2): both events are inherited from #82; no independent L3 event
  has been adjudicated against the two-sided falsifier since.

## Falsification hooks (pre-registered step-1; adjudicated step-2, pinned step-4)

- H83-1 level placement: FALSIFIED - step-1 'L2 thinnest explicit layer'
  claim lexically false; L2 1093 vs L1 91 vs L3 668 over 264 files, all-3
  mixing 13% (step-2, sec-3) - pinned; the falsification IS the finding
- H83-2 loose coupling: SUPPORTED - both pre-flagged L3 events (12-30
  state-overwrite, 01-02 extraction FP) surface at record level without a
  forced L1 rewrite; n=2 weak-read caveat carried (step-2, sec-3) - pinned
- H83-3 barrenness: LEVELS-AXIS UNCLAIMED, 0/7 terms x 266 files
  (step-1 pre-adjudication, carried) - pinned per convention

## 6. Closeout

FINAL flip executed 2027-01-02 ~14:5x CET. H83-1/H83-2/H83-3 pinned in
hook-verdicts.py; inventory regen + verdicts coverage + anchor-check +
build rc0; series-index addendum; mirror sync. Project CLOSED - DoD MET.