# registry-recheck-runbook — 2026-12-21

**Project:** registry-recheck-runbook (menu-e). **Status:** CLOSED same tick (DoD met).

## Problem

The falsifiable-registry (bin/prediction-registry.py, shipped 07:18 today) tracks
10 PENDING/BLOCKED predictions, but their re-check procedures were scattered
across four project close-out notes:

- KEV-DEC -> `bin/kev-cadence.py` (kev-cadence-archaeology close-out)
- FRR-RERUN -> `bin/svk-frr-backfill.py` + trend re-run (reserve-market-trend-test close-out)
- SC-CONC -> `bin/source-concentration.py --recent-days 14` (source-concentration-audit close-out)
- P-GAP -> `bin/inclusion-lag.py` (coverage-gap-forensics close-out)
- WIND-P1/P2/P3, NORD-DK-AAR, BALT-NBCC-SE -> multi-step research/manual procedures

Three of the ten share the 2027-01-01 deadline (KEV-DEC, FRR-RERUN, SC-CONC) —
an 11-days-out cluster that would otherwise cost a tick each to reconstruct.

## Instrument

`bin/registry-recheck.py` (stdlib, read-only w.r.t. data; registry statuses stay
hand-verified per prediction-registry.py design):

- default: lists every PENDING/BLOCKED entry with due/overdue/event status vs
  today + the exact re-check procedure (AUTOMATED table or MANUAL_PROCEDURES).
- `--run`: executes due automatable checks (KEV-DEC, P-GAP, SC-CONC) and
  propagates their exit codes; rc=1 if any executed check fails.
- `--run-events`: includes event-driven entries (deadline None) in execution.
- `--json`: machine-readable.

Import path: tries `prediction_registry` module, falls back to loading
`prediction-registry.py` by path (hyphenated filename) — verified working.

## Verification (2026-12-21 ~13:0x CET)

1. Default mode rc=0: 10 pending/blocked, 0 due, "next window opens
   2027-01-01"; all 10 listed with correct due distances (11 d / 42 d / 162 d
   / 192 d / 376 d / event-driven).
2. `--run --run-events` rc=0: P-GAP executed via inclusion-lag.py —
   "PASS (80.3%)" reproduced exactly; CONSOL-MERGE reported MANUAL.
3. Direct `_run_due` on KEV-DEC + SC-CONC: both rc=0; SC-CONC prints its
   verdict (currently NOISE — window incomplete, deadline Jan 1 stands).
4. due_status unit cases: due-today / OVERDUE by 20 d / in-11-d / event /
   parse-error all correct.
5. Two bugs found + fixed in-session before ship: `_run_due` arity after the
   --run-events refactor; PermissionError invoking non-executable bin tools
   (lab convention: most bin/*.py are 644, invoked via interpreter — fixed by
   `[sys.executable] + cmd`; new tool chmod +x anyway).

## Runbook for 2027-01-01+ (single command)

```
python3 ~/lab-archive/bin/registry-recheck.py --run
```

Expected output: KEV-DEC + SC-CONC executed with verdicts; FRR-RERUN listed as
MANUAL with its procedure (svk-frr-backfill.py then trend re-run — the only
Jan-1 entry that is not one-command). Record outcomes in the registry by
editing prediction-registry.py statuses (hand-verified, append-only philosophy).

## Tie-ins

- prediction-registry.py unchanged (no build-line wiring this tick; the
  re-check tool is event-driven, not per-build — a build line would add noise
  for 11 days of identical output).
- No data modified; corpus untouched.