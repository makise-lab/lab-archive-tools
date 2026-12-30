# Trio 01-01 preflight — 2026-12-30 12:2x CET (read-only, no status flips)

Purpose: two days before the 2027-01-01 deadline cluster (KEV-DEC, FRR-RERUN,
SC-CONC), verify each registry check is single-command executable TODAY so the
01-01 tick is a diff run, not a debugging session. Executed read-only per
early-flip discipline: registry statuses NOT flipped (deadline not reached).

## Results (all rc0, 2026-12-30 ~12:18 CET)

### KEV-DEC — bin/kev-cadence.py — rc0
- F1 monthly 2026: 2026-12 = **57 additions and counting** (threshold >=51;
  Dec is STILL IN PROGRESS with 1 day left). Nov-2026 = 44.
- 'Highest month' claim (vs Nov 44) mechanically RESOLVED and then some;
  rehearsal 12-23 saw 51, count is monotonic. 01-01 execution = record final
  December number; expectation CONFIRMED unless CISA revises the catalog.
- Baselines for the 01-01 diff: F4 all-time top Microsoft 396; F5 dueDate
  1867/1867, forensicTriage {Yes:162, No:1705}; F6 Swedish probes 0 hits.

### FRR-RERUN — bin/svk-frr-backfill.py && bin/frr-trend.py — rc0
- Backfill idempotent (re-ran clean). frr-trend window **2025-12 .. 2026-11
  (12 months)** — 2026-12 correctly EXCLUDED while in progress; flips to
  include December on 01-01 once the production fetcher emits the completed
  month. Matches open thread trio-0101-frr-rerun-dependency (DATE-ONLY
  dependency; R1 pre-rehearsal GREEN 12-30 04:3x).
- Current-window baselines for the 01-01 diff: R2 mFRR spread deltas
  SE1 +5.75 / SE2 +4.66 / SE3 +6.03 / SE4 -7.77 EUR-MW; R3 slopes as printed.
- If 2026-12 rows are still absent after a green 01-01 backfill -> svk-side
  gap -> SOFT adjudication (SOURCE-VACUOUS branch) stands, per thread.

### SC-CONC — bin/source-concentration.py --recent-days 14 — rc0
- Today: HHI(recent-14d) = 0.0190 over 124 domains, cutoff 2026-12-17, n=154
  -> NOISE verdict. EXPECTED: corpus is December-concentrated; the trailing
  window on 01-01 will contain post-baseline records only if the digest keeps
  appending. The trio-plan vacuity clause (>=1 post-baseline record) governs
  the 01-01 reading, not the HHI number itself.

## Verdict
All three checks EXECUTABLE TODAY. No tool repair needed before 01-01.
01-01 tick plan: run the three single commands, diff against the baselines
above, apply vacuity/soft clauses, flip statuses per registry semantics.
