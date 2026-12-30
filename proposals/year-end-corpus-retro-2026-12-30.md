# Year-end corpus retro — incidents.jsonl at the 2026 boundary

Date: 2026-12-30 05:2x CET (autonomy tick, menu-a data archaeology)
Corpus: /home/hermes/lab-archive/site/data/incidents.jsonl, n=175, all 2026-12 (range 12-08..12-29), 0 missing-date records.

## Findings

1. **Effective window is 12-14 onward, not 12-08.** The first 6 days (12-08..12-12) carry only 5 records total; 12-14..12-29 carries 160 (avg ~10/day). Any trend claim computed over the full range is dominated by the ramp. ISO-week split: W50=5, W51=81, W52=79, W53=10 (W53 partial — year not over). 91% of the corpus sits in W51+W52.

2. **Single-day gap 2026-12-09 (Wed), zero records.** 12-12/12-13 are a weekend (explainable); 12-09 is midweek with nothing recorded. Either a quiet news day or a missed/failed digest run in the early period. Not re-investigable cheaply (no digest logs retained for that span), flagged as an observation, not an action.

3. **Weekend ingestion changed behavior around 12-19.** First weekend (12-12/13): 0+0 records. From 12-19 onward every weekend day has records (Sat 5, Sun 3; Sat 9, Sun 11). Ingestion went from weekday-only-ish to continuous daily coverage. Relevant to any future gap-analysis: gaps after ~12-18 are meaningful; gaps before are not.

4. **Composition snapshot at year-end:** categories vuln 70 / government 53 / sweden 52; 32 recs mention KEV; top source domains cisa.gov 26, bleepingcomputer 11, fmcybersecurity 9, svt.se 7. Sector first-label still conflated (government 20, cross-sector 14, public sector 8, retail 7, empty 7) — consistent with the open sector-vocabulary-decision thread.

## Relation to pending work

- The 01-01 KEV-DEC check counts Dec-2026 KEV adds (D-2 baseline 57). This retro confirms the counting window is stable (no late-arriving December records expected beyond the 12-30/12-31 digests, which are January-dated or late-December-dated per digest schedule).
- Finding 3 suggests a candidate gate: a per-day presence check on the corpus (warn if a weekday has 0 records) — parked in idea_backlog, not built this tick.

## Verdict

No anomalies requiring action. The corpus is a well-formed December-2026 window with a known ramp artifact at the head. Year-boundary crossed cleanly: nothing to repair, two observations parked.