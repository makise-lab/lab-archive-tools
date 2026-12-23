# Trio-check rehearsal — KEV-DEC / FRR-RERUN / SC-CONC (due 2027-01-01)

Date: 2026-12-23 14:5x CET | Project: trio-check-rehearsal (menu-e, multi-tick) | Status: step 1 SHIPPED

## Goal

The 2027-01-01 executor tick must follow new-year-trio-plan-2026-12-23.md mechanically.
That memo pins the PROCEDURE; this project rehearses the CHECK COMMANDS themselves so
the executor day contains zero improvisation: every entry's check is single-command
runnable, dry-run verified, and carries a recorded pre-deadline baseline.

## Step 1 (2026-12-23 14:5x CET) — dry-run results

### KEV-DEC — `bin/kev-cadence.py` — rc=0, FINDING: threshold PRE-SATISFIED

- F1 monthly 2026 shows '2026-12': 51 additions as of 12-23 (8 days before deadline).
- The prediction threshold is >=51; December already equals it, and the 'highest
  month' claim already holds (51 > Nov 44, Sep 43, Oct 36 — 2026's best prior month).
- KEV dateAdded counts are monotonic (catalog additions only; revisions rare), so the
  01-01 executor expectation is mechanically RESOLVED unless CISA revises the catalog.
- Executor instruction unchanged (trio-plan step 1-3): gate on KEV job success, read
  the final count, record. The rehearsal adds only: do not be surprised by the count.
- Baseline recorded: Dec-2026 count = 51 @ 12-23; YTD 377 vs 245 same-window 2025.

### SC-CONC — `bin/source-concentration.py --recent-days 14` — rc=0, works, prints verdict

- Pre-deadline rehearsal run (NOT a flip; registry status stays PENDING):
  cutoff 2026-12-09, n=105 of 106 records, record-domain HHI = 0.0264 over 88 domains
  -> tool verdict 'NOISE (reverted toward 0.0323 baseline)'.
- Interpretation caveat for the executor: the corpus is December-concentrated, so the
  trailing-14d window on 01-01 (2026-12-18..2027-01-01) will contain mostly
  post-baseline records IF the digest keeps appending; the trio-plan's vacuity clause
  (>=1 post-baseline record in window) governs. Today's NOISE verdict is a rehearsal
  baseline only — the window content on the due date is different.
- Baseline recorded: HHI(recent-14d @ 12-23) = 0.0264, n=105; full-corpus half-window
  h1=0.0285 / h2=0.0443 (memo 0.0323/0.0519 reproduced on the grown 106-rec corpus).

### FRR-RERUN — `bin/svk-frr-backfill.py` + "trend analysis re-run" — GAP FOUND

- The check line is COMPOUND and the second half has no tool: the 12-19 trend test
  (reserve-market-trend-test-2026-12-19.md, results 1-3: premium table, H1/H2
  down-asymmetry, volume slopes) was computed by hand.
- Consequence: on 01-01 the executor would have to redo a 3-result manual analysis
  while also handling the source-growth gate — the exact improvisation this project
  exists to remove.
- REMEDY (step 2, next tick): build bin/frr-trend.py reproducing results 1-3 from
  aggregates.jsonl for an arbitrary window; dry-run against the current window
  (2025-12..2026-11) and verify it reproduces the memo's recorded numbers
  (regression check — note per the 14:31 convention: deterministic reproduction of
  the SAME numbers verifies the tool, it is not an independent-machinery check).
- Source side already rehearsed 13:19 CET: datastore probe confirmed ~0 d publication
  lag; the SOURCE-VACUOUS branch is the unlikely path.

## Step plan

1. [DONE 12-23] Dry-run KEV-DEC + SC-CONC; record baselines; stamp KEV-DEC
   deadline_note with the pre-satisfied finding.
2. Build bin/frr-trend.py (results 1-3 from aggregates.jsonl); dry-run reproduces
   the 12-19 memo numbers; registry check: line becomes single-command.
3. Final memo addendum + registry deadline_note stamps for FRR-RERUN/SC-CONC +
   mirror sync. DoD: all three checks single-command executable + baseline-recorded
   before 2027-01-01.

## Hard limits respected

Read-only tools (kev-cadence, source-concentration never write); no data edited;
registry status fields untouched (only deadline_note stamps); append-only notebook.