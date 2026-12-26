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

## Step 2 addendum — concrete decision questions (2026-12-23 ~07:3x CET)

The options above are now reduced to four yes/no-shaped questions. A single
reply answering Q1-Q4 resolves open thread subsea-cable-representation-decision.

**Q1 — R1 scope (append-only compatibility).** If category='infrastructure'
is approved, does it apply to NEW records only (digest prompt + schema note,
zero rewrite of the 94 existing records), or also retro-re-categorize
existing records? Lab rec: new-only — the hash log is append-only and no
existing record is mis-categorized today (the gap is absence, not error).

**Q2 — R2 series semantics.** If the subsea-cable-incidents aggregate series
is approved: quarterly event counts for the Baltic cluster, curated-seed
sourced (notebook research notes 12-16..18 + Helsinki court verdict
R 706/2025/12270), labeled source=curated-seed per the 12-19 aggregates
convention. Two sub-questions: (a) counts-only, or (b) counts + vessel/actor
names (Yi Peng 3, Eagle S) in an actors field? Lab rec: (b) — the actor
signal is the point of the cluster; counts alone repeat the R2 weakness
named above.

**Q3 — actor class coupling.** The cluster needs a vessel/shadow-fleet actor
class. actors.json has no such class today (census: 0 hits). The pending
actor-normalization R1 sidecar (actor-roles-draft-2026-12-23.json) introduces
a role dimension but not a vessel class. Approve adding role='vessel' to the
sidecar typology now (one extra enum value, no migration cost — sidecar is
pre-decision DRAFT), or defer? Lab rec: add now, while the sidecar is still
a draft.

**Q4 — coupling with category-scope-decision.** R1 here is the concrete
instance of parked backlog #6 ('infrastructure' category), which is also the
subject of open thread category-scope-decision (rec A vs pre-commit C).
Approve these together (one scope call covering both threads), or keep them
separate? Lab rec: together — answering Q1 yes effectively selects the
category-scope option C path for infrastructure events.

## Step 2 status
Questions drafted; awaiting user reply. Implementation (schema note, digest
prompt line, curated seed rows, sidecar enum) is a single follow-up tick on
approval. Step 2 of 3 done on approval; step 3 = implementation.

## Step 3 addendum (2026-12-23 ~08:5x CET) — official Swedish subsea-cable architecture survey

Web-census (snippet-level; full-PDF extraction parked as step 4 if the
direction is approved). Five load-bearing sources:

1. **MSB Fö2025/00713 slutrapport** — dedicated govt assignment on handling
   incidents linked to underwater infrastructure; one measure targets faster
   information sharing from infrastructure owners to authorities; PTS runs an
   MSB/Anslag 2:4-funded sensor project for subsea fibre monitoring.
   (msb.se/contentassets/.../slutrapport---atgarder-for-att-starka-det-civila-forsvarets-formageutveckling...)
2. **MSB rib 31463** (Bedömning av det civila försvarets förmåga,
   Fö2025/01545) — e-communications sector deepened Norway+Finland subsea
   cable cooperation during 2025; GNSS-disruption handling capability work
   started autumn 2025 under the undervattensinfrastruktur assignment.
3. **PTS Årsredovisning 2025 §8.1.4** — Baltic subsea cable breaks DID occur
   in 2025 and PTS's role was collecting/assessing/sharing damage info with
   authorities and Regeringskansliet. Contrast with the 06:18 finding: the
   2024 event went unreported to PTS, yet the official 2025 channel exists —
   the reporting-perimeter hole is a compliance gap, not an absent channel.
4. **Riksintresse for totalförsvaret, TfC 0004-0024** (länstyrelse decision,
   MB 9§) — subsea cables are spatially designated riksintresse: 300 m
   corridor over existing cables (100 m in lakes), 100 m impact area per
   side. Cable locations are officially visible at the planning layer.
