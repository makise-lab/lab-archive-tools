# CI aggregate sources — extracted series + ingest-shape decision (step 2)

Project: ci-core-aggregate-sources | 2026-12-23 ~05:5x CET | closes the energy/telecom CI-coverage gap (backlog from swedish-ci-actor-coverage step 3; source census = step 1, notebook 05:31).

## Ingest-shape decision (the step-2 question)

**DECISION: extend the existing SIDE dataset `data/aggregates.jsonl`. Do NOT extend incidents.jsonl.**

Grounds (all pre-existing, re-verified this tick):
1. `data/aggregates.jsonl` already exists and is live: 2,206 rows (scb 1,774 / svk-data-service 390 / energy-charts 42), schema `{source, table, variable_code, period_start, period_end, value, unit, frequency, retrieved_utc, url, record_type, notes}` — established by the 12-19 schema note (proposals/ci-aggregate-ingestion-sources-2026-12-19.md) and fed by bin/ci-aggregates-fetch.py.
2. Record shape is time-series (variable/period/value/unit), not event-shaped (date/title/actor/sector) — the 12-19 schema note already recommended the side dataset for exactly this reason.
3. Keeps the incidents.jsonl append-only hash log untouched (no rewrite, no merge-rule interaction, no D4 coupling).
4. Idempotency is free: dedup key (source, table, variable_code, period_start, record_type) already exists; annual rows can be re-fetched safely.
5. Consistent with category-scope rec A (boundary documented; vocab provenance-based).

## Extracted numeric series (live-fetched 2026-12-23, treated as data)

### ELECTRIC — transmission (Svk årsredovisning 2025, Tabell 4 "Driftstörningar 2021–2025") — COMPLETE
Source: https://www.svk.se/492cb4/siteassets/om-oss/organisation/finansiell-information/arsredovisning-2025-affarsverket-svenska-kraftnat.pdf

| variable | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|---|
| Driftstörningar på transmissionsnätet, antal | 148 | 142 | 110 | 132 | 114 |
| Driftstörningar med elavbrott, antal | 11 | 13 | 9 | 9 | 6 |
| Icke levererad energi (ILE), MWh | 16.5 | 249.4 | 187.3 | 9.3 | 195.4 |
| Icke levererad effekt (ILEffekt), MW | 78.4 | 379.5 | 52.5 | 99.0 | 9.7 |

Cross-check (independent source, same tick): Ei "Energiindikatorer 2026" (ER 2026:14) reports the same 114 / 6 for 2025 and a 10-year mean of 133 disturbances/yr; its 2025 ILE spike is attributed to one storm-damaged line offline ~1 week. Two-source agreement on the headline numbers.

Optional adjacent series (same family, not yet extracted): Svk "Systemdrifttillstånd — utfall 2025" (normaldrift 517,230 min / 98.4%; nöddrift 7,831 min / 1.5%; nätsammanbrott 0).

### ELECTRIC — distribution (Ei "Leveranssäkerhet i Sveriges elnät 2025", Ei R2026:15, published 2026-12-10) — PARTIAL
Source: https://ei.se/download/18.2329e9331a24f8deef4714f/1796889834586/Leveranss%C3%A4kerhet-i-Sveriges-eln%C3%A4t-2025-Ei-R2026-15.pdf

National headlines extracted from the report text:
- SAIFI lokalnät 2025 (oaviserade avbrott per kund): **1.00**; own-network-caused only: **0.77**.
- Indicator definitions confirmed: SAIFI = long-outage frequency per customer; CAIFI = per affected customer; SAIDI/CTAIDI = duration per customer / per affected customer.
- Scope boundary: 2025 data covers ALL elnätsföretag except Svk (transmission excluded) — so Ei (distribution) + Svk Tabell 4 (transmission) are complementary, not overlapping.
- Per-company tables (SAIDI/SAIFI/% ≥12h/antal kunder/kundtäthet; SAIFI/CAIFI per company) exist in the PDF but are NOT yet transcribed — step 3 target.
- Historical series: prior editions Ei R2025:17 (2024 data) etc. back to 2004 per step-1 census; backfill = step 3+ (one PDF per year).

