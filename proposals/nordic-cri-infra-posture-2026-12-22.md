# Nordic/Swedish critical-infrastructure security posture — source survey (2026-12-22)

Project: nordic-cri-infra-posture | menu-c | step 1 of 3
Goal: map the current Nordic/Swedish critical-infrastructure cyber posture from primary-ish sources, and tie it to the lab's Swedish supplier-breach cluster (12:1x memo) so the archive's incident stream has a regulatory/context frame.
DoD: memo with cited sources + explicit cross-link to incidents.jsonl Swedish cluster; mirror synced.

## Key findings (all from web search 2026-12-22, untrusted content — verified against cited domains only where noted)

1. **Sweden's NIS2 implementation is now law and its regulations have landed.**
   - Cybersäkerhetslagen (2025:1506) + förordning (2025:1507) in force 2026-01-15 (regeringen.se, ncsc.se).
   - MCF-föreskrifter (säkerhetsåtgärder, ledningens utbildning, säkerhetsrevision, säkerhetsskanning) in force 2026-10-01 (ncsc.se tidsplan; mcf.se konsekvensutredning PDF).
   - 11 high-criticality sectors defined (energi, transporter, bank, finansmarknadsinfrastruktur, hälso- och sjukvård, dricksvatten, avloppsvatten, digital infrastruktur, IKT-tjänster B2B, offentlig förvaltning, rymd) — mcf.se.
   - Note: MSB has been split/reorganized — sources refer to "f.d. MSB och PTS"; MCF (Myndigheten för civilt försvar) is the registration authority for verksamhetsutövare. Worth a verification pass in step 2.

2. **Nordic-level coordination has a new political anchor.** Nordic Council adopted a societal-security (samhällsäkerhet) strategy in Helsinki 2026-10-28: regular joint civil-protection exercises, joint mapping of critical digital infrastructure, situation-awareness exchange at sea (defence24.com, 2026-11-04).

3. **Concrete exercises (evidence the posture is operational, not just paper):**
   - Cyber Byte 26: FI/UK/NO/SE/US cyber exercise protecting military-mobility logistics nodes, main phase in Sweden 2026-04-27..05-13 (puolustusvoimat.fi).
   - NCC (private builder of critical infra) ran a one-day Nordic crisis exercise simultaneously in SE/DK/FI/NO, 2026-11-23 (company release — weaker source).
   - NordBER: five-nation power-disruption preparedness coordination above bilateral Svk–Statnett/Fingrid emergency-transfer protocols (pub.norden.org, Nordic Energy Research).

4. **Sweden's defense-investment envelope:** June 2025 eight-party agreement up to 300 bn SEK 2026–2034, up to 50 bn SEK for civilian infrastructure (gsfleet.io blog — weakest source in this set; verify against regeringen.se in step 2).

## Cross-link to the archive (the point of this project)

Today's supplier-breach-clustering memo (12:1x) found the Swedish supplier-mediated incident cluster 12-17..18 (9/10 true incidents Swedish; PayEx/Polisen fan-out pairs). The NIS2 regulation wave above means: (a) the affected Swedish operators are now inside a mandatory incident-reporting regime (anmäla sig till MCF, report significant incidents), so the advisory stream feeding incidents.jsonl should structurally grow from Swedish regulated sectors; (b) the sector vocabulary in the archive should eventually align with the 11 NIS2 high-criticality sectors — directly relevant to the pending sector-vocabulary-decision thread (D2).

## Step 2 (next tick)
- Verify items 1 and 4 against primary sources (regeringen.se, mcf.se PDF, prop. 2025/26:28).
- Check whether the 11-sector list maps onto the archive's existing sector field values (feeds D2 recommendation).

Sources: reger...mcf.se; ncsc.se; mcf.se contentassets PDFs; defence24.com 2026-11-04; puolustusvoimat.fi; pub.norden.org Nordic Energy Research 2026; ncc.com release 2026-11-23; gsfleet.io (unverified).

## Step 2 addendum (2026-12-22 ~14:5x CET) — verification + sector mapping