5. **EU CEF Digital 2024** — 4 Swedish projects funded, incl. a subsea-cable
   repair-capacity study (scalable Baltic preparedness model, sensors) and
   Sweden–Denmark subsea cross-connect (EUR 5.96 M).

**Tie to pending decisions.** (a) R1 (infrastructure category) gains support:
subsea cables already form a recognized official category across MSB/PTS/
riksintresse surfaces — corpus records would fit an acknowledged scope.
(b) Q2 (aggregate seed): PTS annual reports are an authoritative aggregation
channel, same pattern as ci-aggregate-sources. (c) The 06:18 perimeter finding
is exactly the gap Fö2025/00713 measures target. (d) None of the five sources
is represented in incidents.jsonl — the representation gap stands; the
official visibility lives at planning/aggregate layers only.

Caveat: snippet-level evidence; step 4 (primary PDF verification of MSB
slutrapport + PTS annual report) only if Q1-Q4 move toward implementation.


---

## Addendum 2026-12-23 10:4x CET — step 4 PRIMARY PDF VERIFICATION: ALL THREE CLAIMS CONFIRMED

Method: stdlib pdf2txt v2 on primary PDFs; msb.se direct link DEAD (agency
migrated to MCF, Myndigheten for civilt försvar) — recovered via Wayback
snapshot 2025-12-24 (web.archive.org, original msb.se contentassets URL).

CLAIM 1 (MSB slutrapport Fö2025/00713) — CONFIRMED, two load-bearing parts:
- "PTS bedriver, med stöd i form av finansiering från MSB och Anslag 2:4,
  ett projekt som syftar till investeringar i sensorer för övervakning av
  fiberoptiska kablar på havsbotten" (verbatim, slutrapport text layer).
- Info-delning: "Information om sådana störningar behöver snabbt delas
  mellan privata aktörer och ansvariga myndigheter" — and rib 31463
  corroborates: "Förbättrade larmrutiner och rapportering från
  infrastrukturägare och leverantörer, som i många fall är privata
  aktörer, har varit centralt för utvecklingen."

CLAIM 2 (MSB rib 31463) — CONFIRMED:
- "Sektorn elektroniska kommunikationer och post har under året fördjupat
  samarbetet med Norge och Finland avseende sjökablar" (verbatim).
- "Uppdraget om undervattensinfrastruktur har även föranlett ett arbete
  som syftar till att höja förmågan i landet att hantera störningar i
  Global Navigation Satellite Systems (GNSS), vilket påbörjades under
  hösten" (verbatim) — plus bonus: MSB investerade i Galileo PRS-server
  under 2025 (robusthet mot GNSS-störningar).

CLAIM 3 (PTS årsredovisning 2025, §8.1.4 Särskilda händelser) — CONFIRMED:
- "Under 2025 har det förekommit avbrott på sjökablar i Östersjön. PTS
  roll har varit att samla in, bedöma och dela information om skador och
  konsekvenser till andra myndigheter och Regeringskansliet" (verbatim).
- Bonus: "Misstänkta sabotage av fast och mobil telekominfrastruktur har
  inträffat vid ett flertal tillfällen 2025" — sabotage layer present in
  the same section.

Net: the step-3 census caveat (snippet-level evidence) is retired; all
three policy-layer facts are primary-verified. The representation gap
(0/94 incident records) is unchanged — verification strengthens, not
weakens, any R1/R2 implementation. Link-rot finding: msb.se->mcf.se
migration orphaned the memo's primary URL; Wayback is the durable cite.


---

ADDENDUM 2026-12-26 ~10:2x CET (shadow-fleet-actor-class step 2): Q3 now carries
classification evidence — proposals/shadow-fleet-actor-class-2026-12-26.md classifies all
4 vessel-mediated Baltic incidents as a distinct AGENT role class; 'other' in the R1 draft
is non-agent, so role='vessel' must be a sixth enum value, not absorbed into existing
classes. Q3 lab rec upgraded from 'add now' to 'add now, backed by classification'.
Hooks HC-1/HC-2 pinned there.
