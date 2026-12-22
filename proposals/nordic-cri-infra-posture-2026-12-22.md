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
