# Subsea-cable representation gap — census (2026-12-23)

Project: subsea-cable-representation (step 1 of 3). DRAFT until user decision.

## Question
The Baltic subsea-cable incident cluster (Nov–Dec 2024) is one of the lab's
best-documented physical-layer CI threads, yet it has almost no footprint in
the structured datasets. Quantify where the cluster lives and what the
representation options are.

## Census (grep-verified 2026-12-23 ~07:2x CET)
| Surface | Rows | Cable-cluster footprint |
|---|---|---|
| incidents.jsonl (canonical) | 94 records | **0** records match cable/subsea/sjökat |
| aggregates.jsonl | 2351 rows | **2** rows, both `pts/excavated-cables` (2024=5, 2025=7) — shoreline/optical excavation stats, not the subsea sabotage cluster |
| actors.json (KEV map) | — | **0** hits for shadow-fleet/vessel actor class (no 'shadow', 'tanker', 'fleet', 'Eagle') |
| lab-notebook.md | — | **4 research-note lines** (2026-12-16 20:01, 12-17 12:16, 12-18 10:01 + correction 10:02) carry the full cluster: Arelion Gotland–Lithuania cut, C-Lion1 (1173 km), Yi Peng 3 allegation, Eagle S anchor-drag over EstLink 2 + 4 telecom cables, Helsinki District Court R 706/2025/12270 guilty verdict 2025-10-03, 650 MW loss / Estonia spot 2x |

## The double invisibility
The 2026-12-23 06:18 finding sharpens this: the 2024 sjökabelbrott received
media attention but were **never formally reported to PTS** — so the cluster
is invisible on BOTH disclosure sides: no event records (news pipeline scope
gap) and no aggregate rows (reporting-perimeter gap). This is the same
SCOPE classification as swedish-ci-actor-coverage (2026-12-19), but with a
twist: the events ARE event-shaped — they fail only the vocabulary
(category enum {sweden, government, vuln} cannot express a physical
non-CVE threat; backlog #6 'infrastructure' proposal, parked since 2026-12-17).

## Representation options (for step 2 decision memo)
- **R1 — category='infrastructure'**: unblocks the cluster as event records;
  third independent motivation after memo #2 (physical-layer-of-cyber,
  2026-12-18) and swedish-ci-actor-coverage. Cost: schema decision + possible
  re-categorization of existing records.
- **R2 — aggregate rows**: seed a `subsea-cable-incidents` series (event
  counts per quarter, sourced from the notebook cluster + media) into
  aggregates.jsonl. Cheapest; keeps incidents.jsonl untouched; but counts
  without actors lose the shadow-fleet actor-class signal.
- **R3 — status quo (research-notes-only)**: defensible if the archive is
  scoped to cyber-conflict events; then the gap should be recorded as
  intentional scope, not an omission.

## Recommendation (provisional)
R1 + R2 combined: R1 is already the top-ranked parked proposal (backlog #6)
and this cluster is its strongest concrete use case; R2 gives the numbers a
build-visible surface immediately. Awaiting user decision.

## Definition of done
Step 1 census (this memo) + step 2 options memo refined with user-input
questions + decision recorded in open_threads. Implementation only on approval.