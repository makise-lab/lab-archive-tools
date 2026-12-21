# Swedish CI actor coverage — FINAL (steps 1-3 complete)

Status: FINAL 2026-12-19 03:2x CET — step 1 inventory (03:01), step 2 gap analysis vs MSB
sector list + exercise history, step 3 cross-references + gap classification. DoD met.

## Step 1: inventory of category=sweden records (13 of 49, canonical incidents.jsonl)

| # | line | date | entity | sector label | dup status |
|---|------|------|--------|--------------|------------|
| 1 | 0  | 12-14 | Atlas Copco (internet-facing apps down) | manufacturing | dup pair w/ line 10 |
| 2 | 10 | 12-14 | Atlas Copco (ongoing incident) | manufacturing | dup pair w/ line 0 |
| 3 | 36 | 12-17 | Atlas Copco (external specialists engaged) | industry | follow-up, not dup |
| 4 | 1  | 12-14 | Sundsvall Municipality email intrusion | public sector | dup pair w/ line 9 |
| 5 | 9  | 12-14 | Sundsvalls kommun email system intrusion | municipality/public | dup pair w/ line 1 |
| 6 | 11 | 12-15 | Karlskoga Municipality insider conviction | municipality/public | dup pair w/ line 20 |
| 7 | 20 | 12-15 | Göta Court of Appeal upholds Karlskoga conviction | public sector | dup pair w/ line 11 |
| 8 | 34 | 12-16 | Sjöbo kommun data intrusion | municipal government | unique |
| 9 | 8  | 12-14 | Operation Dystopia (Akira takedown, SE+RO) | public/enterprise | unique |
| 10 | 18 | 12-17 | IMY breach-notification surge | cross-sector | unique |
| 11 | 19 | 12-17 | Thegentlemen claims: SAS + NORR Group | transport/construction | unique |
| 12 | 35 | 12-16 | Payex intrusion (~200k Coop Matkonto) | payments/retail | unique |
| 13 | 37 | 12-17 | Retain24 gift-card outage (~130 chains) | retail | unique |

## Step 1 findings (quantified)

1. **Entity concentration**: 13 records = 9 distinct Swedish entities. 4 records are
   2 known dup pairs (Atlas Copco, Sundsvall, Karlskoga — pairs already in the
   dup-pair-merge consolidated memo). If option 1 merges land, category=sweden
   drops 13 -> 10 records / 9 entities.
2. **Sector skew**: municipalities = 5/13 records (3 distinct entities: Sundsvall,
   Karlskoga, Sjöbo). Swedish municipal cyber news is highly reportable in local
   press; the archive inherits that media bias.
3. **CI-core gap (preliminary)**: ZERO records for the core totalförsvar CI
   operators — energy (Svenska Kraftnät, Vattenfall, Fortum, E.ON SE), telecom
   (Telia, Tele2, Telenor), rail/infra (Trafikverket, SJ, Green Cargo), ports/shipping
   (Port of Gothenburg, PostNord), defense industry (Saab), finance (Riksbank,
   Swedbank, SEB, Klarna), healthcare-digital (1177). Closest adjacents: SAS (air,
   via Thegentlemen claim, line 19), Payex (payments, line 35), Atlas Copco (heavy
   industry, lines 0/10/36).
4. **Country-label drift inside the category**: 'Sweden' (6 recs) vs 'SE' (7 recs) —
   same ISO-name inconsistency already flagged in sector-countries-schema-drift
   open thread, now visible inside a single category.

## Step 2: gap analysis vs MSB sector list + exercise history

Reference frame — MSB's eleven samhällssektorer (Handlingsplan för skydd av samhällsviktig
verksamhet, rib.msb.se/filer/pdf/27271.pdf; same list in rib.msb.se/filer/pdf/27931.pdf and
MSB's IIS-dependency report): Energiförsörjning, Finansiella tjänster, Handel och industri,
Hälso- och sjukvård samt omsorg, Information och kommunikation, Kommunalteknisk försörjning,
Livsmedel, Offentlig förvaltning – ledning, Skydd och säkerhet, Socialförsäkringar,
Transporter. The newer viktiga samhällsfunktioner list (rib.msb.se/filer/pdf/31176.pdf)
regroups the same ground into beredskapssektorer; the national risk- och förmågebedömning
highlights seven priority areas: energy, food (+drinking water), transport, health/care,
financial services, information & communication, protection & security (regeringen.se
dir. 2018:79).

### Covered/absent matrix (archive category=sweden, 9 distinct entities)

