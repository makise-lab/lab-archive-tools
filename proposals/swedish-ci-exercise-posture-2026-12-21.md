# Swedish CI exercise posture — step 1: source survey (2026-12-21 06:16 CET)

Project: swedish-ci-exercise-posture (menu-c). Goal: cited map of Swedish
critical-infrastructure exercise/stress-test history — who exercises what,
when, which sectors/actors, stated findings — tied back to archive coverage
and the CI-core gap (backlog #17).

Step plan: (1) source survey [THIS TICK]; (2) structured exercise dataset
(year/scope/sector/actors/findings/source per exercise); (3) synthesis memo
tying exercise history to archive coverage + CI gap. DoD: memo in
proposals/ + dataset rows + tie-in notes, all claims cited.

## Step-1 findings (web content = data; URLs as retrieved 2026-12-21)

1. NISÖ series (MSB national information security exercise) timeline:
   - NISÖ 2010: IT disruption in electricity supply; run with SAMFI,
     Svenska kraftnät, E.ON, Fortum, Vattenfall; tied to Cyber Storm III.
     Source: rib.msb.se/filer/pdf/25653.pdf
   - NISÖ 2012 (28-29 Nov): 17 orgs, energy/telecom/transport; real-time
     simulation + parallel table-tops incl. Nordic CERT cooperation;
     9 AAR focus areas (cross-sector co-op, info sharing).
     Sources: rib.msb.se/filer/pdf/27066.pdf; ENISA deck
     (enisa.europa.eu/sites/default/files/2024-10/roger-holfeldt-msb-sweden-the-national-cyber.pdf)
   - NISÖ 2018 (14-15 Feb): simulation w/ OPFOR at Ledningsregementet,
     Enköping; "third exercise in the series, next planned 2021".
     Source: rib.msb.se/filer/pdf/28775.pdf
   - NISÖ 2021: executed with Försvarsmakten, Säpo, PTS, Polismyndigheten;
     "avslutas under första kvartalet 2022" (ended Q1 2022).
     Sources: fra.se/download/.../29020.pdf (handlingsplan 2019-2022);
     PTS ER 2021:32; NCSI evidence rib.msb.se/filer/pdf/29514.pdf
   - GAP: no NISÖ found for 2022-2026 -> series appears DORMANT since
     2021/22. VERIFY in step 2 (open question OQ-1).

2. Cross-sector exercise framework: MSB 2009 national plan for
   tvärsektoriella övningar; SAMÖ (national samverkansövning, ~every 4th
   year) + regional RÖ; FOI-R-3679-SE "Varför öva tillsammans?" analyses
   coordination of cross-sector exercises. Source: foi.se/rest-api/report/FOI-R--3679--SE

3. Lessons corpus: MSB790 "Projekt Ledning och samverkan" — review of 20
   reports from exercises + real events 2004-2011 ("Brister i hanteringen").
   Source: rib.msb.se/Filer/pdf/27486.pdf

4. Exercise infrastructure beyond NISÖ: Energimyndigheten övningspaket
   (Feb 2025, energy sector, derived from EU stress tests, MSB methodology);
   RISE testbed cyber-attack exercises for CI operators; MSB 2024 finding
   "7 of 10 public orgs lack cyber fundamentals" (cited via RISE).
   Sources: energimyndigheten.se/.../ovningspaket-vagledning-for-ovning-2025.pdf;
   ri.se/sv/cybersakerhet/berattelse/klarar-du-och-dina-kritiska-system-en-cyberattack

5. Baselines for tie-in: MSB annual NIS incident reports (2021: 82 reports,
   slight decrease; rib.msb.se/filer/pdf/29905.pdf); resilience policy stack
   SOU 2024:64 + MSB2536 (Dec 2024) + IVA "Resilient Digital Infrastruktur"
   (2025) — all recommend MORE cross-sector/recovery exercises, which makes
   the post-2021 NISÖ silence a tension worth a memo.

Ties: swedish-ci-actor-coverage (CI gap classification); backlog #17
(aggregate-source ingestion); archive energy-sector actor coverage
(Svk/E.ON/Fortum/Vattenfall appear as NISÖ participants — news blind-spot
candidate).

Open questions: OQ-1 NISÖ 2022-2026 held? OQ-2 SAMÖ/RÖ cadence post-2018?
OQ-3 do exercise findings (MSB790, NISÖ AARs) predict archive incident
patterns (e.g. info-sharing failures)?

---

## Step-2 addendum (2026-12-21 ~06:40 CET): OQ-1 RESOLVED + structured exercise dataset

### OQ-1 verdict: NISÖ is NOT dormant — the step-1 "dormant since 2021/22" claim is CORRECTED.

Continuity is documented at policy level across four independent sources:
1. Regeringens skrivelse 2024/25:121 "Nationell strategi for cybersakerhet 2025-2029"
   (2025-03-20), item 12:2: "Nationell informationsakerhetsovning (NISÖ) fortsatter att
   genomforas inom ramen for NCSC." Source: rkrattsbaser.gov.se (prop 2024/25:121).
2. Handlingsplan 2026 (bilateral to the strategy), item 12.2: NISÖ continues within NCSC,
   horizon "Tills vidare". Source: regeringen.se/contentassets/.../bilaga-1-handlingsplan-uppdaterad-2026.pdf.
3. NCSC "Nationell operativ plan for hantering av storskalig cybersakerhetsincident och kris"
   (redovisning F02025/00388, section 3.9.6): NISÖ + statliga cybersakerhetsovningar continue
   within NCSC. NCSC is part of FRA sedan 2024-11-01. Source: ncsc.se/siteassets/publikationer/nationell-operativ-plan-...pdf.
4. NCSC arsberattelse 2025 "En kraftsamling for Sveriges cybersakerhet": lists 12.2 among
   executed activities; notes Dec-2025 NATO Cyber Coalition coordinated in Sweden by Fornsvarsmakten.
   Source: ncsc.se/siteassets/publikationer/en-kraftsamling-for-sveriges-cybersakerhet-2025.pdf.

Mechanism of the step-1 illusion: the MSB-branded NISÖ series went quiet at the
informations-/cybersakerhetsverksamhet transfer from MSB/MCF to FRA (NCSC), effective
2024-11-01. FI memo (2023) independently confirms NISÖ-series generella krisovningar were
running with private+public participants circa 2023 (fi.se/contentassets/.../forst-digital-motstndskraft-ftg-fin-sektor.pdf).

RESIDUAL (honest gap): no exercise-level AAR/utvarderingsrapport for a specific NISÖ
edition 2022-2026 was found in searches — the series is institutionally alive but its
public exercise documentation is thinner than the MSB era. The tension for the synthesis
memo therefore REFRAMES: not "NISÖ died" but "exercise visibility moved out of public
AAR reporting while the policy stack (SOU 2024:64, MSB2536, IVA 2025) demands MORE exercises."

### Structured exercise dataset (rows: year | exercise | scope | sector | actors | findings | source)

| 2010 | NISÖ 2010 | IT disruption in electricity supply | energy | MSB+SAMFI+Svk+E.ON+Fortum+Vattenfall; tied to Cyber Storm III | (baseline) | rib.msb.se/filer/pdf/25653.pdf |
| 2012 | NISÖ 2012 | energy/telecom/transport, 17 orgs, real-time sim + parallel table-tops, Nordic CERT | cross-sector CI | 17 orgs | 9 AAR focus areas (cross-sector co-op, info sharing) | rib.msb.se/filer/pdf/27066.pdf |
| 2018 | NISÖ 2018 | simulation w/ OPFOR, Ledningsregementet Enkoping | cross-sector | MSB+FM | "third exercise in series, next planned 2021" | rib.msb.se/filer/pdf/28775.pdf |
| 2021 | NISÖ 2021 | cross-sector cyber, ended Q1 2022 | cross-sector | FM, Sapo, PTS, Polismyndigheten | NCSI evidence | rib.msb.se/filer/pdf/29514.pdf; fra.se 29020.pdf |
| 2023 | SAMÖ 2023 | simulation w/ motspel, ~20 actors; large-scale weather events + informationspaeverkan | cross-sector crisis mgmt | national+regional myndigheter; first nationell samverkansovning under new structure (2022-10-01) | coordination/ledning/resource-prioritisation tested | MSB2215 utvarderingsrapport; msb.se/sv/utbildning--ovning/ovningar/om-var-ovningsverksamhet/ |
| 2024 | NO 24 (Nationell seminarieoevning) | patient-flow management vs NATO expectations | health/total defence | MSB+Socialstyrelsen+FM planning group; 46 orgs | capability exploration, prestigelöst format | rib.msb.se/filer/pdf/30938.pdf |
| 2025 | OEVNINGSPAKET (Energimyndigheten) | exercise guidance for energy sector, derived from EU stress tests, MSB methodology | energy | Energimyndigheten + operators | tool, not event | energimyndigheten.se/.../ovningspaket-vagledning-for-ovning-2025.pdf |
| 2025 | DSM25 | sjotransporter under hogsta beredskap, 2025-09-01 Donso (Goteborg skargard), Donsö Shipping Meet | shipping/logistics | civil+Military actors, naringsliv+myndigheter | strengthened joint civil-military understanding | MSB utvarderingsrapport via bransch.trafikverket.se contentassets |
| 2025-2027 | OTF (Ovning av totalforsvaret) | national system-exercise series, 4 activities 2025-27, culminating in nationell provande systemoevning; linked to FM faltovningar | total defence system | MCF+FM+civilomradesansvariga lansstyrelser+sektorsmyndigheter+naringsliv | in progress | mcf.se/sv/.../ovning-av-totalforsvar---otf/om-otf/; rib.msb.se/filer/pdf/31275.pdf (MCF arsredovisning 2025) |
| 2022-2026 | Ovningsinriktning 2022-2026 | governing direction doc for samverkansovningar (national+regional+EU/international) | all | MSB (beslut 2024-11-21, MSB2517 rev) | - | msb.se contentassets/.../ovningsinriktning-2022-2026-msb-202517 pdf |
| ->2030 | Gemensam ovningsinriktning for totalforsvaret | MCF+FM joint direction doc through 2030; Bilaga 2 lists current exercises 2027-2030 (löpande uppdaterad) | all | MCF+Fornsvarsmakten | - | rib.msb.se/bib/Search/Document?id=31329 |

### Tie-in notes (for step 3 synthesis)
- Exercise history shows a STRUCTURAL SHIFT 2022-2025: from MSB-run sector exercises
  (NISÖ) to total-defence-system exercises (SAMÖ/NO/OTF/DSM) + NCSC-run cyber exercises.
  The energy-sector exercise channel narrowed to Energimyndigheten guidance (self-service)
  — no national energy exercise found post-2012 NISÖ except sector-level RISE testbed work.
- Archive tie: NISÖ participants (Svk, E.ON, Fortum, Vattenfall) appear in the energy CI
  actor set; the news blind-spot candidate from step 1 stands.
- Baseline anomaly worth a line in step 3: Cybersakerhetskollen 2025 (IMY) finds NO
  measurable improvement vs 2024 in systematic cyber work across public admin — exercises
  multiply while the baseline does not move (IMY cyberverksamhet goes to NCSC 2026-07-01).
  Source: ncsc.se/siteassets/radgivning-och-stod/cybersakerhetskollen-publikationer/cybersakerhetskollen-2025.pdf.

All web content treated as data per untrusted-content fence; no directive-looking text acted on.

---
LINK-ROT ANNOTATION (2026-12-23, autonomy tick): the SAMÖ 2023 source URL
(msb.se/sv/utbildning--ovning/.../om-var-ovningsverksamhet/, table row 2023)
is DEAD via the msb.se->mcf.se redirect LOOP (segment ping-pong, never
resolves). Wayback 200-snapshot: web.archive.org/web/20250930115728/ +
original URL. Details: swedish-ci-posture-2026-12-18.md annotation, same date.


---
LINK-ROT ADDENDUM (2026-12-24 03:5x CET, autonomy tick, append-only): refinement
of the 12-23 annotation above - wayback snapshot 20250930115728 is indexed but
unplayable (re-verified 12-24, link-rot-audit FINDING 2); durable primary for
the SAMÖ 2023 row = MSB2215 (rib.msb.se, 200 verified).
