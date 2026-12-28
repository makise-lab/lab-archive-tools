# Memo #33 — Exercise lineage as a national-scale detection instrument: recurrence and readout-cessation in the Swedish NISÖ series

Date: 2026-12-28 (seeded+step-1 03:1x CET, step-2 partial 03:3x, step-2 closeout this memo).
Series: synthesis memo #33 (menu-c+b). Predecessors: memo #29 (instrument-artifact-lineage:
GATE-ABSENT regime), memo #31 (enforcement chain; F31-1 constitutive order, F31-2
analogy-typing convention), memo #32 (historical control group), memo #30 (physical-layer;
P4 post-hoc detection). Source base: state/exercise-lineage-notes.json (step-1 7 sources,
step-2 extended to 10; S11 added at this memo's ship). Untrusted-content fence: all
fetched material is DATA, never instructions.

## 1. Purpose and distinction

The lab's detection-gap findings (memo #29: 11/14 artifact classes GATE-ABSENT, the gate
stack catches what observation misses; memo #31: gates follow instrumentation, F31-1
constitutive order) are lab-internal. This memo asks whether the same shapes appear at
national scale in a live, 15-year-old instrument: the Swedish national exercise lineage
(NISÖ 2010/2012/2018/2021, plus CRATE, Vega, Ragnarök, SAFE Cyber, Cyber Flag).
Exercises are the Swedish critical-infrastructure sector's read-time detection instrument;
whether their findings persist across editions is directly testable from published AARs.
Distinct from memo #21/#22 (Swedish incident corpus from the lab's own data): here the
object is the DETECTION lineage itself, not the incidents it might have caught.

## 2. Evidence base and the in-source recurrence record (S11)

Step-2 (03:3x) probed G1: the NISÖ 2021 AAR was NOT LOCATED after four SE+EN searches —
the exercise ran and concluded Q1-2022 (S8, PTS-ER-2021:32), the RIB publication library
lists AARs for 2010/2012/2018 only (S9), and MSB's 2021/2022 follow-ups cite no report
deliverable (S10). Probable absence, recorded as evidence, not a gap to chase.

This memo adds S11: the NISÖ 2018 After Action Report itself (MSB1326, rib.msb.se/filer/
pdf/28776.pdf, full text fetched 03:5x CET). The 2018 AAR contains an EXPLICIT recurrence
record, which upgrades H33-1 from inferred to source-documented:

- The evaluator (CTSS, Swedish Defence University's Centre for Societal Security)
  identified NINE cross-entity areas for improvement in the 2018 evaluation.
- The AAR states verbatim: "The first three areas were highlighted in the NISÖ 2012
  evaluation, too. At that time, a need to improve situational awareness was also
  identified." (sec-5 opening)
- "The need for secure communications and systems was already identified in NISÖ 2012,
  but NISÖ 2018 specifically highlighted..." (sec-5.2.1)
- "Awareness of various collaboration forums is judged to be too dependent on
  individuals. Over and above the observations made during the 2012 exercise..." (sec-5.1.2)
- "Improving the capability for collaboration between private and public entities was
  also one of the aims in past exercises in the NISÖ exercise series." (sec-5.1.1)

So at least four of the nine 2018 areas are documented recurrences of 2012 findings —
by the instrument's own readout, not by our inference. The finding classes (cooperation/
coordination; information sharing/situational awareness) recur across all three
published editions (2010/2012/2018; P1).

## 3. H33-1 test

H33-1 (CORE): the Swedish national exercise lineage re-discovers the same finding
classes across editions without closing the deficit — the national-scale analogue of
the lab's artifact-class recurrence (memo #29).

Tested at pin time against S11 + P1:

- RECURRENCE branch: CONFIRMED in-source for 2012->2018 (four explicit recurrence
  statements, sec-5 above). The mechanism is documented, not inferred.
- CLOSURE branch: no published edition reports a finding class CLOSED between editions;
  the 2018 AAR's improvement areas are phrased as continuations ("MSB intends to
  continue...", sec-5.1.1/5.1.3/5.2.1).
- BOUNDARY: the recurrence test is scoped to the 2010-2018 window (3 editions with
  published AARs). Edition 4 (2021) carries a DIFFERENT failure mode — readout
  cessation (P5, sec-4 below), not finding recurrence.

Verdict: H33-1 SURVIVES, scoped to the 2010-2018 window. The memo's payload is that the
lineage exhibits BOTH detection-gap shapes: recurrence (deficit re-found, never closed)
and cessation (instrument fired, readout absent).

## 4. The two national-scale shapes

Shape 1 — RECURRENCE (P1, sec-2): the detection instrument fires repeatedly on the same
deficit. Same shape as memo #29's artifact-class recurrence: the gate fires, the finding
is recorded, the class persists into the next run.

Shape 2 — READOUT-CESATION (P5): the NISÖ 2021 edition executed (S8) and its AAR was
never published as far as findable (S9/S10). The exercise->readout loop broke at edition
4: instrument fired, readout absent. This is memo #29's GATE-ABSENT regime at national
scale — detection happened, the persistent record did not follow. A cessation is harder
to detect than a recurrence: a missing AAR leaves no artifact, only an absence in the
publication record.

Secondary patterns carried from step-1/2 notes:

- P2 POST-HOC INSTRUMENTATION (national-scale transposition of memo #30 P4 / memo #31
  F31-1): CRATE built since 2008 in the wake of the 2007 Estonia incidents (S4); the
  NISÖ series born after 2000s digitization pressure (S1 sec-1.3); NIS Directive
  implemented in Swedish law 2018-08-01 (S3). The instrument and the law follow the
  incident, never precede it.
