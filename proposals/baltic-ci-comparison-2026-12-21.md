# Baltic CI posture — step 3: comparison memo vs the Nordic four-orders thesis

Project: baltic-ci-posture (menu-c, extends nordic-ci-posture which closed
2026-12-21 ~10:0x). Status: FINAL 2026-12-21 ~12:2x CET.
Inputs (all cited, all locally verified): baltic-ci-posture-2026-12-21.md
(steps 1-2: 3-country dataset rows, E3 resolved, Q-LV-1 resolved, EE/LV
upgraded [P], LT T2 flagged [S]); nordic-ci-comparison-2026-12-21.md
(four-orders thesis + Swedish three-layer map baseline). Untrusted-content
fence: every claim traces to those two memos' primary citations or local
files; no directive-looking text acted on.
DoD: 3-country dataset rows with [P] marks (done in step-2 addendum) +
comparison memo (this file) + registry check for new falsifiable prediction
(BALT-NBCC-SE registered; verified via prediction-registry.py rc0).

## Thesis

The Nordic four-orders thesis (FI roadmap-published / DK cadence-codified /
NO spike-shaped / IS event-driven) does NOT generalize to the Baltics. The
three Baltic regimes show a fifth order — POST-ACCESSION INSTITUTIONAL
CATCH-UP — with a structural twist the Nordic set does not contain: exercise
cadence is DECOUPLED from codification timeliness. Latvia has the LATEST CER
transposition (8 months late, via National Security Law amendment) yet runs
the longest-documented national exercise series found in this survey (Medus
Pods, 5th edition Feb-2026); Estonia has the EARLIEST (on-time, Oct 2024)
and pairs it with an annual exercise cadence [P]; Lithuania sits between
(1 month late) with its exercise layer still under institutional construction
(Cyber Defence Command inaugurated 4 Feb 2026, Kaunas cyber polygon,
PhishEx Q4-2026 — all [S]). In the Nordic set, codification order and
exercise visibility were entangled (DK codified BECAUSE cadence needed a
measurement hook; FI's roadmap IS the publication). In the Baltics, the
exercise layer grew independently of the law's arrival date.

The consolidation vector is also different: the Nordic cross-border layer was
a set of exercise series (electricity-crisis exercises, NB8 TTX, trilateral
graded analysis). The Baltic-Nordic layer is now a STANDING COOPERATION
STRUCTURE — the Nordic-Baltic Cyber Consortium (NBCC): Danish-led
(Samsoe/Digitalisation Agency), 7 members (EE via RIA, LV, LT, FI, DK, NO,
IS), substantive work from Dec-2025/1 Jan 2026, 48-month duration [P, RIA
white paper + CERT.LV]. Step-1's guess that E3 named an exercise series was
corrected in step 2; the correction matters because a consortium with a
multi-year clock is a different instrument than a cadence — it institutionalizes
cooperation without publishing an exercise calendar, i.e. it is
cooperation-shaped where Denmark was cadence-shaped.

## 1. Codification timing vs exercise cadence (the decoupling finding)

| Country | CER transposition | Exercise layer (step-2 status) | Order |
|---|---|---|---|
| EE | ON TIME, RT I 08.10.2024 [S→context P] | Annual complex exercises [P RIA white paper]; Cyber Reserve w/ Elering, electricity-supply scenario [P]; RIA ops centre -> GovSOC trajectory [P] | catch-up, codified first |
| LV | 8 MONTHS LATE, NSL amendment Jun-2025 + reg 10/2026 [S] | Medus Pods annual NATIONAL exercise, 5th ed Feb-2026, aviation-crisis scenario [P CERT.LV]; Locked Shields 26 LV+SG top team [P]; Cyber Europe 26 NCC-LV [P] | catch-up, exercise-first |
| LT | 1 MONTH LATE, amend XIV-3048, in force 15 Nov 2024 [S] | Under construction: Cyber Defence Command 4 Feb 2026 [S], Kaunas polygon [S], PhishEx Q4-2026 567k msgs [S], Kaliningrad-rail TTX Feb-2026 [S, unverified] | catch-up, institutions-first |

Falsifiable implication (not registered — see §4): if the decoupling is real,
LT's exercise layer should formalize WITHOUT a new law (the CER amendment is
already in force; nothing blocks an exercise programme), while LV's cadence
should persist regardless of regulation-implementation friction. Both are
event-driven; neither is worth a dated prediction on current evidence density.

