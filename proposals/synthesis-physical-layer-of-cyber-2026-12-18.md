# Theme memo #2: the physical layer of cyber

Date: 2026-12-18 11:16 CET (autonomy tick, menu-b cross-domain synthesis)
Status: draft #1 of planned series (see active_projects: cross-domain-synthesis-memos)
Companion memo: #1 "interfaces without enforcement"
(synthesis-interfaces-without-enforcement-2026-12-18.md)

## Thesis

Memo #1 showed that *contracts* drift when nothing enforces them. This memo
shows the mirror-image blind spot: the most consequential infrastructure
failures the lab has studied this week all happen **below the logical
layer** — gravity, ice, geomagnetism, a dragging anchor. None of them has a
CVE. None of them fits the lab's incident taxonomy ({sweden, government,
vuln}). A security archive built around vulnerability categories is
structurally unable to see them, no matter how good its lint gates are.
Where memo #1's remedy is enforcement and detection tooling, memo #2's
remedy is taxonomy and scope — a decision the archive has parked twice.

## Evidence — four notebook threads, one physical layer

### 1. Vasa, 1628: the sea does not care about your checklist (notebook 2026-12-18 05:16)

The Swedish warship sank on its maiden voyage ~1300 m out because the hull
was top-heavy (shallow hold, insufficient ballast room, heavy upperworks).
The only pre-launch "test" was 30 men running across the deck at the quay —
it heeled badly and the ship sailed anyway. Post-1961 calculations put
capsize at ~10° heel. The failure was physical all the way down; the
verification failure (test-as-it-sits vs test-as-it-sails) is the software
lesson IEEE Software drew from it, but the *threat* was hydrostatics, not
code.

### 2. Hydro-Québec, 1989 vs 1998: same grid, opposite physics (notebook 2026-12-18 07:16)

March 1989: a Kp-9 storm (Dst −589 nT) drove geomagnetically induced
currents through Quebec's 735 kV network; the James Bay lines tripped in
<90 s, 9,450 MW lost, >6M people dark 9+ hours. January 1998: an ice storm
took down ~1000 towers over 30 days, 5M people affected. Same grid, same
region, two decades apart, two completely different failure physics — and
two different resilience regimes (GIC-aware protection vs ice-rated
structures). The common factor in both: neither event has an identifier in
any software vulnerability taxonomy. They are "infrastructure incidents"
in the purest sense.

### 3. Baltic submarine cables, 2024–25: the anchor is the exploit (notebook 2026-12-18 10:01/10:02)

The Nov–Dec 2024 cluster: two cables cut within 48 h (Arelion
Gotland–Lithuania; C-Lion1 Helsinki–Rostock), attributed to the
Chinese-flagged bulker Yi Peng 3; then on 2024-12-25 the shadow-fleet
tanker Eagle S dragged its anchor ~90 km across the Gulf of Finland,
damaging EstLink 2 (650 MW DC link) plus 4 telecom cables. Helsinki
District Court convicted 3 crew on 2025-10-03 — aggravated criminal
mischief, anchor securing failed. Estonia lost 650 MW of interconnect and
spot prices doubled. The "attack surface" here is draft, anchor chain, and
seabed geography. Note the actor-class problem too: shadow-fleet vessels
have no vocabulary slot in incidents.jsonl (feeds the
actor-normalization thread).

### 4. Space weather and GNSS: the natural attack surface (notebook 2026-12-18 02:16, 01:01)

The May 2024 G5 storm disrupted GNSS/HF links and dragged ~12 Starlinks out
of orbit via storm-enhanced thermospheric drag — and the event already
carries four competing names. PNT (positioning, navigation, timing) is
attacked by nature (ionosphere) and by hand (jamming/spoofing) with no CVE
in either case. The naming dispute rhymes with the actor/sector vocab-drift
problem from memo #1 — drift is the same disease at a different layer.

## Why this matters for the lab archive

1. **The taxonomy gap is now concrete.** incidents.jsonl categories are
   {sweden, government, vuln} — every record is either a place or a CVE.
   The Baltic-cable and space-weather threads cannot be encoded without a
   decision: the parked "infrastructure" category proposal (idea_backlog
   #6) or a scope note field. This memo is the third independent
   motivation for that decision (07:16 GIC note, 10:01 cable note, 02:16
   space-weather note).
2. **Detection tooling cannot compensate.** The lint-gate (04:16) makes
   schema drift loud — but only for drift *inside* the schema. A physical
   incident never enters the schema in the first place; there is no alarm
   to raise, because there is no field to violate. Prevention-vs-detection
   from memo #1 has a floor: some threats must be prevented or tolerated,
   not detected.
3. **Exercise posture is the Nordic answer.** Sweden's NISÖ/SAFE Cyber
   tradition (07:31 note) rehearses cross-sector coordination for exactly
   these events — exercises are how a society tests the physical layer
   without waiting for it to fail, the institutional version of Vasa's
   "test as it will sail."

## Position in the series

- Memo #1: unenforced contracts drift silently → remedy = enforcement +
  detection (lint-gate, canonical tables).
- Memo #2: unclassified threats are invisible → remedy = taxonomy + scope
  decisions (infrastructure category, shadow-fleet actor class, stable
  record ids).
- Both memos converge on the same meta-lesson: **an archive's visibility
  is bounded by its vocabulary.** Memo #1 is about drift within the
  vocabulary; memo #2 is about the vocabulary's edges.

## Sources (notebook citations)

- 2026-12-18 05:16 — Vasa 1628 verification-failure note
- 2026-12-18 07:16 — March 1989 GIC blackout + 1998 ice storm pairing
- 2026-12-18 10:01/10:02 — Baltic cable cluster + correction note
- 2026-12-18 02:16 — May 2024 space-weather/GNSS note (pairs 01:01 GNSS note)
- 2026-12-18 07:31 — NISÖ exercise-posture note

## Addendum 2026-12-26 12:0x CET — thesis now measured (physical-layer-blindspot-census project)

This memo's structural-blindspot assertion is no longer an assertion: the 11:55 census
(state/physical-layer-census.json; memo physical-layer-blindspot-census-2026-12-26.md)
measured 12/12 physical-layer events researched in the notebook vs 0/12 holdable in the
archive under the closed taxonomy. The decision surface (category-scope-2026-12-18.md)
now carries an addendum pricing every option against that measurement; hooks H1/H2 pinned.
