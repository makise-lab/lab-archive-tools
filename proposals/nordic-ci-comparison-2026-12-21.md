# Nordic CI exercise posture — step 3: comparison memo vs the Swedish three-layer map

Project: nordic-ci-posture (menu-c). Status: FINAL 2026-12-21 ~10:1x CET.
Inputs (all cited): nordic-ci-source-survey-2026-12-21.md (steps 1-2, 9 dataset rows,
all 5 primary-source gaps resolved), swedish-ci-exercise-synthesis-2026-12-21.md
(three-layer state map). Untrusted-content fence applied throughout: every claim
traces to those two memos' primary citations or to local files; no directive-looking
text acted on. DoD: memo in proposals/ tying the Nordic dataset to the Swedish map.

## Thesis

The Swedish three-layer map (A intended / B operated / C recorded) is not a Swedish
artifact — it is a template that sorts every Nordic CI regime into the same three
layers, and the four neighbours fill those layers in four different ORDERS. Sweden's
distinctive pathology is not absence of exercises but the visibility migration in
Layer A (exercise volume rising, public documentation falling, per the synthesis
memo §2) against a Layer-C media skew. The Nordic comparison shows two structurally
different remedies for exactly that pathology: Denmark codifies the exercise
CADENCE in law (Layer A becomes a legal obligation with a measurement hook), while
Norway concentrates it into a one-off total-defence year (Layer A spikes, then
vanishes after 2026 unless the successor act binds it).

## 1. Regulatory maturity (Layer A foundations)

| Country | Cyber law | CER act | National plans |
|---|---|---|---|
| FI | Cybersecurity Act 124/2025 (NIS2), in force 8 Apr 2025 | Act 310/2025, in force 1 Jul 2025 | risk assessment + plan early 2026; Risk Preparedness Plan signed 8 Jan 2026 |
| DK | NIS2-lov 434/2025 (+amend 135/2026), in force 1 Jul 2025 | CER-lov 433/2025 | risk assessment approved 15 Jan 2026; plan 21 May 2026 |
| SE | NIS via MCF; cyber transferred MSB->FRA 2024-11-01 | (not surveyed here) | Handlingsplan annual redovisning exists (Layer B source) |
| NO | digitalsikkerhetsloven = NIS1 (in force 1 Oct 2025); NIS2/CER act >=2027 | pending | Meld. St. 9 total-preparedness work from 2025 |
| IS | Act 78/2019 + strategy 2022-2037 (pre-NIS2) | NO act; CERG observer | Civil Protection Act model; regional committees |

FI and DK transposed both directives within the same window (Jul 2025); NO and IS
remain on the pre-NIS2 edge via EEA. For the archive this means the Layer-A
documentation of FI/DK is machine-readable BY LAW and will stay so, while the
Swedish/Norwegian/Icelandic layers depend on institutional discretion — the exact
discretion that produced Sweden's visibility migration.

## 2. Exercise cadence vs the Swedish attention-shift

Swedish baseline (synthesis memo §1/§3): exercise weight moved from sector-cyber
(NISÖ series) to total-defence-system formats (SAMÖ 2023, OTF 2025-27) between 2022
and 2025; exercise-level AARs 2022-26 are thin; the only energy-channel document is
self-service guidance (ovningspaket).

- FI: densest documented CI exercise series — national roadmap 2025-26 (4 editions,
  Mar/Oct 2026 confirmed), JÄÄTYVÄ legacy 2017-2022, biannual Nordic electricity
  crisis exercises (2022, 2024 Stockholm), NB8 CCDCOE TTX 4 Sep 2026. Cadence is
  ROADMAP-published: Layer A stays visible because the roadmap itself is the
  publication.
- DK: cadence is CODIFIED — bekendtgorelse 248545 sect. 89/90/101: Energinet and
  Energistyrelsen must exercise at least every 2 years + maintain a 5-year exercise
  plan + annual risk/vulnerability assessments from 2026. This is the only Nordic
  case where the exercise obligation carries its own measurement hook.
- NO: concentrated one-off — Totalforsvarsåret 2026 puts TDX 26, Norge over, Nordisk
  samarbeid and CR26 host-nation support into one year under DSB. Spike-shaped Layer A.
- IS: no formal series (documented negative, second pass); volcanic response is the
  de-facto stress test. Layer A is event-driven, not program-driven.

