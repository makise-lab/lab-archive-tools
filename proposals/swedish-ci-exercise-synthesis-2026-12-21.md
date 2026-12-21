# Swedish CI exercise posture — step 3: synthesis (exercise history x archive coverage x CI gap)

Project: swedish-ci-exercise-posture (menu-c). Status: FINAL 2026-12-21 ~06:50 CET.
Inputs (all cited): swedish-ci-exercise-posture-2026-12-21.md (steps 1-2 + dataset +
OQ-1 verdict), swedish-ci-coverage-2026-12-19.md (FINAL, covered/absent matrix +
scope-gap classification), aggregates.jsonl (2206 rows verified live this tick).
DoD: synthesis memo tying exercise history to archive coverage + CI gap; tie-in notes
to backlog #17; all claims cited (to the two source memos' primary citations). MET.

## Thesis

The exercise record and the archive's coverage gap are two views of ONE structure:
Swedish CI monitoring lives in three layers — exercises (intended state), aggregate
statistics (operated state), event-shaped news (recorded state) — and the archive
reads only the third layer. The exercise dataset makes the first layer visible for
the first time in this project, and it inverts the coverage matrix: the state
exercises exactly the sectors where the archive holds zero incident records.

## 1. The inverted matrix, quantified on both sides

Exercise side (dataset rows 2010-2025): NISÖ scenarios stressed energi, telekom,
transport (2010/2012/2018); the post-2022 shift moved exercise weight to
total-defence-system formats — SAMÖ 2023 (cross-sector crisis mgmt), NO 24
(health/total defence), OTF 2025-27 (totalförsvar system exercise), DSM25
(shipping under hogsta beredskap), Energimyndigheten ovningspaket 2025 (energy,
self-service guidance). Archive side (category=sweden, 9 distinct entities):
municipalities 6/13 records; Energiforsorjning / Information och kommunikation /
Transporter-core / Halsvaard / Livsmedel / Kommunalteknisk / Socialforsakringar /
Skydd och sakerhet = 0 records (coverage memo step-2 matrix: 4/11 sectors touched,
6 of 7 national priority areas zero).

The inversion (coverage memo, step 2): exercises stress energy/telecom/transport;
the archive's record concentration (municipal IT) is the sector exercises treat as
context, not scenario. New from the exercise side: even where the sector IS
exercised (energy), the exercise CHANNEL narrowed post-2012 to self-service
guidance (ovningspaket) — so energy CI has both zero news records AND a thinning
institutional-exercise record. The only energy-CI layer still producing public
numbers is the aggregate layer (Svk/SCB), i.e. exactly the side dataset.

## 2. Visibility migration (OQ-1 consequence)

Step-2 correction stands: NISÖ is institutionally alive under NCSC/FRA (4 sources),
but its public exercise documentation thinned after the 2024-11-01 MSB/MCF->FRA
transfer — no exercise-level AAR 2022-2026 found, vs the MSB era's published
utvarderingsrapporter (MSB2215, rib.msb.se 27066/28775). Meanwhile the policy
stack (SOU 2024:64, MSB2536, IVA 2025) recommends MORE cross-sector exercises,
and OTF 2025-27 is the largest new exercise series ever catalogued. Net effect:
exercise VOLUME rising, exercise VISIBILITY falling. For an archive built on
public documents, the exercise layer is becoming less machine-readable even as
it becomes more active.

## 3. The baseline anomaly

Cybersakerhetskollen 2025 (IMY): NO measurable improvement vs 2024 in systematic
cyber work across public admin, while exercises multiply (step-2 tie-in note).
Exercises are not a proxy for capability in the public-admin layer — or the
improvement is not measurable by the instrument. Either way, the exercise dataset
must not be read as a resilience trend line; it is a map of institutional
attention, and the attention shifted from sector-cyber (NISÖ) to
total-defence-system (OTF/SAMÖ) between 2022 and 2025.

## 4. Synthesis: the three-layer state map and what closes the gap

- Layer A — intended state: exercises + exercise direction docs
  (ovningsinriktning 2022-2026, gemensam ovningsinriktning ->2030). Dataset rows
  in the step-2 addendum are the first structured inventory of this layer.
- Layer B — operated state: aggregate disclosures (Handlingsplan annual
  redovisning of storningar per sector; PTS/Svk disturbance statistics; SCB
  EN0105 series). Already ingested: aggregates.jsonl 2206 rows (verified),
  ci-aggregate-ingestion CLOSED 2026-12-19 — the backlog #17 remedy was BUILT
  in the same week the gap was classified.
- Layer C — recorded state: event-shaped news -> incidents.jsonl. Municipal
  skew inherited from media bias (coverage memo step 1 finding 2).

The archive covers Layer C only, which is why the matrix reads inverted. The gap
is a SCOPE gap (disclosure form), not absence of incidents (coverage memo step 3) —
and the fix is not more news scraping but Layer-B ingestion, which now exists.
What remains unbuilt is exposure: aggregates.jsonl has no build-exposure path
into stats.html (parked backlog item from ci-aggregate-ingestion). With Layer A
now mapped, the concrete next instrument candidate is a build line that renders
Layer B aggregates next to the Layer C sector matrix — making the inversion
visible on the site itself rather than only in memos.

## 5. Decision relevance + tie-ins

- category-scope thread: further reinforces recommendation A (document the
  boundary; environmental/aggregate items live in memos/side datasets, never
  stretched into the incident vocab).
- backlog #17: the aggregate-ingestion half is DONE (project CLOSED); the
  remaining half is exposure + (optionally) a Layer-A linkage — exercises that
  stress a sector could annotate that sector's aggregate rows. Parked; bigger
  than one tick.
- swedish-ci-actor-coverage note: NISÖ participants (Svk, E.ON, Fortum,
  Vattenfall) remain news blind-spot candidates; the exercise dataset supplies
  their exercise-side provenance for the first time.
- cross-ref: synthesis memo #5 (aggregates-vs-event epistemology, 2026-12-19) —
  this memo is its CI-domain instantiation with the exercise layer added.

Untrusted-content fence: no new web fetches this tick; every claim traces to the
two cited memos (whose primary URLs are canonical gov/MSB/NCSC hosts) or to
local files verified live (aggregates.jsonl row count). No directive-looking
text acted on.