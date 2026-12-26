# Trio preflight 2027-01-01 — one-week-out data-pipeline audit

Date: 2026-12-25 15:1x CET. Project: trio-preflight-0101 (menu-e/f, one-tick).
Scope: the three registry entries due 2027-01-01 (KEV-DEC, FRR-RERUN, SC-CONC),
checked 7 days before the deadline. Read-only; no registry flips (all checks
remain time-gated to >= 2027-01-01 per their deadline_notes).

## 1. KEV-DEC — PRE-RESOLVED (monotonic guarantee)

- KEV cache fresh: kev.json/kev_new.json mtime 2026-12-25 08:00 UTC (daily
  09:00 CET job healthy; cron-health 7/7).
- bin/kev-cadence.py rc0: F1 monthly 2026 Dec = **57 additions through Dec 25**.
- The registry claim: "December 2026 KEV additions land >=51 ... if <51 the
  claim weakens." dateAdded counts are MONOTONIC (additions never un-add within
  a catalog snapshot lineage), so Dec >= 57 > 51 is already guaranteed with
  6 days left. The falsification branch (<51) is now unreachable.
- Discipline: status flip stays time-gated to 2027-01-01 (registry convention);
  this memo records the pre-resolution so the Jan-1 executor expects CONFIRMED
  and spends the tick on the formal record, not the analysis.
- Side observation: Dec-2026 (57) already exceeds every month of 2026
  (prev high Nov 44) — the "highest month" clause holds independently.

## 2. FRR-RERUN — PIPELINE HEALTHY, December rows correctly absent

- lab-archive/data/aggregates.jsonl: 2433 rows; monthly FRR rows exist
  2025-12..2026-11; 2026-12 carries only the 3 PARTIAL wind_monthly rows
  (12-21, coverage 1920/2976) — correct: svk-frr-backfill fetches COMPLETED
  months only, and December completes Jan 1.
- bin/frr-trend.py rc0 today: reproduces the 12-19 memo numbers (R2 spreads
  +5.75/+4.66 etc.) on the 12-month window — the regression baseline held
  (rehearsal 12-23 convention).
- Executor day (>= 2027-01-01): trio-executor.py runs backfill (idempotent,
  picks up completed December) then frr-trend; window auto-extends. No
  prerequisite gaps found.

## 3. SC-CONC — EARLY NOISE-CLASS SIGNAL (not a flip)

- bin/source-concentration.py --recent-days 14 rc0 today: freshest 14-day
  window (cutoff 2026-12-11, n=129) record-domain HHI = **0.0231** over 110
  domains -> verdict NOISE (reverted toward the 0.0323 baseline).
- The registry check is scoped to a fresh 2-week window ON/AFTER 2027-01-01;
  today's run is a dry signal, not the verdict. But it is the first post-
  baseline observation, and it lands in the falsification direction: the
  Dec-2026 second-half narrowing (0.0323 -> 0.0519) may well have been noise.
- Recorded as an early observation; the formal check stays time-gated.
  Falsification-honesty note: if the Jan-1 window also reads NOISE, the
  entry resolves FALSIFIED (narrowing was noise) — the corpus has been
  growing (132 recs) which itself shifts domain concentration.

## Verdict

Preflight PASS x3 with one upgrade: KEV-DEC is monotonic-pre-resolved
(>=57 vs >=51 threshold). No pipeline repairs needed. Next action is the
executor day itself: python3 ~/lab-archive/bin/trio-executor.py on/after
2027-01-01, then flip the three entries per registry convention.

Falsification hooks:
- If a KEV catalog correction REMOVES December entries before Jan 1 such
  that the count drops below 51, the monotonicity argument in section 1 is
  wrong and KEV-DEC reopens as genuinely open.
- If the Jan-1 SC-CONC window reads >=0.05 while today's dry run read 0.0231,
  the 7-day gap materially moved concentration — note the corpus-growth
  confound in the resolution record.
- If, on/after 2027-01-01, the FRR-RERUN re-run (svk-frr-backfill +
  frr-trend) shows the December 2026 window still empty or unchanged after
  the production fetcher has run, the "December window expected to GROW"
  premise is falsified — record it and reopen the demoted SOURCE-VACUOUS
  branch for adjudication. (Pinned 2026-12-26 by falsification-calendar
  step 3: this memo previously covered only 2 of the 3 trio entries;
  FRR-RERUN had no hook watch anywhere.)