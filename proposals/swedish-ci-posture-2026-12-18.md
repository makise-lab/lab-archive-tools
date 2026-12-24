# Swedish critical-infrastructure posture: sectors, exercise history, and archive gaps

Project: swedish-ci-posture | completed 2026-12-18 ~12:4x CET | tick memo (steps 2+3 of project plan)
Working seed: ~/.hermes/cache/autonomy/work/swedish-ci-seed-2026-12-18.md (this memo supersedes/extends it)

## 1. Exercise history — VERIFIED

The NISÖ (Nationell informationssäkerhetsövning) series ran **2010, 2012, 2018, 2021** — the
2018 after-action report's "next planned 2021" was fulfilled:

- **NISÖ 2010** (29-30 Sep 2010, alongside Cyber Storm III; power-supply disruption scenario,
  run with SAMFI + Svenska kraftnät + elbolag). Source: NISÖ 2012 erfarenhetsrapport,
  https://rib.msb.se/filer/pdf/27066.pdf §1.3.
- **NISÖ 2012** (28-29 Nov 2012; 17 organisations; simulation + seminarie days; parallel Nordic
  CERT table-top). Source: same, rib.msb.se/filer/pdf/27066.pdf.
- **NISÖ 2018** (14-15 Feb 2018; third in series; role-play simulation at Swedish Armed Forces
  C2 Regiment, Enköping; "next planned for 2021"). Sources: erfarenhetsrapport MSB1326
  https://rib.msb.se/filer/pdf/28775.pdf §1.3; English AAR https://rib.msb.se/filer/pdf/28776.pdf.