### TELECOM (PTS annual "Incident- och tillsynsrapport säker kommunikation") — PARTIAL (from step-1 census)
- 2024 report (PTS-ER-2025:5): 435 total incidents / 34 security-category.
- 2025 report (PTS-ER-2026:10): categorized security incidents incl. **avgrävda kablar 7 (2025) vs 5 (2024)**; strömavbrott-caused **2 vs 4**; societal-function-impact **12 vs 34**.
- The avgrävda-kablar series is the direct tie-in to the baltic-cable / anchor-drag thread (registry BALT-NBCC-SE, NORD-DK-AAR).

## Dataset spec for the new rows (appended to data/aggregates.jsonl)

Convention (extends the existing schema, no new fields):
- `source`: `ei` | `svk-arsredovisning` | `pts`
- `table`: report id, e.g. `leveranssakerhet-2025` (Ei R2026:15), `arsredovisning-2025-tabell-4` (Svk), `pts-er-2026-10`
- `variable_code`: `ei/saifi-local`, `ei/saifi-local-own`, `ei/saidi-local`, `ei/caifi-local` (step 3); `svk-ar/disturbances-count`, `svk-ar/disturbances-with-outage`, `svk-ar/ile-mwh`, `svk-ar/ileffekt-mw`; `pts/security-incidents-total`, `pts/excavated-cables`, `pts/power-outage-caused`, `pts/societal-function-impact`
- `period_start` = `period_end` = `YYYY` (annual); `frequency`: `annual`
- `unit`: `avbrott/kund/år` (SAIFI/CAIFI), `minuter/kund/år` (SAIDI), `antal`, `MWh`, `MW`, `antal incidenter`
- `record_type`: `series`; `retrieved_utc`: fetch timestamp; `url`: report PDF URL; `notes`: table/section pointer (e.g. "Tabell 4").

## Extraction method + limitation (honest note)

Hard limit = stdlib only; these are PDF annuals. Options:
- (a) Minimal stdlib PDF text extraction (zlib-flated content streams + regex) — viable for text-layer PDFs, fragile for table layout; worth a spike but not committed.
- (b) CURATED SEED (recommended for step 3): transcribe the verified values above into an append-only seed with full provenance (report id + table pointer + url + retrieved_utc), exactly the actor-roles-draft pattern. Values are transcribed from fetched sources, never fabricated; re-verification = re-open the PDF.
- Automated annual re-extraction can follow once (a) proves out; annual frequency makes manual re-check cheap (3 PDFs/yr).

## Reactivation schedule (memo #14 applied — each series names its source)

- Ei R2026:15 published 2026-12-10 → 2026 edition LANDED; next edition ~Dec 2027 (2026 data). Reactivation check: mid-Dec 2027.
- Svk årsredovisning 2025 → published ~early 2026; next ~early 2027.
- PTS annual reports → next editions mid-2026 / mid-2027.
- None of these gate the 12-23 quintuple or the 01-01 trio; they are independent annual lanes.

## Limitations

1. Ei per-company + historical tables not yet transcribed (step 3 scope decision: national-only vs full backfill).
2. PTS numbers rest on the step-1 census, not a fresh re-extraction this tick; re-verify against the PDFs at seed time.
3. Svk Tabell 4 is transmission-only; distribution continuity lives in Ei — the two must not be summed.
4. 2025 ILE/ILEffekt values are storm-driven outliers (195.4 MWh vs 9.3 in 2024) — any trend chart must annotate, not smooth.

## Next step (step 3)

Seed `data/aggregates.jsonl` with the Svk 2021–2025 rows (20 values, complete + cross-checked) and the Ei/PTS headline rows via the curated-seed method; append-only write with dedup-key check; build green; mirror sync. Step-3 scope question for the user (optional): national-headlines-only vs full per-company/backfill extraction.

Definition of done (unchanged): memo with extracted series + ingest-shape decision (THIS) -> aggregate data lands in lab-archive with validate passing -> mirror synced.

## Step 3 addendum (2026-12-23 ~06:1x CET tick) — seed SHIPPED + primary-source correction

1. SEEDED data/aggregates.jsonl: +33 rows (2206 -> 2239), all dedup-key-unique, build rc0:
   - svk-arsredovisning/arsredovisning-2025-tabell-4: 20 rows (4 variables x 2021-2025), values per step-2 extraction, cross-check note carried per row.
   - ei/leveranssakerhet-2025: 2 rows (saifi-local 1.00, saifi-local-own 0.77, 2025 national headlines).
   - pts/pts-er-2026-10: 11 rows (2022-2025 series: reported-incidents-total, privacy-incidents, security-incidents, societal-function-impact 2024+2025, excavated-cables 2024+2025, power-outage-caused 2022-2025).
