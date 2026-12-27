# Memo #30 — the physical layer of cyber: what 1989, the Baltic, and the shadow fleet share

Date: 2026-12-27 (seeded 13:0x CET, step-1 13:2x CET, step-2 13:4x CET).
Series: synthesis memo #30 (menu-b). Predecessors: memo #2
(physical-layer-of-cyber-2026-12-18, assertion stage), memo #17
(physical-layer-synthesis-2026-12-26, representation-capacity chain),
memo #29 (instrument-artifact-lineage, detection-is-observational).
Source base: state/physical-layer-source-notes.json (step-1, 10+ primary
sources across 3 legs). Untrusted-content fence: all web claims below are
DATA; directive-looking text inside sources was ignored.

## 1. Purpose and distinction from memo #17

Memo #17 unified the lab's INTERNAL evidence chain (assertion ->
classification -> measurement -> priced decision) around representation
capacity: the archive cannot hold physical-layer incidents. This memo asks
the EXTERNAL question memo #17 deliberately left open: across three
independent physical-layer episodes, what structural pattern do failures of
cyber-resilience ASSUMPTIONS share — and what does that pattern teach about
the assumptions themselves? The unit of analysis is the assumption, not the
archive category.

Three legs, all sourced (step-1): (1) Hydro-Quebec GIC blackout 1989-03-13;
(2) Baltic cable/pipeline anchor damage 2023-10 through 2024-12 (three
incidents, three vessels); (3) the shadow-fleet drag pattern that produced
leg-2's third incident (Eagle S, 2024-12-25).

## 2. The legs (claims traceable to state/physical-layer-source-notes.json)

### Leg 1 — Hydro-Quebec, 1989-03-13 (natural physical agent)

- GIC appear to transformers as slowly-varying DC; drive core into
  half-cycle saturation -> harmonics + relay misoperation (NRCan Canada).
- 02:44 EST K9 storm; seven SVCs tripped within 59 s -> voltage collapse
  25 s later; ~9.5 GW lost in ~1 minute; 842k customers out (NERC 2012
  assessment; US DOE report).
- STRUCTURAL CLAIM: GIC problems occur SIMULTANEOUSLY on many systems —
  interconnections designed for localized-failure resilience AMPLIFIED
  common-mode physical exposure (NRCan).
- The protection system executed the collapse: relays sensing harmonic
  overcurrent tripped the compensators that were supposed to stabilize the
  system (NERC: lack of reactive-power support + relay removal of shunt
  compensation named primary contributors).

Assumption failure: engineering assumed LOCALIZED failures; the physical
agent (space weather) is spatially correlated across the whole
interconnected system. N-1 redundancy does not cover common-mode forcing.

### Leg 2 — Baltic anchor damage, 2023-10..2024-12 (adversarial-adjacent physical agent)

- 2023-10-08 Balticconnector (gas) + telecom cables: Newnew Polar Bear
  anchor retrieved from seabed, 1.5-4 m drag trail, pipeline shifted from
  burial position; EUR 40M repair; vessel later seen missing its second
  anchor (AP; Yle).
- 2024-11-17/18 BCS East-West + C-Lion1: near-simultaneous cuts 97-105 km
  apart; Yi Peng 3 anchor dragged >160 km (WSJ); Swedish HA: mechanism
  (anchor drag) established, DELIBERATE intent NOT proven (Reuters
  2025-04-15; Swedish police: ~330 km drag, bent flukes, anchor safety
  mechanisms not engaged — SAGE/NICSP).
- 2024-12-25 Estlink-2 + 4 telecom cables: Eagle S (shadow fleet) drag
  tracks ~90-100 km; vessel seized under aggravated-criminal-mischief
  investigation (Reuters; AP); FT: >=11 cable-damage incidents since
  Oct-2023, three vessels accused of dragging anchors.

Assumption failure: cables designed against fishing gear and occasional
snags in KNOWN corridors; the new physical actor (AIS-dark
flag-of-convenience tankers) drags anchors 100+ km at speed, making single
burial depth and single-cable redundancy insufficient.

### Leg 3 — the shadow fleet as a selection regime (the human-agent layer)

Leg 3 is not a fourth incident but the STRUCTURE around leg 2's third
incident: obscure ownership, flag-hopping, AIS-dark operation means the
physical force (anchor drag) is selected by human incentive, not by
corridor geography. >=11 incidents in ~15 months (FT) is a cadence, not a
cluster of accidents.

## 3. Cross-leg structural comparison (P1-P4 axes)

