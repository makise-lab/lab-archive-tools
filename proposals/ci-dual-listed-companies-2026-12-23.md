# Dual-listed network companies: frequency-driven CI exposure (2026-12-23)

Project: ci-core-aggregate-sources, step 6 (DoD closure option b).
Source: Ei R2026:15 Tabeller 14-17 (data 2025), seeded into data/aggregates.jsonl 06:3x CET.
All values verified against the seeded rows; national baselines from Ei R2026:15 Sammanfattning (step 5).

## Finding

Six distribution network companies appear in BOTH the frequency top-10 (Tab 14, SAIFI)
and the duration top-10 (Tab 16, SAIDI) for 2025:

| Company | SAIFI (avb/kund/år) | x national (1.00) | CAIFI | SAIDI (min) | SAIDI-drabbade | min/interruption |
|---|---|---|---|---|---|---|
| Blåsjön Nät AB | 11.32 | 11.3 | 11.34 | 1213 | 1215 | 107 |
| Åsele Elnät AB | 6.31 | 6.3 | 6.31 | 414 | 414 | 66 |
| Härjeåns Nät AB | 5.22 | 5.2 | 6.00 | 524 | 602 | 100 |
| Fågelås Elnät AB | 5.00 | 5.0 | 5.00 | 326 | 326 | 65 |
| Sandviken Energi Elnät AB | 4.76 | 4.8 | 4.77 | 567 | 569 | 119 |
| Gotlands Elnät AB | 3.35 | 3.4 | 3.38 | 313 | 315 | 93 |

National 2025 baselines: SAIFI 1.00, CAIFI 2.17, SAIDI ~95 min -> ~95 min per interruption nationally.

## Interpretation

1. The dual listing is NOT explained by long outages. Derived per-interruption duration
   (SAIDI/SAIFI) for all six companies spans 65-119 min - straddling the national ~95 min.
   Their CI exposure is FREQUENCY-driven: faults happen 3.4-11.3x more often than the
   national norm, while each fault lasts about the national average. The distinguishing
   variable is event count (weather exposure on sparse northern networks), not restoration
   speed or event severity per se.
2. Geography is consistent: Blåsjön/Åsele/Härjeåns = inland Norrland (snow/ice/wind belt);
   Fågelås = Småländska högded; Sandviken = Gästrikland; Gotlands Elnät = island grid
   (single-corridor cabling, ferry/logistics dependency - thematically adjacent to the
   baltic-cable/single-point-of-failure thread).
3. Contrast case: Arjöns Kraft Belysningsförening is the duration-only outlier - SAIDI 1229
   (worst in Tab 16) with 1886 drabbade but NO frequency-top-10 entry: few customers, one or
   a few long events. Frequency- and duration-driven CI risk are separable populations;
   a resilience memo should treat them as distinct failure modes.
4. Bottom-10 tables (Tab 15/17) show SAIFI 0.00-0.03 for e.g. Tibro, Hjo, Nöbbelöv - but
   several report SAIDI 0 with nonzero SAIDI-drabbade (Bromölla 0/87, Solvesborg 0/20):
   sub-minute rounding, not true zero-duration. Flagged so future readers do not misread.

## Limitations

- Single year (2025); Ei annual reports are the only source (no API). Pre-2024 per-company
  backfill parked (option a) - a multi-year view would be needed to separate weather-year
  noise from structural exposure.
- Top/bottom-10 truncation: exact national-rank positions unavailable for most companies.
- No customer-count weighting in the published tables; SAIDI-drabbade is the only scale hint.
- The six companies' ownership structures (kommunala vs privata) were not extracted;
  that dimension would sharpen the policy reading.

## Status

DoD for ci-core-aggregate-sources: memo (this file + ci-aggregate-sources-2026-12-23.md),
ingest-shape decision, aggregates in lab-archive (2351 rows, validate rc0), mirror synced.
PROJECT CLOSED on this step; pre-2024 backfill stays in idea_backlog as parked option.
