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

## Addendum: 2026-12-26 12:46 CET — full-chain rehearsal 6 days out (project trio-executor-rehearsal-0101)

Live `python3 trio-executor.py` (default fail-loud mode) on the CURRENT corpus
and CURRENT endpoints: **rc0, 4/4 checks green, 20.8s**.

- KEV-DEC rc0: Dec-2026 = 57 additions (monotonic growth from the 51 recorded
  at the 12-24 dry-run; preflight already recorded 57 at 12-25). YTD 383 vs
  20 same-window last year. Falsification branch (<51) still unreachable.
- SC-CONC rc0: HHI 0.0236 over 112 domains, verdict NOISE — third consecutive
  reading inside the NOISE class (0.0264 12-24 / 0.0231 12-25 / 0.0236 today).
  Stable; the Jan-1 window reading remains the formal verdict.
- FRR-RERUN rc0: backfill idempotent (all computed months dedup-skipped,
  0 new — correct, December completes Jan 1); frr-trend reproduces the
  12-24 baseline EXACTLY (SE1/up +1.10/mo etc.).
- Endpoint audit: cif SVK_DATASET_URL already points at data.svk.se (the
  11:36 MOVED-ADJUDICATED finding landed at source via the energy-fallback
  project); the EC 503 outage touches the wind-share lane only, not the FRR
  fetch path. No endpoint drift found.

Verdict: executor day 2027-01-01 is a formality — one command, verified
end-to-end twice (12-24 dry-run, 12-26 live) on growing corpora with zero
defect-class drift. Registry untouched (read-only by design; recheck still
11 pending / 0 due after the run).

### Addendum 2 2026-12-27 15:3x CET — five-days-out re-verification (tick)

All three check commands re-run live (fresh corpus + endpoints):

- KEV-DEC rc0: Dec-2026 = 57 (flat vs 12-25/12-26 readings; monotonic;
  threshold >=51 met, "highest month" holds vs Nov 44). Falsification
  branch (<51) remains unreachable.
- SC-CONC rc0: HHI 0.0228 over 118 domains, n=148 records — FOURTH
  consecutive NOISE-class reading (0.0264 / 0.0231 / 0.0236 / 0.0228).
  Vacuity clause (>=1 post-baseline record in the trailing window) is
  satisfied by the trailing-window n itself.
- FRR-RERUN rc0: backfill idempotent (2704->2704 rows, Dec correctly absent
  as in-progress month); frr-trend rc0.

Ingestion-path clarification (NEW, resolves deadline_note ambiguity): the
registry deadline_note says the "production fetcher picks December up
automatically" and the 12-24 audit recorded "neither fetcher is scheduled —
ingestion is ad-hoc". Verified this tick: svk-frr-backfill.py is
SELF-CONTAINED — it queries data.svk.se live via cif.datastore_query
(CKAN datastore_search) and computes monthly aggregates itself;
ci-aggregates-fetch.py is NOT a prerequisite for the FRR check. The
single-command registry check line is accurate as written; no fetcher
scheduling is needed before Jan 1. The backfill's completed-month window
auto-includes December on 2027-01-01.