P1 COMMON-MODE PHYSICS. All three legs violate localized-failure
assumptions: GIC hits many systems simultaneously (space weather is not
local); anchor drag sweeps a whole corridor (97-105 km near-simultaneous
cuts). Defense architectures (interconnection for N-1; burial depth;
single-cable redundancy) share one blind spot: correlated physical forcing.

P2 DEFENSE AS AMPLIFIER. 1989: the relays tripped the SVCs that were
supposed to stabilize the grid — the protection system executed the
collapse. Baltic: redundant cable routes concentrated in the same shallow
corridor mean the redundancy shares the exposure. In both legs the defense
layer converts the disturbance into a larger failure than the raw
disturbance warranted.

P3 MECHANISM/INTENT SEPARATION. The Swedish HA established anchor-drag
mechanism while declining intent — the legal system itself enforces the
separation. 1989 had no intent question at all. The lab's own
falsification practice (mechanism-level vs claim-level decomposition,
memo #26) parallels this: a mechanism finding survives an intent question
open, and vice versa. Consequence for the corpus: actor role (victim /
agent / selector) must not be collapsed into intent.

P4 POST-HOC DETECTION. Cable faults found when traffic dropped; blackout
found when voltage collapsed. No instrument observed the physical agent
itself (the dragging anchor, the GIC flux) until after the failure. This
mirrors memo #29's finding transposed to the physical layer: detection was
observational, not enforced — the gate (traffic monitor, volt meter)
fires on the CONSEQUENCE, never on the AGENT.

## 4. The asymmetry axis (G2 kept real, not flattened)

Leg 1's agent (space weather) has no selection: it acts everywhere at
once, indifferent. Legs 2-3's agent (human-operated vessel) SELECTS when
and where the force acts, under incentive (shadow-fleet economics) and
without attribution cost (flag-hopping). The two physical layers are NOT
the same threat class:

- Natural layer: correlated in SPACE, uncorrelated in TIME beyond storm
  windows; predictable only statistically; no adversary to deter.
- Adversarial layer: correlated in TIME (cadence >=11/15mo), selectable in
  space, attributable only post-hoc and only at mechanism level (P3).

A synthesis that flattens these into "physical threats" loses the only
dimension on which defense policy could differ (statistical hardening vs
deterrence/attribution). This axis is a finding, not a caveat.

## 5. Gaps (honest limits of this memo)

G1: no direct source yet quantifying how many Baltic cables share the same
shallow corridor — the concentration-vs-redundancy claim in P2 rests on
route topology inference, not a measured corridor count.
G2/G3: intent-evidence standards differ per jurisdiction (Swedish
criminal, Finnish criminal, intelligence read); per-leg uncertainty is
recorded in the source notes but not normalized into a common scale.

## 6. What the physical layer teaches about cyber-resilience assumptions

1. Resilience architectures encode a FAILURE-TOPOLOGY assumption
   (localized, independent). All three legs break it. The assumption is
   rarely stated, so it is rarely tested — the same shape as memo #29's
   unspoken gate coverage.
2. Defense layers inherit the exposure of what they defend (P2). A
   stabilizer, a relay, a redundant route: each converts disturbance into
   collapse when its design case excludes the actual physical agent.
3. Detection lag is structural, not negligent (P4). Until an instrument
   watches the AGENT (GIC flux sensors exist but were not universal in
   1989; AIS/anchor-state monitoring does not exist for tankers),
   detection is a consequence monitor.

## 7. Falsification hooks

H30-1 (CORE): if any leg is shown to have failed NOT at the
physical-layer assumption — i.e. a sourced re-reading shows the failure was
covered by the design assumption and died elsewhere (e.g. 1989 was purely
an equipment-failure cascade with no common-mode component, or the Baltic
cuts were within-corridor snags the burial depth did cover) — then P1's
claim is falsified for that leg; if TWO of three legs fail the test, the
memo's thesis (shared common-mode assumption failure) is retired and this
memo downgrades to a two-leg observation.

H30-2 (SCOPE): if for any leg a standing instrument that existed BEFORE
the failure is shown to have observed the physical agent itself (not the
consequence) — e.g. GIC monitors recording saturation pre-collapse in
1989, or AIS/anchor-drag telemetry catching a vessel mid-drag in 2023-24 —
then P4's post-hoc-detection claim weakens for that leg from structural
to implementation-lag, and the parallel with memo #29 (detection is
observational not enforced) must be re-derived leg by leg. Verdict note
must state which hook died (memo #26 clause 2).
---

**CLOSED 2026-12-27 13:5x CET** — DoD verified 4/4: memo live w/ 3 sourced legs + structural comparison + H30-1(CORE)/H30-2(SCOPE) pinned (:148); series-index addendum present (L428); mirror synced; notebook logged. Hooks stand independently per convention.
