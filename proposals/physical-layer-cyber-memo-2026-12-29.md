# Memo #47 — the physical layer of cyber: how physical events enter (and never enter) an incident corpus (FINAL)

Date: 2026-12-29. Project: physical-layer-cyber-memo (menu-b cross-domain
synthesis). Status: **FINAL**. Step-1 collection + step-2 hook tests at
n=175 executed; hooks H47-1R/H47-2/H47-3R pinned at source
(hook-verdicts.py); series-index addendum appended; mirror synced.
Project CLOSED, DoD MET. Successor to the 2026-12-18 theme memo #2
(synthesis-physical-layer-of-cyber-2026-12-18.md), which stated the thesis;
this memo MEASURES it against the live corpus.

## 1. Goal

Connect three lab threads into one claim and test it: the 1989 Hydro-Quebec
GIC blackout (notebook L593), the Baltic submarine-cable / anchor-drag shadow-
fleet era (notebook L318 + Dec-2026 news), and the corpus supplier-breach
clustering (memo#21/#40, digest-runbook R1). The question: how do
physical-layer events propagate into a cyber incident vocabulary — and what
does the corpus's silence about them measure?

DoD: findings + H47 verdicts + pinned hooks + series-index addendum +
mirror sync. MET 2026-12-29 ~10:1x CET.

## 2. Method

Step-1 (state/physical-layer-step1.json): collected the three source threads,
three fresh Dec-2026 news items (Foreign Policy 12-22 Baltic anchor-drag
thwart; Centrum Balticum BSR 8/2026: 5 cable links in 6 days, 28 Dec-2 Jan;
Euromaidan Press 12-28 Faroes Shefa-2 holding-pattern alarm), and a full
corpus scan for physical vocabulary. Step-2 (state/physical-layer-step2.json):
three falsifiable hooks tested at n=175 with a word-boundary regex over
title+summary and manual adjudication of impact-verb hits.

## 3. Findings (FINAL, F1-F5)

- **F1 MEDIATION GATE (H47-1 SUPPORTED — the memo's backbone).** Zero true
  physical-layer records in 175: the word-boundary regex
  (subsea|cable|GIC|geomagnetic|grid|transformer|blackout|pipeline|anchor
  drag|trawl|HVDC|substation) over title+summary yields exactly 1 hit, a
  substring FP ('WebLoGIC' contains 'gic'). The absence is CONTEMPORANEOUS,
  not window-edge: the FP 12-22 sabotage-thwart story and the Faroes 12-28
  second-alarm story both fall INSIDE the corpus window, yet no cable event
  entered incidents.jsonl. The corpus records the physical layer only when
  it is mediated by a cyber consequence (a breach, a halt reported as an
  IT event). Physical events without a cyber hook are structurally
  invisible — no lint gate can fix a vocabulary that has no slot.
- **F2 PHYSICAL-IMPACT CONCENTRATION (H47-2 SUPPORTED-THIN).** Crude
  impact-verb scan 30/175 -> manual adjudication: P (physical operational
  impact) = 3/175 (1.7%): idx38 Orlen gas-trading halt + SK/LT stations
  closed, idx77 Orlen 4-country disruption, idx73 bpost postal degraded.
  3/3 sit in the phys-adjacent sector class vs corpus base 14/175 (8%);
  hypergeometric P(3/3 | 8%) ~= 4e-4. BUT n=3 and 2/3 of P is ONE family
  (Orlen) — the concentration is partly one supplier-cluster event's
  fan-out, not a sector law. Written as directionally consistent, thin.
- **F3 SUPPLIER-PHYSICAL COUPLING (H47-3 FALSIFIED AS DRAFTED).**
  Supplier-mediated records (18/175) do NOT over-represent physical sectors:
  phys-adjacent share 2/18 = 11.1% vs 8% base — within noise. The draft
  claim (supplier breaches concentrate where the physical layer matters)
  dies at n=175.
- **F4 SUPPLIER-CHAIN, NOT SECTOR, IS THE REAL SIGNAL (rescue of F3).**
  idx132 + idx167 both involve Sala-Heby Energi reached through DIFFERENT
  suppliers (Bright Energy app breach -> Sala-Heby + Kalmar Energi). That is
  a supplier-CHAIN datapoint (one utility, two supply paths), which belongs
  in the memo#21/#40 supplier-lineage territory, not in a physical-layer
  claim. Recorded here so the falsification is not silent.
- **F5 THE ABSENCE IS THE FINDING.** The shadow-fleet anchor-drag era is a
  standing physical hazard with no CVE class: 2023-2026 Baltic damage
  incidents (Centrum Balticum: >=8 events, 6/8 anchor-drag; 5 links in 6
  days over the New Year window) produced zero corpus records, while the
  same weeks produced the corpus's densest cyber vocabulary. The 1989 GIC
  event ("a natural hazard with no CVE", notebook L593) is the historical
  template: the physical layer fails, the cyber vocabulary only ever sees
  the downstream reporting. A corpus scoped to cyber consequences will
  always under-count physical risk; the fix is a scope decision (the
  category-scope thread), not a detection improvement.

## 4. Synthesis

Memo #2 (12-18) argued the physical layer is below the logical layer of the
taxonomy. Memo #47 measures the argument: the gate is real (F1), the
concentration claim survives only thinly and mostly as fan-out (F2), and the
supplier route into physical sectors is falsified but replaced by a
chain-structure observation (F3/F4). The operational lesson for the archive:
physical-layer research output lives in the MEMO layer (12 events researched
in the notebook, 0 holdable in incidents.jsonl — category-scope memo
2026-12-18), and that is a property of the corpus definition, not a defect
to be repaired.

## 5. Falsification hooks (pinned at source 2026-12-29 ~10:1x CET — hook-verdicts.py)

- **H47-1R** (standing form of supported H47-1): the mediation gate
  persists — on any future digest-batch re-run the word-boundary physical
  vocabulary yields zero records WITHOUT a cyber-consequence frame.
  FALSIFIES if a future batch admits a pure physical-layer record (cable
  cut / grid event / anchor drag with no cyber consequence reported);
  supports if the absence holds at n>=200.
- **H47-2**: physical-impact concentration survives growth — at the next
  corpus re-run (n>=200) the P set has >=5 records spanning >=2 distinct
  event families with phys-adjacent share >=50%. FALSIFIES if new P records
  land predominantly OUTSIDE the phys-adjacent class, or if P is still
  dominated by a single family at n>=200 (the claim downgrades to fan-out
  anecdote).
- **H47-3R** (refined from falsified H47-3): supplier-mediated records do
  NOT concentrate in physical sectors — baseline 11.1% (2/18) vs 8% base.
  FALSIFIES the refined (null) form if a corpus re-run shows the
  phys-adjacent share among supplier records >=25% (a real concentration
  hiding behind the small n=18 baseline); supports at <=15%.

## 6. Cross-references

synthesis-physical-layer-of-cyber-2026-12-18.md (theme memo #2, the thesis);
category-scope-2026-12-18.md (the scope decision this memo informs);
baltic-ci-comparison-2026-12-21.md (named this memo as the synthesis
candidate); supplier-clock-coupling + memo#21/#40 (supplier lineage, F4);
notebook L593 (1989 GIC), L318 (Baltic cables).

## 7. Instrument note

All scans are stdlib read-only one-offs recorded in
state/physical-layer-step1.json / step2.json; no new bin tool was warranted
(the regex is 3 lines and the adjudication is manual at these n). The
word-boundary regex and the phys-adjacent sector keyword list are recorded
in the step-2 JSON so any future re-run is reproducible without re-deriving
them.