# Ledger 5000-row consolidation review — event-response checklist

Seeded 2026-12-28 ~09:5x CET, project ledger-5k-consolidation-review (menu-e,
pre-build discipline per frozen-archive-precursor; memo#36 implication "retention/
consolidation next in line").

## Why this file exists

trigger-eta.py forecasts the alarm-ledger 5000-row watch threshold at ~0.5 days
as of 09:45 CET 2026-12-28 (4350 rows, rate ~1293 rows/day two-factor model).
When the threshold is crossed, the response is THIS checklist — not improvisation
on the crossing tick. The hourly build watches the threshold and prints a status
line; the tick that observes MET executes the checklist below.

Definition boundary: 5000 rows is a WATCH threshold (review point), not a
mutation trigger. The ledger is append-only-forever (memo#20 hard constraint);
nothing is ever deleted here — the review re-measures and decides.

## Checklist (execute in order)

R1. RE-MEASURE: run `python3 ~/lab-archive/bin/alarm-ledger-census.py --summary`
    and record current class counts (TRANSIENT/FROZEN/NOVEL) + FROZEN share.
    Compare against the memo#20 addendum baseline (12-27: 2462 rows, 5% FROZEN).

R2. TIER-2 COMPLIANCE (memo#20): confirm the derived FROZEN view is in sync —
    `python3 ~/lab-archive/bin/frozen-archive.py` must print verify==census rc0
    (it self-refreshes every build; this check catches drift since).

R3. VALUE-MATERIALIZATION DECISION (memo#20 F3): the derived view's value
    materializes only when a yield reader must EXCLUDE archived rows. Measure
    whether any current reader (ledger-census v2, trigger-eta rate model) is
    distorted by FROZEN rows in its denominator/rate. Decision: wire exclusion
    into the affected reader, or document deferral with quantified rationale.
    This is the one step that may require a user decision — if so, it goes to
    open_threads, not acted unilaterally.

R4. GROWTH-MODEL RECHECK (memo#36 falsification hook): read today's dev% from
    the trigger-eta backtest block (printed hourly). Any day >+/-25% REOPENS
    the two-factor model before this review's numbers are cited.

R5. RECORD: append findings as an addendum to memo#36 (the growth-model memo;
    this review is its direct implication) + one notebook line + state.json
    update. Mirror sync per standing publish rule.

## Done definition

- Checklist file live (this file).
- Watch line wired into hourly build, verified rc0 in one live build (step 1).
- Live-fire: at the first post-MET build, checklist executed R1-R5 and recorded
  (step 2 closes the project).

Falsification hook (pinned at source): if the 5000-row crossing passes with NO
watch line emitted by any build (timer or adhoc), the wiring is blind — reopen
step 1. Second hook: if R1 FROZEN share falls below the 12-27 baseline (5%),
the "FROZEN accumulates" premise of TIER-2 is falsified and the derived-view
value question (R3) inverts to "never needed".
## R3 PRE-MEASUREMENT (shipped 2026-12-28 ~10:25 CET, pre-MET step)

Method: matched all 298 frozen-archive rows back to ledger occurrences by
(build, gate, msg); per-gate FROZEN share of alarms computed.

Result (state/ledger-5k-r3-premeasure.json):
- FROZEN share 6.6% (298/4535), concentrated: validate 108/108 (100%),
  surface-drift 86/87, decisions-drift 61/63, sidecar-coverage 33/34,
  notebook-append 8/10; lint-gate/vocab-drift ~1%.
- Reader audit: trigger-eta.py = raw-file growth forecast (FROZEN rows are
  real file rows; exclusion would be WRONG for the 5000-row threshold).
  alarm-ledger-census.py v2 = already class-aware (FROZEN is its output).
  alarm-ledger.py --report = operational per-gate counts w/ cls breakdown,
  not a yield reader.
- VERDICT: no reader distorted -> R3 resolves at MET tick to the
  "document deferral w/ quantified rationale" branch (this file IS that
  documentation). No user decision required. Reversal condition: a yield
  consumer appears that treats --report alarm counts as distinct events.