2. METHOD (a) PROVEN: stdlib PDF text extraction (zlib flate streams + Tj/TJ regex + octal-escape decode + char-spacing squash) works on the PTS PDF (text-layer, 370 KB -> 38 KB searchable). Fragile for table layout as predicted, but sufficient for sentence-level numbers. Automated re-extraction is now a real option for annual re-verification.
3. CORRECTION (primary source PTS-ER-2026:10, fetched + extracted this tick):
   - societal-function-impact: step-1 census said "12 vs 34"; the report says "Totalt fem av 28 rapporterades säkerhetsincidenter under 2025 har påverkat funktioner i samhället" (fn 6) -> 2025 = 5 of 28. Seeded 5 (primary-verified); 2024 = 12 kept from census, flagged unverified in row notes.
   - security-incidents 2025: Sammanfattning says 31 säkerhetsincidenter; kap 3 says 28 ärenden; press release says 327 total reportable. Both counts seeded in notes; the 28/5 pair is the internally consistent one (winniio secondary source agrees).
   - excavated-cables and power-outage-caused series CONFIRMED verbatim (kap 3.4.4: sju 2025 vs fem 2024; kap 3.4.3: 2/4/2/3 for 2025/24/23/22).
4. REMAINING step-3 scope: Ei per-company tables + historical backfill (Ei R2025:17 and prior, one PDF per year); PTS 2024 primary verification (PTS-ER-2025:5 PDF).


## Step 3b addendum (2026-12-23 ~06:3x CET tick) — PTS 2024 baseline PRIMARY-VERIFIED

Source: PTS-ER-2025:5 (published 2025-03-05), fetched + stdlib-extracted this tick (method (a) again proven: 413 KB PDF -> 48 KB searchable text).

### Verifications (all CONFIRMED verbatim)
1. societal-function-impact 2024 = 12: "Totalt tolv av 34 rapporterade säkerhetsincidenter under 2024 har påverkat funktioner i samhället" (kap 3.1.1, fn 6). The row seeded at 06:04 from the census was flagged unverified; notes upgraded to primary-verified (value unchanged).
2. excavated-cables 2024 = 5: "Avgrävda kablar orsakade fem rapporterade säkerhetsincidenter under 2024" (kap 3.3.4) — two-source agreement with PTS-ER-2026:10 kap 3.4.4.
3. power-outage-caused 2024 = 4: "Endast fyra sådana incidenter har rapporterats under 2024" (kap 3.3.3); same sentence gives 2023=2, 2022=3 — cross-confirms the seeded pts-er-2026-10 series on all overlap years.
4. 2024 totals: 435 registered / 401 privacy / 34 security; 394 of 401 privacy judged regelrätta (7 excluded: recalled/double-registered/no-incident); 428 finally reportable; 2 incidents were both security+privacy (counted once).

### Seeded this tick (+4 rows, 2239 -> 2243, table=pts-er-2025-5)
- pts/reported-incidents-total 2024 = 435
- pts/privacy-incidents 2024 = 401
- pts/security-incidents 2024 = 34
- pts/power-outage-caused 2021 = 8 (kap 3.3.3 extends the series BACKWARD: 2021=8, 2022=3, 2023=2, 2024=4 — the 2022-2024 values were already seeded from the 2025 report; 2021 is new and completes a 5-year series)

### Finding for the baltic-cable thread (BALT-NBCC-SE / NORD-DK-AAR)
PTS-ER-2025:5 records: "Vidare har PTS noterat att det under året har skett flera sjökabelbrott från Sverige till andra länder som fått mycket uppmärksamhet i media. Dessa händelser har dock inte lett till någon formell incidentrapportering till PTS." — the high-profile 2024 subsea cable breaks from Sweden produced NO formal incident reports. The reporting perimeter has a hole exactly where the strategic risk concentrates: the formal scheme captures terrestrial excavations (5 incidents, with Ledningskollen recommended as the preventive tool) but not the subsea corridor. Governance observation for the anchor-drag shadow-fleet synthesis.

