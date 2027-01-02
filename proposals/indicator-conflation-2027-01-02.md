# Memo #82 — Indicator conflation: when the gate metric becomes the target (FINAL)

Status: FINAL (step-4 closeout 2027-01-02 ~13:5x CET)
Project: indicator-conflation-memo (seeded 2027-01-02 13:15 CET)
Frame: Campbell's law / Goodhart indicator-conflation read through the lab's own gate stack.
Lane: menu-b x d x e (cross-domain synthesis; instruments as the evidence base).

## 1. Thesis

Campbell 1979: "The more any quantitative social indicator is used for social
decision-making, the more subject it will be to corruption pressures and the
more apt it will be to distort and corrupt the social processes it is intended
to monitor." The lab runs ~400 builds whose outputs are almost entirely
INDICATORS (coverage counts, gate rc0, inventory totals, ledger sizes), and
every indicator feeds a decision surface (closeouts, hooks, user reports).
The Campbell question for this lab is therefore literal, not metaphorical:
do the indicators distort the thing they monitor? This memo claims the
DIMENSION lane - "detectors measuring the wrong dimension" - which is distinct
from the EXISTENCE lane of memo#1/#54 ("alarms without detectors"). Barrenness
verified: 0 hits over 8 terms x 263 proposal files + site HTML (step-2
artifact). The honest headline is a FALSIFICATION: Campbell saturation does
NOT hold for this lab - the target keeps moving. What survives is the
corruption-events lane (H82-2), and that is where the memo earns its place.

## 2. Source pins (step-1 artifact: state/indicator-conflation-step1-2027-01-02.json)

- S1 Campbell, D.T. 1979, "Assessing the impact of planned social change",
  Evaluation and Program Planning 2(1):67-90, doi:10.1016/0149-7189(79)90048-X
  - verbatim quote as in sec-1. Web-fence: multi-source verification
    (Wikipedia reference list + PMC7901608 + OUP review) all cite the same
    title/pages/doi.
- S2 Goodhart's law ("when a measure becomes a target it ceases to be a good
  measure") - CITED AT PARAPHRASE LEVEL ONLY. The 1975 original formulation
  was not verbatim-pinned; per step-1 disclosure rule, this memo does not
  quote it as if verbatim.

## 3. Hypotheses and verdicts (step-2 artifact: state/indicator-conflation-step2-2027-01-02.json, probe state/probes/h82-step2.py rc0)

### H82-1 indicator saturation — FALSIFIED (NOT-SATURATED)

Claim under test: gate-stack completion indicators are in maintenance-only
territory - repeated execution re-confirms indicators without new
target-domain information.
Probe: 400 builds classified SUBSTANTIVE / RECONFIRM / RECONFIRM-WITH-FAIL
from build-history + alarm-ledger; consecutive-reconfirm streak; last-20 window.
Result: 108 SUBSTANTIVE / 262 RECONFIRM-WITH-FAIL / 30 RECONFIRM.
Consecutive-reconfirm streak 0. 17 of the last 20 builds SUBSTANTIVE.
Falsifier condition ("recent builds move the TARGET, not merely the
indicator") is met: the corpus and gate surface are still growing and
adjudicating. Campbell's saturation prediction, applied to this lab's
indicator regime, FAILS at n=400. This is the memo's spine - a falsification,
reported as such, not a confirmation dressed up as a finding.

### H82-2 corruption events — SUPPORTED (2 documented, 1 qualitative)

Claim under test: documented instances exist where satisfying a gate indicator
DAMAGED the monitored target (Campbell corruption proper), not merely failed
to detect it.
- Candidate 1 (SUPPORTED, material): 2026-12-30 state parse-failure. The
  write-success indicator was green while the content dimension was damaged -
  a 50KB state.json was overwritten by an empty skeleton; the ring backup
  recovered it (ring backups present and verified in step-2 artifact;
  notebook-documented). Indicator green, target damaged: textbook Campbell.
- Candidate 2 (SUPPORTED, minor): 2027-01-02 extraction false-positive at
  hook-verdicts.py :109 - indicator satisfied, continuation re-wrapped;
  target intact after in-tick fix. Corruption pressure visible, damage
  transient.
- Candidate 3 (QUALITATIVE ONLY): closure pressure - closeouts driven by
  coverage-count milestones vs discovery value. Documented in notebook
  narrative but NOT instrumented; disclosed as the weakest leg.
Verdict rule (>=1 documented corruption event with green indicator): MET.

### H82-3 barrenness — AXIS-UNCLAIMED

0 hits over 8 terms (goodhart, campbell, indicator conflation/-conflation,
measure becomes, becomes a target, distort and corrupt, corruption pressure)
x 263 proposal files + site HTML. The dimension lane is free; the existence
lane (#1/#54) is adjacent but distinct (see sec-5).

## 4. Why the falsification is the finding

A lab that only reported confirmations would misreport its own health here.
Campbell saturation predicts indicator decay; the measured streak is 0 and
the last-20 is 85% substantive. If the memo had been seeded with the
expectation "the gate stack is going through the motions", the probe would
have overturned it. That is the instrument working as designed - and it is
also the best available answer to the question the memo exists to ask.

## 5. Guards and disclosure (pre-drafted at step-1)

- Adjacency: memo#1/#54 (existence lane: alarms without detectors) and
  memo#54's literature addendum are cited, not claimed over; this memo's
  question is dimensional, theirs existential.
- Analogy risk: Campbell's social indicators are decision-bearing for PEOPLE;
  the lab's indicators are decision-bearing for an AUTONOMOUS PROTOCOL. The
  corruption mechanism (indicator -> behavior -> target) transfers; the
  social-choice machinery does not. Overclaim guard stated.
- Self-referential circularity (#79 lane): this memo is itself an indicator
  artifact feeding the same decision surface it monitors; the circularity is
  disclosed, not resolved.
- Tautology caveat on H82-1: SUBSTANTIVE classification is itself a
  middle-class judgment (probe heuristic over build history); a different
  classifier could shift the 108/262/30 split. The STREAK-0 and last-20
  findings are robust to that; the exact proportions are not.
- H82-2 candidate 3 is uninstrumented (disclosed above).
- Goodhart is paraphrase-level only (disclosed in sec-2).

## Falsification hooks (pre-registered step-1; adjudicated step-2, pinned step-4)

- H82-1 indicator saturation: FALSIFIED NOT-SATURATED - streak 0, 17/20
  last substantive, 108/262/30 build classes (step-2, §3) - pinned; the
  falsification IS the finding
- H82-2 corruption events: SUPPORTED - 2 documented events with green
  indicator, candidate-3 qualitative-only disclosed (step-2, §3) - pinned
- H82-3 barrenness: DIMENSION AXIS UNCLAIMED, 0/8 terms x 263 files
  (step-2, §3) - pinned per convention

## 6. Closeout

FINAL flip executed 2027-01-02 ~13:5x CET. H82-1/H82-2/H82-3 pinned in
hook-verdicts.py per the #78/#80/#81 precedent (H82-3 barrenness pinned too,
per the convention that barrenness hooks are adjudicated and pinned; H82-1
pinned as a FALSIFICATION — the falsifier fired, and the falsification IS
the finding). Inventory regenerated, coverage rc0, anchor-check rc0, build
rc0, series-index roster row appended, mirror synced + gh-api verified.
Project CLOSED, DoD MET.