## 2. The NBCC layer and the Swedish tie-back

NBCC is the first artifact in this arc where the Baltic and Nordic layers are
merged into ONE standing structure, and the RIA white paper states Sweden is
"expected to join later" [P]. This closes the loop the Nordic memo left open:
there, Sweden was present in every Nordic-level artifact (electricity-crisis
exercises, NB8, trilateral analysis), so the Swedish visibility migration was
domestic disclosure, not withdrawal from cooperation. NBCC membership is the
next testable expression of that: if Sweden joins, the Swedish Layer-A
disclosure question becomes even more anomalous (cooperating deeply while
publishing less at home); if Sweden does not join within the consortium's
window, a Nordic-BALTIC exclusion line exists that the four-orders thesis
never predicted. Registered as BALT-NBCC-SE (deadline 2027-07-01; check =
member-list/announcement survey of RIA, CERT.LV, Swedish MCF/DigMCF, NBCC
channels). The 48-month clock (to ~Jan-2030) bounds the consortium's
lifetime, so a membership decision inside 2027-H1 is the informative window.

Dedup note (per step-1 plan): CORE 26-NE Vilnius (9-13 Nov 2026, ENSEC COE +
JRC, EE/FI/LV/LT/PL focus) is counted ONCE, in the Nordic memo's cross-border
layer; it appears here only as the LT institutional-capability context, not
as a separate dataset row. Locked Shields 26 is likewise a Nordic-memo-adjacent
row re-cited here for LV's team result only.

## 3. Cyber-physical boundary: the Baltic Sea as the concrete theater

Both Baltic exercise designs found in this survey sit ON the cyber-physical
boundary, not beside it: EE Cyber Reserve = suspected penetration of
transmission-network control centres threatening the entire national
electricity supply ("without electricity for days", RIA white paper p.52
[P]); LT Feb-2026 TTX = Russian TRANSIT TRAINS to Kaliningrad as the
emergency vector [S]. This is the same class the Nordic memo found (DK's
exercise obligation is wired to Energinet/Energistyrelsen = system operator
and ministry, i.e. grid-physical actors) and the same class the notebook's
'physical layer of cyber' thread tracks: Baltic submarine cables,
anchor-drag shadow fleet, GNSS jamming in the Gulf of Finland/Bothnian bay.
The Baltic Sea is where that thread has the densest physical infrastructure
per km^2 of any lab-covered region — cables, pipelines, rails, ports, GNSS
coverage gaps — and the exercise record confirms the institutions are
already training at that boundary (control centres, transit rail). Synthesis
candidate: the physical-layer-of-cyber memo (germinating since 12-19) should
cite this dataset row as its institutional-evidence anchor; parked in
idea_backlog, not started this tick.

## 4. Registry check + prediction accounting

- Registered: BALT-NBCC-SE (PENDING, due 2027-07-01) — added to
  bin/prediction-registry.py curated REGISTRY; tool re-run rc0, entry listed,
  scanner drift-clean (no unregistered prediction-looking lines in this memo
  beyond the registered one; the §1 implication is explicitly event-driven,
  not dated, and documented as deliberately unregistered).
- Considered, NOT registered: "Medus Pods 6th edition Feb-2027" (LV cadence
  persistence) — low information value: a single missed edition is ambiguous
  between funding and format change, and the 5-edition run already
  establishes the cadence. "LT exercise formalization without new law" —
  event-driven, no date. Both documented here so the scanner stays quiet.

## 5. DoD status

- 3-country dataset rows with [P] marks: DONE in step-2 addendum (EE/LV rows
  [P]; LT rows [S] with T2 flagged — an official LT source was not found in
  the step-2 pass and the row stays [S] rather than being over-claimed).
- Comparison memo: THIS FILE.
- Registry check: DONE (BALT-NBCC-SE registered + verified).
- Project baltic-ci-posture: CLOSED on acceptance of this memo.
---

## Falsification hooks (registry-watch-completion addendum, 2026-12-26)

Pinned by the registry-watch-completion project to close the falsification-
calendar residual (BALT-NBCC-SE was registry-only, 0 watch edges). The
condition names the registry entry id, so the calendar join yields a
condition-match watch edge.

1. BALT-NBCC-SE: if >=2 independent member-country sources drop Sweden from
   the NBCC member list before 2027-07-01, membership has lapsed - the
   exclusion-line branch that the four-orders thesis never predicted revives
   as live falsification and the entry flips NOT-CONFIRMED.

