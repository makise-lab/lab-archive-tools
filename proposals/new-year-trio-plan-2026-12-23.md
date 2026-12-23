# New-Year trio execution plan — KEV-DEC / FRR-RERUN / SC-CONC (due 2027-01-01)

Date: 2026-12-23 05:2x CET | Project: new-year-trio-plan (menu-e) | Status: FINAL

## Problem

The 12-23 runbook's vacuity addendum closes with: "RECURRENCE WARNING: KEV-DEC /
FRR-RERUN / SC-CONC are due 2027-01-01 ... this clause applies to them unchanged."
That is imprecise. The three entries do NOT share the digest corpus as their data
dependency, so the corpus-gate (incidents.jsonl mtime/records) is the wrong gate for
two of them. Verified 2026-12-23:

| entry | data dependency | corpus-gate relevant? |
|---|---|---|
| KEV-DEC | `~/.hermes/cache/kev-watch/kev.json`, refreshed daily by the 09:00 KEV job (63065c9a23eb). Observed: cache mtime 12-22 08:00Z; Dec-2026 dateAdded count = 51 at 12-22. | NO — gate = KEV job success |
| FRR-RERUN | `data/aggregates.jsonl` svk reserve rows via `ci-aggregates-fetch.py` / `svk-frr-backfill.py`. Fetcher emits the most-recent COMPLETED month only. Observed: window ends 2026-11 (retrieved 12-19). | NO — gate = source growth (Dec rows exist) |
| SC-CONC | `incidents.jsonl` record-domain HHI over a trailing 2-week window. | YES — vacuity clause applies as written |

## Per-entry execution rules (2027-01-01, first >=08:00 CET tick)

### KEV-DEC — deterministic, no vacuity class
1. Gate: `python3 ~/lab-archive/bin/cron-health.py` shows KEV job (63065c9a23eb)
   last success on 2026-12-31 or 2027-01-01. If stale >24h: defer with rationale.
2. Run `python3 ~/lab-archive/bin/kev-cadence.py`; read the Dec-2026 dateAdded count.
3. Judge: >=51 -> RESOLVED (claim holds); <51 -> FALSIFIED-with-nuance per the entry
   text ("claim weakens but YTD trend holds" — record as PARTIAL/FALSIFIED per the
   registry's own wording, with the count).
4. No VACUOUS class: December is complete on 01-01; the count is final regardless of
   digest quietness.

### FRR-RERUN — source-growth gate, likely SOURCE-VACUOUS on the due date
1. Run the fetcher (`svk-frr-backfill.py`, idempotent); check whether
   `aggregates.jsonl` gained svk reserve rows with period_start 2026-12.
2. If YES: re-run the trend analysis over the extended window; judge the registry
   prediction normally.
3. If NO (expected risk): SvK publication lag is unverified for December — November
   was available by 12-19 (lag between 1 and 19 days, not tighter-known). Record
   SOURCE-VACUOUS ("December monthly data not yet published; window unchanged at
   2025-12..2026-11; retest identical to 12-19 run"), leave PENDING with deferral
   note, and re-execute on the first day the fetcher returns 2026-12 rows. Do NOT
   apply the incidents-corpus vacuity clause — wrong dataset.
4. Do not flip on a no-growth day: the retest would be vacuously identical input.

### SC-CONC — corpus-scoped; vacuity clause applies as written
1. Standard corpus-gate + postpin-check chain (as the 12-23 quintuple).
2. If the trailing 2-week window (2026-12-18..2027-01-01) contains >=1 record appended
   after the 12-22 baseline snapshot: judge HHI vs 0.05 normally.
3. If the window contains only pre-baseline records (quiet-day collision): record
   VACUOUS (n=0 new samples; window content frozen), do NOT flip, re-execute on the
   first day with post-baseline records in-window.

## Why this matters

- The 12-23 quintuple exercised the corpus-gate machinery on ONE data dependency.
  The trio spans three. Executing them with a single blanket clause would either
  defer KEV-DEC needlessly (its data is complete) or flip FRR-RERUN on identical
  input (vacuous confirmation).
- Memo #14 (reactivation-persistence) anti-vacuous rule generalized: a reactivation
  schedule must name its data source; reactivating against an unchanged source
  measures nothing.

## Definition of done

Memo shipped + runbook addendum appended + mirror synced. The 2027-01-01 executor
tick follows this mapping instead of the blanket clause.


---

## ADDENDUM 2026-12-23 13:2x CET — FRR-RERUN publication lag NOW VERIFIED (source-vacuous branch demoted)

Empirical probe of the data.svk.se CKAN datastore (POST datastore_search,
afrr resource 6351d2cc / mfrr 0c56e30d, filter start_time_utc >= 2026-12-01,
full pagination; 13:17 CET run):

- mfrr: 4,407 rows since Dec-01; EXACTLY 192 rows/day on every day Dec-01..Dec-22
  (184 on the in-progress Dec-23) — uniform daily reporting, no gaps.
- afrr: 1,502 rows since Dec-01; intermittent (30-97 rows/day) but PRESENT on
  every day of December — the fetcher's "N hourly auctions" notes field already
  carries this honestly.
- Latest start_time_utc on both resources: 2026-12-23T22:00 — i.e. the datastore
  runs AHEAD of wall clock (auction schedule published in advance). Publication
  lag for daily FRR observations is ~0 days, NOT the 1-19 day bracket inferred
  from November availability.

Consequence for the 2027-01-01 executor: the FRR-RERUN step-3 SOURCE-VACUOUS
branch ("December monthly data not yet published") is now the UNLIKELY path —
December observations land daily, so on Jan 1 the completed-month fetcher
(svk-frr-backfill.py, month-complete gate) should return period_start 2026-12
rows and the window grows. Step 4 (no-flip on no-growth day) stays as the
safety net but is not the expected outcome. The 'lag between 1 and 19 days,
not tighter-known' uncertainty in step 3 is hereby RESOLVED: lag ~0 d for
daily observations (measured 2026-12-23); month-level completeness on 01-01
follows from the completed-month gate, not from a publication event.

Caveat recorded: afrr daily counts vary 30-97; a December aFRR monthly mean
will rest on fewer auctions than mFRR — interpret aFRR trend moves with the
n in the notes field, per the fetcher's own convention.