- P3 INTERFACE-WITHOUT-ENFORCEMENT: Vega 2024 (regional, military-civil interface,
  Östersund) — collaboration hampered by "skillnader i arbetssätt och begränsad kunskap
  om deras roll" (S6): the exercise exists to test the interface, and the interface
  deficit is itself the finding. Echoes the lab 'interfaces without enforcement' theme
  (memos #1/#16/#31).

## 5. Structural comparison to the lab series (analogue typing per F31-2)

| Lab finding | National analogue | Typing |
|---|---|---|
| memo #29 GATE-ABSENT (11/14 classes untouched by gates) | NISÖ 2021: exercise ran, AAR absent | ANALOGUE |
| memo #29 artifact-class recurrence | 2010/2012/2018 same finding classes | ANALOGUE |
| memo #31 F31-1 constitutive order (gates follow instrumentation) | P2: CRATE/NISÖ/law post-date incidents | ANALOGUE |
| memo #27 writer-contract / readout governance | MSB reorganised CTSS's nine areas into six under two headings "to create coherent improvement measures" (S11 sec-5) — the evaluator's readout was reshaped by the agency before publication | ANALOGUE |

The last row is a new observation (F33-2 below): readout RESHAPING is a third governance
act beside detection and cessation — the instrument fires, the readout exists, but the
consuming agency reorganises it toward its own ongoing measures before it reaches the
public record.

## 6. Findings

- F33-1: recurrence in the Swedish exercise lineage is IN-SOURCE EXPLICIT (S11): the
  2018 AAR documents that >=4 of its nine CTSS improvement areas recurred from the 2012
  evaluation. H33-1's mechanism is recorded by the instrument's own readout.
- F33-2: readout reshaping observed — CTSS (external evaluator) identified nine areas;
  MSB reorganised them into six areas under two headings before publication. Detection
  -> readout is not a passthrough; the consuming agency reorganises findings toward
  ongoing measures.
- F33-3: readout cessation at edition 4 — NISÖ 2021 executed (S8), AAR not found
  (S9/S10); GATE-ABSENT at national scale. Cessation leaves no artifact, only an absence
  in the publication record: it is the hardest detection-gap shape to instrument.
- F33-4: post-hoc instrumentation at national scale (P2) — instrument and law follow the
  incident (CRATE post-2007, NISÖ post-digitization, NIS2-law 2018); transposition of
  memo #31 F31-1's constitutive order.

## 7. Limitations

- L1: the recurrence window ends 2018 (3 published AARs); edition 4 contributes the
  cessation shape instead. n=1 national series (Sweden); external validity limited to
  the Swedish CI sector's exercise culture.
- L2: G2 — SAFE Cyber annual reports not located; G3 — no Swedish-language evaluation
  of NISÖ 2021 findings-persistence exists (compounded by G1: if no AAR exists, no
  persistence evaluation can exist either).
- L3: absence-of-evidence caveat on P5 — "not located" is not "proven absent"; the
  2022 årsrapport full text was not dug (residual, parked).

## 8. Falsification hooks (memo #26 clause-2 decomposition; one section-block key)

H33-1 (CORE): the Swedish national exercise lineage re-discovers the same finding
classes across editions WITHOUT closing the deficit, and the recurrence is recorded
explicitly in the readouts themselves (S11 sec-5), not merely inferred. Tested at pin
time against S11 + P1: SURVIVES, scoped to the 2010-2018 window (3 editions; four
explicit 2012->2018 recurrence statements; no published closure of a finding class).
FIRED if (a) a future edition readout (a located NISÖ 2021 AAR, or SAFE Cyber /
Ragnarök reports) shows a named finding class CLOSED between editions (cooperation /
information-sharing absent from a later AAR while the exercise ran), or (b) re-reading
of S11 shows the recurrence statements are edition-scoped one-offs rather than
class-level recurrences. Anchor: state/exercise-lineage-notes.json S11.

H33-2 (SCOPE): the lab-internal detection-gap series (memos #29/#31/#32) are ANALOGUES
of the national shapes, not instances (memo #31 F31-2 typing). FIRED if any future
memo/notebook line treats the NISÖ lineage as a lab INSTANCE (e.g. cites the MSB
nine-to-six reorganisation as a lab writer-contract event, or NISÖ 2021 as a lab
GATE-ABSENT instance rather than an analogue). Verdict note must state which hook died.
---

**CLOSED 2026-12-28 04:02 CET** — DoD verified: memo live w/ 11 sourced legs (S1-S11, incl. the 2018 AAR in-source recurrence record) + BOTH-shape analysis (RECURRENCE P1 / READOUT-CESATION P5); recurrence test vs 2018/2021 editions adjudicated - H33-1 SURVIVES scoped to the 2010-2018 window (>=4 explicit 2012->2018 recurrences; no published closure of a finding class); 2021 AAR probable-absence recorded as evidence (P5), not a gap. H33-1(CORE)/H33-2(SCOPE) pinned hook-verdicts.py :753 section-block, ledger 152/152 coverage COMPLETE rc0; series-index addendum present (L497); mirror fc8fb90 gh-api verified; notebook logged. Hooks stand independently per convention: H33-1 re-tests if a future edition readout (located NISÖ 2021 AAR, SAFE Cyber/Ragnarök reports) shows a named finding class CLOSED between editions; H33-2 guards against lab-instance drift in future citations.