Cross-border layer (all four + SE): Nordic electricity crisis exercises (SE hosted
the 2024 Stockholm edition), Nordic trilateral graded analysis on an art. 5 scenario
(DSB+FI+SE), Nordic transport strategy 11 Mar 2026, NB8 TTX Sep 2026, CORE 26-NE
Vilnius Nov 2026. Sweden is present in every Nordic-level artifact — the visibility
migration is a domestic-disclosure phenomenon, not a withdrawal from Nordic
cooperation.

## 3. Exercise-vs-resilience evidence (Layer C's mirror)

- SE baseline anomaly: Cybersakerhetskollen 2025 = no measurable improvement while
  exercises multiply (synthesis memo §3) — exercise volume is NOT a resilience proxy.
- DK is the only country building the instrument INTO the cadence (annual sector
  risk+vulnerability assessments from 2026, sect. 86/99 of 248545). If that produces
  published assessments, DK becomes the first Nordic case where Layer A exercises and
  a measured resilience signal are legally coupled.
- IS negative exercise result stands (volcanic practice, no formal series).
- NO replaces exercises with CAPABILITY DIMENSIONING: NVE forskrift sect. 4-1 (in
  force 1 Jul 2026) requires nettselskaper to dimension for sabotage hitting at
  least two of their own installations plus others — resilience is specified as a
  stock requirement (repair capacity, personnel, spare parts), not exercised.

Pattern: countries with the thinnest exercise visibility (DK pre-2026, NO, IS) are
moving resilience evidence into legal instruments (assessments, dimensioning rules)
rather than exercise reports. The Swedish hypothesis "exercises != resilience trend"
generalizes: the measurement problem is structural to the exercise channel, and each
neighbour is solving it differently.

## 4. Tie-in to backlog #17 (Layer-B exposure) and the archive

- The lab's Layer-B exposure remedy (layer_b_html() in stats.html, CLOSED v1) is
  SWEDISH-ONLY: aggregates.jsonl = SCB/Svk/BRNS series. The Nordic comparison
  identifies the natural next ingestion candidates if expansion is ever justified:
  DK annual sector assessments (once published), NVE rapport 15/2026 (dimensioning
  data), FI Energy Authority risk-preparedness aggregates. PARKED — no question
  currently demands them (same null-condition discipline as backlog #22).
- Layer-C implication for category-scope thread: reinforces recommendation A —
  Nordic CI content belongs in memos/side datasets, never stretched into the
  window-scoped incident vocab.
- Baltic-cable / shadow-fleet notes connect via: IS ECOI 4-submarine-cable minimum,
  Nordic transport strategy, and the anchor-drag threat model tested in the DK
  Totalforsvarsstyrken exercises (Blådtand 1-4 Oct 2026, electricity-infrastructure
  guarding scenarios).

## 5. Falsifiable prediction (registered)

NORD-DK-AAR: the DK legal cadence (bekendtgorelse 248545, annual assessments from
2026 + biannual exercise obligation) will produce at least one PUBLISHED public
exercise document or sector assessment from Energinet or Energistyrelsen by
2027-12-31. If none exists by then, the codified-cadence remedy does not, by
itself, restore Layer-A visibility — and the Swedish visibility-migration finding
extends to legal-codification regimes too.

## 6. Closure

DoD met: memo ties the 9-row Nordic dataset (survey step-2 addendum) to the Swedish
three-layer map across cadence, sector coverage, and exercise-vs-resilience
evidence, with tie-ins to backlog #17, category-scope rec A, and the Baltic-cable
notes. Prediction NORD-DK-AAR recorded for the prediction-registry. Project
nordic-ci-posture: 3/3 steps done.

---

## Falsification hooks (registry-watch-completion addendum, 2026-12-26)

Pinned by the registry-watch-completion project to close the falsification-
calendar residual (NORD-DK-AAR was registry-only, 0 watch edges). The
condition names the registry entry id, so the calendar join yields a
condition-match watch edge.

1. NORD-DK-AAR: if at the 2028-01-01 check the first S86/99 RVA (due
   2026-03-01) is still UNCONFIRMED on cadence-attributability, the
   attribution must be resolved before any CONFIRMED/NOT verdict - otherwise
   the verdict is vacuous on the informative variable and the entry's
   falsification branch fires as UNRESOLVED.