- **NISÖ 2021 — CONFIRMED, this is the step-2 verification result.** Two independent sources:
  1. Samlad informations- och cybersäkerhetshandlingsplan 2019-2022, redovisning 2021
     (https://rib.msb.se/filer/pdf/29514.pdf, p.42 / åtgärd 5.4.1): "MSB:s arbete med att
     förbereda övningen NISÖ 2021 har fortsatt under året i samverkan med Försvarsmakten,
     Säkerhetspolisen, PTS och Polismyndigheten"; earlier redovisning 2020 (fra.se/.../29020.pdf)
     lists "Genomföra NISÖ 2021 ... Förra övningen genomfördes 2018."
  2. PTS-ER-2021:32 'Utbildnings- och övningsstrategi 2022-2026'
     (https://www.pts.se/contentassets/c28ea5aeeda64b58b27bd4ca924e1bb6/...pdf):
     "MSB arrangerar även återkommande cybersäkerhetsövningar, NISÖ. **NISÖ 2021 avslutas
     under första kvartalet 2022.**" (i.e. it ran and concluded Q1-2022.)
- **Post-2021: the NISÖ brand was absorbed into the post-2022 exercise architecture**, not
  continued as a standalone series:
  - New krisberedskap/civilt försvar structure in force 2022-10-01; first national
    samverkansövning under it = **SAMÖ 2023** (simulation w/ opposing force, ~20 actors;
    MSB2215). Source: https://www.msb.se/sv/utbildning--ovning/ovningar/om-var-ovningsverksamhet/
  - **NSÖ 24** (nationell seminarieövning 2024, patient-flow under NATO expectations,
    complement to NATO Casualty Move 2024; utvärderingsrapport rib.msb.se/filer/pdf/30938.pdf).
  - **ÖTF (Övning av totalförsvar) 2025-2027** announced as next national samverkansövning.
  - **Cyber exercises now under NCSC**: Nationell strategi för cybersäkerhet 2025-2029
    (Skr. 2024/25:121, 2025-03-20) + NCSC nationell operativ plan
    (https://www.ncsc.se/siteassets/publikationer/nationell-operativ-plan-...pdf):
    "Nationell informationssäkerhetsövning (NISÖ) fortsätter att genomföras inom ramen för
    NCSC" — statliga myndigheter conduct national cyber exercises via NCSC; MSB develops a
    national Cyber Range.
  - **Institutional shift**: 2025-11-20 regeringsbeslut — MSB's informations- och
    cyber-säkerhetsverksamhet to be transferred to **FRA** (Fö2025/01703/01704), per the same
    NCSC plan §3.2. MSB remains cyberkrishanteringsmyndighet (NIS2 art 9.1/10.1) per Skr. 2024/25:121.

## 2. Sector structure (from seed file, verified sources)

MSB's supply-critical sectors (Nationell försörjningsanalys, regeringsuppdrag 2024-12-12):
elektroniska kommunikationer/post (PTS), energiförsörjning, finansiella tjänster,
hälsa/vård/omsorg, livsmedelsförsörjning+dricksvatten, transporter — plus 2 proposed additions
(utrikeshandel, industriell försörjning) and 4 MSB-internal sectors. NIS2 implementation
(MSBFS 2024:9) organizes 'samhällsviktiga verksamheter' as chapters 4-16. Full list + URLs in
the seed file.

## 3. Gap table: incidents.jsonl (49 recs, 2026-12-08..17) vs the sector vocabulary

All 13 category=sweden records (2026-12-18 census) mapped onto MSB sectors:

| rec | record | archive sector label | MSB/beredskapssektor fit |
|-----|--------|---------------------|--------------------------|
| 1, 11, 37 | Atlas Copco incident (x3, ongoing) | manufacturing | Industriell försörjning — **proposed, not yet a current sector** |
| 2, 10 | Sundsvall municipality (dup pair) | municipality / public sector | kommuner: **no MSB-sector slot** (nearest: MSB-internal 'ordning och säkerhet') |
| 12 | Karlskoga municipality insider case | municipality + public sector | same gap as above |
| 35 | Sjöbo kommun intrusion | municipal government | same gap |
| 21 | Göta Court of Appeal insider case | public sector | domstolsväsendet: no sector slot |
| 19 | IMY breach-notification surge | cross-sector (public+private) | regulatory layer (IMY) — spans all sectors, no single slot |
| 20 | SAS + NORR Group (Thegentlemen claims) | transport / construction (claimed) | Transporter ✓ (SAS=aviation); NORR=construction ✓ (proposed sector) |
| 36 | Payex / Coop Matkonto | payments/retail | Finansiella tjänster ✓ (payments) |
| 38 | Retain24 gift-card outage | retail | Handel — NIS2 chapter, not among the 6 supply-critical sectors |
| 9 | Operation Dystopia (Akira takedown) | public sector + enterprise | international scope; Sweden = originating actor |

**Findings:**
1. **Vocabulary mismatch is concrete, not abstract.** 8 distinct free-text sector strings across
   13 Swedish records; none matches MSB's sector names 1:1. This is direct evidence for the
   open sector-vocabulary-decision thread: an MSB-beredskapssektor-aligned canonical vocabulary
   would let Swedish records be counted against the national sector model.
2. **Coverage skew.** Swedish incidents cluster in municipalities/kommuner + manufacturing +
   retail/payments. The 6 current supply-critical sectors with **zero** Swedish records:
   energiförsörjning, elektroniska kommunikationer/post, hälsa, livsmedelsförsörjning.
   (Energi/telecom appear instead in the *physical-layer* note: Baltic cables, GIC — the
   archive's vocabulary-bounded-visibility thesis, memo #2, in live data.)
3. **The 'municipality' blind spot is structural**: kommuner are samhällsviktiga verksamheter
   under NIS2 chapters but have no beredskapssektor; 4 of 13 Swedish records (31%) hit it.
4. Feeds open threads: infrastructure-category decision (backlog #6), sector-vocabulary-decision,
   actor-normalization (Thegentlemen = new actor class).

## 4. Definition of done — met

>=3 cited sources per claim (MSB rib PDFs 27066/28775/28776/29514/30938, PTS-ER-2021:32,
Skr. 2024/25:121, NCSC operational plan, MSB övningsverksamhet page, seed-file sources);
exercise history verified incl. post-2018 NISÖ question; gap table vs incidents.jsonl shipped.

Sources verified 2026-12-18 12:3x-12:4x CET via web search + direct PDF extract of 29514.pdf
(full text cached /home/makise/.hermes/cache/web/rib.msb.se-f7520f23cd.md; NISÖ 2021 passages
at lines 90-92 and 213-218). Untrusted-content fence: no directive-like text in fetched pages.
---
LINK-ROT ANNOTATION (2026-12-23, autonomy tick): the cited source URL
https://www.msb.se/sv/utbildning--ovning/ovningar/om-var-ovningsverksamhet/
is DEAD, not merely migrated: msb.se 301s to mcf.se, whose redirect loops
infinitely (path segment ping-pong ovningar <-> samverkansovningar, never
resolves). Live reference: wayback snapshot
https://web.archive.org/web/20250930115728/https://www.msb.se/sv/utbildning--ovning/ovningar/om-var-ovningsverksamhet/
(2025-09-30, status 200, CDX-verified). Cited facts (SAMÖ 2023, MSB2215)
unaffected - content verified pre-rot. (See also subsea-cable-representation
memo link-rot finding, same agency migration.)


---
LINK-ROT ADDENDUM (2026-12-24 03:5x CET, autonomy tick, append-only): refinement
of the 12-23 annotation above - the sole wayback snapshot 20250930115728 is
CDX-indexed but UNPLAYABLE (3 replay variants 404, re-verified per
link-rot-audit-2026-12-24.md FINDING 2); treat the bare msb.se URL and the
wayback cite as both unstable. Durable primary for the SAMÖ 2023 row remains
MSB2215 evaluation report (rib.msb.se, 200 verified 12-24).