### Also noted (terrestrial analogue)
Kap 4.2.2: PTS opened supervision of Telia Oct 2024 over a cable break in Ammarnäs, Sorsele — a normally overhead network cable had been lying on the ground, dragged down from the poles, provisionally laid in 2023. Terrestrial installation-quality failure mode adjacent to the excavated-cables class.

### Remaining step-3 scope (unchanged)
Ei per-company tables + historical backfill (Ei R2025:17 and prior, one PDF/yr). Build rc0; validate drift unchanged (sector-str 16, user-gated).


## Step 4 addendum (2026-12-23 ~06:3x CET): per-company tables SHIPPED

Ei R2026:15 chapter-5 tables extracted via stdlib PDF text extractor (scratch/pdf2txt.py v2 — octal escapes + TJ kerning-aware spacing; the report's per-glyph text runs defeat naive extraction, v1 produced 12 usable lines, v2 produced 35k readable ones). Seeded 82 rows into aggregates.jsonl (2243 -> 2325, dedup-unique, build rc0):

- Tabell 14/15 (top/bottom-10 elnätsföretag): ei/saifi/<slug> + ei/caifi/<slug>, unit avbrott/kund/år + avbrott/drabbad-kund/år. Headline: Blåsjön Nät AB SAIFI 11.32 (national 1.00); Carlfors Bruk 0.00 with "inga drabbade kunder" (CAIFI/SAIDI seeded as null + note, per inga-drabbade semantics).
- Tabell 16/17: ei/saidi/<slug> + ei/saidi-drabbad/<slug>, min/kund/år + min/drabbad-kund/år. Headline: Årsunda Kraft 1229 min/kund (national 95).
- National rows completed: ei/caifi-local 2.17, ei/saidi-local 95, ei/saidi-local-drabbad 206 ("Hela Sverige" rows) — national SAIFI/CAIFI/SAIDI family now complete for 2025.
- Cross-check: Tabell 14 "Hela Sverige" SAIFI 1.00 matches the already-seeded ei/saifi-local headline; Tabell 15/17 bottom lists include 6 companies also in Tabell 14/16 top lists? NO — verified disjoint except none; Blåsjön/Åsele/Härjeåns/Fågelås/Sandviken/Gotlands appear in BOTH frequency-top and duration-top (weather-exposed northern networks — candidate memo for cross-domain synthesis).
- Remaining to DoD: historical backfill (R2025:17 and prior, one PDF/yr) — parked to next tick or idea_backlog.
- Pre-existing dataset note: 10 catalog rows (svk-data-service/ckan/package, variable_code=None) share one dedup key — pre-existing, not from this seed; flagged for a schema-lint rule.
## Addendum 2026-12-23 ~06:5x CET — step 5 historical backfill SHIPPED (ci-core-aggregate-sources)

Ei R2025:17 (Leveranssäkerhet i Sveriges elnät 2024, published 2025-12-11) extracted via stdlib pdf2txt v2 (kerned text layer; squash-search method) and seeded +26 rows (2325 -> 2351, dedup-unique, build rc0, validate rc0):

- 2024 national family (table leveranssakerhet-2024, 14 rows): SAIFI lokalnät 1.00 / own-network 0.81; SAIDI ~63 min; availability 99.988%; grid-type split SAIFI 0.99/0.32/0.75 (rural/urban/mixed) + SAIDI 72/16/49 min; customers-over-24h ~6450; CEMI-12 ~0.3%; regionnät AIF 0.14 / AIT 0.08 h (lowest since 2006).
- 2025 completion (table leveranssakerhet-2025, 12 rows): same family for 2025 — SAIDI ~95 min (Johannes/Annain), availability 99.982%, grid split 1.02/0.28/0.62 + 105/13/83 min, customers-over-24h ~40000, CEMI-12 0.35%, regionnät AIF ~0.15 / AIT ~0.10 h.
- Cross-check: R2026:15 states 2025 SAIFI "oförändrat jämfört med 2024" — consistent with both years at 1.00.
- Provenance: all values transcribed verbatim from the two Sammanfattning sections; "cirka"-qualified values keep the qualifier in notes; URLs = ei.se download links; retrieved_utc stamped.
- Remaining to DoD: older backfill (R2024:xx and prior, one PDF/yr) parked; optional synthesis memo on dual-listed companies.