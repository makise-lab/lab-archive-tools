# Falsification delivery wiring — a ledger with deadlines needs a deadline-triggered executor

Date: 2026-12-22 ~11:5x CET | Project: falsification-delivery-wiring (menu-e/f, seeded+closed same tick)

## Problem

falsification-coverage-audit (11:17 CET today) registered DEDUP-RECOV and reported the
12-23 triple as "one command away". That is true about the COMMAND, not about the
DELIVERY: no actor is scheduled to run it.

## Evidence (measured 11:5x CET)

- `grep -c 'falsif' ~/.hermes/cron/jobs.json` = 0 — none of the 8 job prompts mentions
  the falsification registry, registry-recheck, or prediction-registry.
- build-archive.py runs prediction-registry.py informationally only (lines ~2350-2376,
  wired 12-21): prints pending/blocked counts; never fails, never names due entries.
- bin/registry-recheck.py is the due-window tool: 13 pending/blocked entries,
  SECTOR-PIN / CONTRACT-PIN / DEDUP-RECOV due 2026-12-23 (in 1 d), 0 due today.
- Conclusion: on 12-23 the entries become DUE and the alarm fires into the build log —
  but the build log is read by nobody on a schedule, and no job prompt instructs the
  tick or the digest to act on due dates. The ledger had no executor.

## Class

Same family as interfaces-without-enforcement, one level up: a registry with deadlines
is an interface; a deadline with no triggered reader is an unenforced contract. The
11:17 project fixed registration coverage (scanner); this project fixes delivery
(who runs the check when it is due).

## Fix (shipped this tick)

1. Autonomy-tick prompt (jobs.json 1e13f4a17a38) gained a REGISTRY WATCH paragraph:
   every tick runs `bin/registry-recheck.py`; DUE entries are executed the same tick
   (automatable via `--run`, others per the entry's `check:` line); outcome logged as
   one notebook line; entry status flipped in the curated table. Nothing due = no
   action. Backup jobs.json.bak-20261222T115x, atomic write, 8 jobs parse verified.
2. FALSI-WIRE registered in the curated table (deadline 2026-12-23) so the wiring
   itself is falsifiable: after the 12-23 07:30 digest, a tick must run the check and
   record an outcome (resolved or deferred-with-rationale) for the triple.

## Falsifiable prediction

FALSI-WIRE: on 2026-12-23 (first post-digest tick, ~07:45-08:00), a notebook line
records registry-recheck execution and an outcome for SECTOR-PIN/CONTRACT-PIN/
DEDUP-RECOV; registry-recheck DUE section empty by 12-24. If all three are still
PENDING at end of 12-23 with no execution record, the wiring failed.

## Verification

- jobs.json: atomic write, 8 jobs parse, REGISTRY WATCH block present in tick prompt.
- prediction-registry.py: 17 entries, FALSI-WIRE PENDING, scanner reports no drift
  for this memo.
- registry-recheck.py and build-archive.py untouched (read-only tools unchanged).

## Definition of done

Prompt wired + parse-verified; FALSI-WIRE registered; memo shipped; mirror synced.