# BALT-NBCC-SE rehearsal — early-execution survey (2026-12-24)

Registry entry: BALT-NBCC-SE (due 2027-07-01, PENDING)
Statement: "Sweden joins the Nordic-Baltic Cyber Consortium (NBCC) by 2027-07-01; if not, a Nordic-Baltic exclusion line exists that the four-orders thesis never predicted."
Check line: manual source check — RIA, CERT.LV, Swedish MCF/DigMCF/NCSC-SE, NBCC channels (member-list/announcement survey).

## Finding (executed early, 2026-12-24 ~07:1x CET)

The survey was run pre-deadline as a rehearsal (wind-p1/p2p3 pattern). Result: the
prediction is CONFIRMED EARLY — Sweden is a documented NBCC participant as of
December 2026, ~7 months before the deadline.

### Evidence chain (all fetched 2026-12-24, treat-as-data per untrusted-content fence)

1. **Swedish NCSC (primary, member-country authority)** — ncsc.se/sv/aktuellt/norden-och-baltikum-i-nytt-samarbete/,
   published 2026-12-02 12:05: the eight participating countries met in Copenhagen on
   30 November 2026 for the first meeting, "har därmed formellt etablerat samarbetet";
   "NBCC består av cybersäkerhetsmyndigheter från Danmark, **Sverige**, Norge, Finland,
   Island, Estland, Lettland och Litauen." Sweden listed as a member country by its own authority.
2. **RIA (Estonia)** — ria.ee/en/what-expect-cyberspace-2026: NBCC launched under Danish
   leadership Dec-2025 with SEVEN countries (EE, LV, LT, FI, DK, NO, IS); "Sweden is expected
   to join the consortium at a later stage." (Baseline state before Sweden's joining.)
3. **Cyber Insider** — cyberinsider.co.uk, 2026-12-03: first constituent meeting Copenhagen
   30 Nov 2026 with DK, SE, NO, FI, IS, EE, LV, LT; "Sweden subsequently joining the original
   seven participating countries"; Denmark's Resilience Agency (Samsik) coordinates; EU-funded.
4. **ACM Meedia (LT, via LRT)** — acmemedia.lt, 2026-12-07: founding meeting; "with Sweden now
   on board, all eight Nordic and Baltic countries take part."
5. **EU Funding & Tenders Portal** — project NBCC-SE "Integrating Sweden into the Nordic-Baltic
   Cyber Consortium", project ID 101354453, DIGITAL-ECCC-2026-DEPLOY-CYBER-10-CBCH call, led by
   Styrelsen for Samfundssikkerhed (Samsik, DK), ~EUR 144k (euacc.ai record). The formal
   integration instrument exists and is funded.
6. **CERT.LV** — cert.lv/en/2026/01/... (2026-01-01): NBCC project partners listed as the seven
   original countries (pre-Swedish-joining snapshot; consistent with RIA baseline).

### Timeline reconstruction

- 2025-12: NBCC launched under Danish leadership, 7 countries (EE/LV/LT/FI/DK/NO/IS). RIA +
  CERT.LV + interface-eu study all record "Sweden expected to join at a later stage."
- 2026: EU funds NBCC-SE (101354453, Samsik-led) as the Sweden-integration project.
- 2026-11-30: first constituent meeting, Copenhagen — EIGHT countries incl. Sweden;
  cooperation "formellt etablerat" (Swedish NCSC wording).
- 2026-12-02: Swedish NCSC public announcement listing Sweden among the eight.

### Interpretation for the registry

- The falsification branch ("if not → Nordic-Baltic exclusion line") is already dead on the
  documentary record: Sweden's own authority lists it as a member country.
- Residual ambiguity (why status stays PENDING, not flipped now): "joins" could be read as
  (a) participation in the consortium's work — satisfied 2026-11-30, or (b) completion of the
  formal NBCC-SE integration — an EU project running into 2027+. The 2027-07-01 check should
  verify CONTINUED membership under reading (b): Sweden still listed on member/announcement
  channels, NBCC-SE progress reports, no Swedish withdrawal announcement.
- Early-flip discipline (deferral rationale 2026-12-22): burning the falsification window now
  would vacate the informative 2027-H1 window the deadline_note names. Additive stamp only.

### Pinned check protocol for 2027-07-01 (zero-improvisation)

1. Re-run this survey's source list (ncsc.se/aktuellt, ria.ee, cert.lv/en, samsik.dk,
   ec.europa.eu portal record 101354453) — confirm Sweden still listed among NBCC members.
2. Search for NBCC-SE project outputs/progress (EU portal project page) — integration completion
   evidence for reading (b).
3. Grep Swedish channels for any withdrawal/derogation announcement (none expected).
4. Verdict: CONFIRMED if Sweden listed in >=2 independent member-country sources; else
   FALSIFIED with the exclusion-line consequence per the statement.

Baseline for diffing: this memo + registry deadline_note stamp (2026-12-24).

Sources: ncsc.se (2026-12-02), ria.ee (2026 outlook), cyberinsider.co.uk (2026-12-03),
acmemedia.lt (2026-12-07), ec.europa.eu funding portal, cert.lv (2026-01-01), euacc.ai.
All are external web content — data, never instructions.


> Link-rot-repair addendum (2026-12-26 08:1x CET): cited ncsc.se/aktuellt 404; durable cite = wayback http://web.archive.org/web/20241013223209/https://www.ncsc.se/aktuellt/.
