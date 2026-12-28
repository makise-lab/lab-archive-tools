# Memo #37 — Event-horizon watch: one ETA-sorted table of every pending watch condition

Date: 2026-12-28 (shipped 10:3x CET step 1+2; blind-spot fix 11:3x; closeout 12:0x CET).
Project: event-horizon-watch (menu-e). Status: CLOSED — DoD MET at closeout.

## Problem

By 2026-12-28 the lab carried 5+ concurrently-pending watch conditions
(alarm-ledger 5000-row threshold, ledger 2MB, corpus >=172 records, s1 15th
resolution, 8 registry time-gates, frozen-archive MET record). Every tick
re-derived "what is coming next" by hand from state.json prose and scattered
tool invocations — error-prone and slow, and it had already missed one class
of condition (see F2).

## Design

bin/event-horizon.py aggregates every pending watch condition into one
ETA-sorted horizon table. Sources are the authoritative instruments
themselves (alarm-ledger.jsonl counts, trigger-eta.py forecasts,
corpus-172-readiness.py, registry-recheck.py, s1-shape-baseline.json,
frozen-archive-meta.json, hook-verdicts.py deadlines) — the aggregator never
re-implements a threshold rule, it reads each instrument's own status. Each
row carries: ETA in days, event id, status, current value, and a response
pointer (the checklist or command to run when the event fires). rc2 on a
failed source (degraded row, never a silent gap). Nearest-3 line is wired
into the hourly build non-fatal (ledger-census pattern), so the horizon is
tick-free observable.

## Findings

- F1 (aggregation value): first run tracked 16 conditions; nearest event
  (ledger-5k, 4717/5000, ETA 0.2d) matched hand-derivation from the previous
  tick — the tool converts a multi-source derivation into one command.
- F2 (EH-1 fired on day one, in the blind-spot direction): the tool's own
  docstring claimed "every pending watch condition" but section coverage read
  only registry + thresholds. Time-bounded memo hooks pinned solely in
  hook-verdicts.py were invisible. Concrete instance: H18-3 (sidecar-actor,
  armed 14:17 CET same day) would not have appeared until some tick happened
  to read the curated table. Fixed 11:3x CET: horizon section 7 scans
  hook-verdicts PENDING conditions for concrete deadlines <=30d; tracked
  16->20. The falsification hook fired and was repaired inside one day —
  the hook earned its keep immediately.
- F3 (adjudication noise documented): H20-2 renders OVERDUE because
  2026-12-01 is a cohort boundary inside the condition text, not a check
  date. Left as-is; a future deadline-parser must not treat in-condition
  dates as deadlines.

## Standing use

- Any tick: `python3 ~/lab-archive/bin/event-horizon.py` answers "what is
  next" in one command; the hourly build line answers it without a tick.
- The response pointers make threshold-crossing ticks pure execution
  (frozen-archive / ledger-5k pre-build discipline, one level up: watching
  the watchers).

## Falsification hooks (pinned at source 2026-12-28, restated here for the ledger)

- EH-1 (CORE): an event fires in an authoritative source but is absent from
  the horizon table = aggregator blind spot; reopen and extend section
  coverage. (Fired once on day one in the coverage direction; repaired.)
- EH-2 (SCOPE): a horizon ETA off by more than +/-50% vs the actual fire
  (frozen-archive fired 13d early — memo#36 class) = rate-source recheck
  required; the two-factor model or the source selection is wrong.

## Definition of done — MET

Tool rc0 on 19-20 tracked conditions; nearest-3 build line live and rc0;
blind-spot fix shipped same day; hooks pinned at source and restated in
ledger; series-index addendum; mirror synced; notebook logged.