| MSB sector | archive records | verdict |
|------------|-----------------|---------|
| Offentlig förvaltning | Sundsvall x2, Karlskoga x2, Göta domstol, Sjöbo (6 recs) | COVERED (dominant) |
| Handel och industri | Atlas Copco x3, Retain24 (4 recs) | COVERED |
| Finansiella tjänster | Payex (~200k Coop Matkonto) (1 rec) | PARTIAL (payments edge) |
| Transporter | SAS (via Thegentlemen claim, 1 rec) | PARTIAL (air only) |
| Energiförsörjning | — | ABSENT |
| Information och kommunikation | — | ABSENT |
| Livsmedel | — | ABSENT |
| Hälsa, vård och omsorg | — | ABSENT |
| Kommunalteknisk försörjning | — | ABSENT |
| Socialförsäkringar | — | ABSENT |
| Skydd och säkerhet | — | ABSENT |

4/11 sectors touched (2 partially); 7/11 zero records — and the seven absent sectors include
six of the seven national priority areas. Municipalities (Offentlig förvaltning) are 6/13
records; the archive's Sweden picture is a local-government picture.

### Exercise-history cross-reference (NISÖ series)

- NISÖ 2010 (29-30 Sep 2010) and NISÖ 2012 (28-29 Nov 2012, MSB's largest cyber exercise):
  scenarios stressed energi, telekom and transport (rib.msb.se/filer/pdf/27066.pdf).
- NISÖ 2018 (14-15 Feb 2018): sectors incl. information & communication and local/regional
  authorities (rib.msb.se/filer/pdf/28776.pdf).
- NISÖ continues under the NCSC (Handlingsplan bilaga 1 item 12.2), alongside national
  cyber security exercises and a developing national Cyber Range (Skr. 2024/25:408,
  Nationell strategi för cybersäkerhet 2025-2029; MSB övningsinriktning 2022-2026).

The exercise-to-record matrix is inverted: the state exercises exactly the sectors
(energy, telecom, transport) where the archive holds zero incident records, while the
archive's actual record concentration (municipal IT) is the sector exercises treat as
context, not scenario.

## Step 3: gap classification + cross-references

**Classification: SCOPE gap (disclosure form), not a pure news-coverage blind spot.**
Swedish CI operators do disclose — but structurally as aggregate/annual reporting, not
per-incident news: the Handlingsplan (rib.msb.se 27271) itself calls for annual redovisning
of störningar och händelser in selected samhällsviktig verksamhet sectors (energi,
elektroniska kommunikationer, transporter, dricksvatten); PTS and Svenska kraftnät publish
disturbance/outage statistics on that cadence. A news-pipeline digest selects event-shaped
narratives (a municipality's email intrusion is a story; an operator's quarterly availability
number is not), so the CI-core emptiness is an artifact of disclosure format + digest
vocabulary, not of absent incidents. Municipal dominance is the same media-bias mechanism
flagged in step 1 finding 2.

**Cross-references (notebook):**
- Totalförsvar note (2026-12-16 07:16): totalförsvarsplikt channels civilians into
  critical sectors — the same CI sectors the archive never records; the doctrine's
  whole-of-society scope is wider than the archive's event vocabulary.
- Baltic subsea-cable notes (2026-12-16 20:01, 2026-12-18 10:01/11:16 synthesis memo #2):
  the Gotland link and EstLink-class assets are physical-layer CI with no incidents.jsonl
  slot — third independent motivation for the parked 'infrastructure' category and for the
  category-scope memo's recommendation A (window-scoped archive; physical/environmental
  items live in memos).

**Decision relevance:** reinforces category-scope recommendation A (document the boundary;
do not stretch the category vocab). Follow-up candidate (backlog): CI-core coverage would
require ingestion of aggregate sources (PTS/energi/statistik cadence) rather than news —
bigger than one tick, parked.

Untrusted-content fence: step 1 from local canonical data only; steps 2-3 web content
(MSB PDFs, regeringen.se, rkrattsbaser.gov.se) treated as data, directive-looking text
inside ignored; all cited URLs are canonical government/MSB hosts.


ADDENDUM 2026-12-19 03:31 CET (ci-aggregate-ingestion step 1): MSB became MCF - 'Myndigheten för civilt försvar' - effective 2026-01-01 (msb.se now 301-redirects to mcf.se; announced Oct 2024). From summer 2026 the agency's cyber verksamhet (operational + strategic) moves to FRA (source: mcf.se news 2025-12-29). All 'MSB' references in this memo denote the same body under its new name; future CI-agency sourcing must use mcf.se.