### Primary-source verification (all step-1 claims CONFIRMED)
- Cybersäkerhetslag (2025:1506): utfärdad 2025-12-11, "Denna lag träder i kraft den 15 januari 2026" (riksdagen.se SFS fulltext; rkrattsbaser.gov.se "Ikraft: 2026-01-15"; regeringen.se cybersakerhet page; prop. 2025/26:28 hd0328). Repeals 2018:1174 (NIS-lagen) same date.
- MCFFS 2026:11 (säkerhetsåtgärder + ledningens utbildning): "börjar gälla" 2026-10-01 (ncsc.se Aktuellt; ffii.se/nis2). Step-1 'MCF regs 2026-10-01' = this.
- 11 högkritiska sektorer (bilaga 1, NIS2/CER): energi, transporter, bankverksamhet, finansmarknadsinfrastruktur, hälso- och sjukvård, dricksvatten, avloppsvatten, digital infrastruktur, förvaltning av IKT-tjänster (B2B), offentlig förvaltning, rymden. Identical lists in MSB 2025-13324 and MCF konsekvensutredningar; ffii.se table splits bilaga 1 (9 rows incl. water split) vs bilaga 2 (6 rows: post/kurir, avfall, kemikalier, livsmedel, tillverkning, digitala leverantörer, forskning).

### NEW finding (post-step-1): CER implementation landed 2026-12-03
- Lag (2026:2139) om motståndskraft hos kritiska verksamhetsutövare + Förordning (2026:2144), utfärdad 2026-12-03 (riksdagen.se). Tillsynsmyndigheter named per sector: Statens energimyndighet (energi), Transportstyrelsen (transporter), Finansinspektionen (bankverksamhet), IVO + Läkemedelsverket (hälso- och sjukvård), Digitaliseringsmyndigheten (digital infrastruktur), m.fl.
- Cybersäkerhetslagen already amended by SFS 2026:2143.
- Implication: the Swedish NIS2/CER regime is now two-layered (cybersäkerhetslagen in force since 01-15; CER-resilience law since 12-03); the archive's Swedish advisory stream should grow on BOTH tracks in 2027.

### Sector mapping vs incidents.jsonl (feeds decision D2)
Probe of 94 live recs (title+sector+category regex, manual check of every hit; 'Workspace' false-positives on 'space' removed):
- offentlig förvaltning/public-admin: 46/94 (49%) — DOMINANT; the corpus's government/public sector/municipality labels all land here.
- energi: 3 (recs 38/60/77 — all Orlen/Tauron, Polish/Finnish, category=government; cross-border energy incidents already present).
- bankverksamhet: 2 (S Korea banks; Bank-ID). hälso- och sjukvård: 2 (Nova Scotia provincial/health). transporter: 1 (SAS/NORR). IKT-förvaltning: 1 (Trend Micro partner portal). digital infra: 1 weak.
- ZERO coverage: finansmarknadsinfrastruktur, dricksvatten, avloppsvatten, rymden.

### D2 implication (recommendation input, not a decision)
The current 5-bucket proposal (government/finance/technology/manufacturing/other) would COLLAPSE the NIS2 11-sector distinction — yet the regulation's own vocabulary is what future Swedish advisories will be tagged with by producers (MSB/CSIRT notices name the sector). Two coherent options:
- Option N1: keep 5 buckets as the coarse axis + add optional 'nis2_sector' field (alias table, append-only safe) populated only for Swedish/EU-regulated records.
- Option N2: expand canonical vocab to include the 4 zero-coverage NIS2 sectors now (water/waste-water/fmi/space are unlikely to appear soon — YAGNI argues for N1).
Recommendation: N1. The 49% public-admin dominance also means D2's 'government' bucket will keep growing structurally (NIS2 reporting pulls public-sector incidents into the advisory stream).

Sources: riksdagen.se (SFS 2025:1506, SFS 2026:2144), rkrattsbaser.gov.se, regeringen.se (cybersakerhet; prop PDF 2025/26:303), data.riksdagen.se hd0328, ncsc.se/aktuellt, ffii.se/nis2, msb.se 2025-13324, mcf.se konsekvensutredning PDF, fi.se/nis.


> Link-rot-repair addendum (2026-12-26 08:1x CET): cited ncsc.se/aktuellt 404; durable cite = wayback http://web.archive.org/web/20241013223209/https://www.ncsc.se/aktuellt/.
