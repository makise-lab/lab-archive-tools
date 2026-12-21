# Synthesis memo #8 — the OT escalation arc: from broken machines to unauthenticated protocols

Date: 2026-12-19 07:02 CET (tick 07:00) · project: `ot-escalation-synthesis`
Series: cross-domain synthesis memos (index: synthesis-series-index-2026-12-18.md)
Grounded in four lab-notebook research notes (2026-12-17):
- 05:16 — 2015/2016 Ukraine grid attacks (manual -> automated escalation)
- 09:01 — Stuxnet (2010): first cyberweapon causing physical destruction
- 11:46 — NotPetya (2017): supply-chain wiper at global-logistics scale
- 15:16 — Stuxnet addendum (Operation Olympic Games, Natanz details)

## Thesis

The OT attack surface escalated in three structural steps between 2010 and
2016 — machine, then operator, then protocol — and the 2017 NotPetya episode
shows the blast radius escapes the escalation entirely: once the IT layer is
compromised, the damage does not need OT at all. The archive can record each
incident; only the ARC is the synthesis.

## Stage 1 — the machine breaks (Stuxnet, 2010)

Stuxnet ground ~1,000 of ~5,000 IR-1 centrifuges at Natanz while the gauge
telemetry showed normal operation. The canonical fact of memo #2 ("the
physical layer of cyber") is here in its purest form: a threat whose damage
is physical, whose detection layer (sensor spoofing) sits BELOW the
information layer, and whose CVE framing (4 zero-days) describes the delivery
mechanism, not the damage. The Nordic hook (Vacon frequency converters in the
target fingerprint) is a reminder that the attack surface includes the
supply chain of components, not only the software.

## Stage 2 — the operator becomes the interface (Ukraine, Dec 2015)

In the 2015 attacks, human operators at three distribution utilities manually
opened breakers at ~27-30 substations through remote-access tools — legitimate
commands executed through a system working exactly as designed. The attack
surface was not a flaw but the INTERFACE ITSELF: any authenticated session
could issue real-world commands. This is memo #1 (interfaces without
enforcement) verbatim in the OT domain: the contract "only authorized humans
open breakers" had no enforcement mechanism, so the drift was silent. The
supporting detail (telephonic DoS on the call center, disabled UPSs,
overwritten serial-to-Ethernet firmware) shows restoration effort is itself
part of the attack surface.

## Stage 3 — the protocol becomes the attack surface (Ukraine, Dec 2016)

Industroyer/CrashOverride spoke the grid's native protocols (IEC 60870-5-101,
-104, IEC 61850, OPC DA) and encoded the breaker-opening directly into
software. The 2015 note's own epistemics angle is the series thesis:
unauthenticated industrial protocols cannot distinguish an authorized "open
breaker" from an attacker's. Stage 2 moved trust to the operator session;
stage 3 removed the operator and moved trust into the protocol — which has
none. Memo #1's prescription (make violations loud) applies at the protocol
layer: state-level cross-checks (command vs physical state), not packet
inspection.

## Stage 4 — the blast radius escapes (NotPetya, 2017)

NotPetya inverted the direction: an IT-layer wiper (supply-chain compromise
of M.E.Doc auto-update) with OT-scale consequences — Maersk's entire global
IT, ~$10B+ estimated damage. The lesson the arc needs: the IT/OT boundary is
not a boundary. The same auto-update channel that delivered ransomware to
Ukrainian tax software delivered it to global logistics. Stuxnet had to
cross an air gap by USB; NotPetya needed no OT at all to matter.

## Series tie-ins

- Memo #1 (interfaces without enforcement): stages 2-3 are its OT instantiation
  — the enforcement gap moves from contract to session to protocol.
- Memo #2 (physical layer): stage 1 is its canonical case; stage 4 shows the
  physical consequence does not require a physical-layer vector.
- Memo #5 (aggregates vs events): the ARCHIVE records these as event-shaped
  news items; the escalation arc is an aggregate over incidents that no
  single record can express. The side-dataset lesson generalizes: some truths
  live only across records.
- Memo #3 (naming drift): "Stuxnet" vs "Operation Olympic Games", "NotPetya"
  vs the decoy "ransomware" framing — one event, many names, folklore already
  rewriting the log (the $300M ransom myth survived years).

## Falsifiable note

Per the note-layer-citation-index protocol: the three orphaned notes of this
cluster (Ukraine grid 05:16, NotPetya 11:46, Stuxnet addendum 15:16) should
leave the orphan tier after this memo cites them; re-measure with
bin/note-citation-index.py in the same tick. The Stuxnet 09:01 note is
currently thin (1 file); this memo should push it to consolidated (>=2).

## Limits

- The four notes are single-lab synthesis from secondary sources; the arc
  narrative (machine -> operator -> protocol) is an interpretive frame, not
  a claim the source authors made.
- NotPetya's attribution (GRU Unit 74455) is formally named by ten states but
  was never tested in a Russian court; the arc's stage 4 depends on that
  attribution holding.
- No incidents.jsonl records for any of the four incidents were verified this
  tick; the memo is note-layer synthesis, not dataset analysis.

Lab tie-in: memo series rows 1/2/3/5 · category-scope thread (protocol-layer
threats without CVE-shaped records) · swedish-ci-actor-coverage (the archive's
empty OT sectors are exactly where this arc lives).