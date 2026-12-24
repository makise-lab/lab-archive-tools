# WIND-P1 pre-rehearsal — step 1: data path, baseline, tension finding (2026-12-24)

Date: 2026-12-24 ~05:4x CET (tick 05:30) · Project: `wind-p1-rehearsal` (seeded this tick) · Tag: menu-e
Pattern: extends trio-check-rehearsal (12-23) + trio-executor (12-24 04:47) to the next
registry entry: WIND-P1, due 2027-02-01 (39 d out), check: "monthly-wind-coupling re-run:
aggregates.jsonl wind-share + SvK FRR spread" (source: wind-coupling-test-2026-12-21.md).

Goal: by 2027-01-15, WIND-P1 executes as ONE command with a recorded baseline and an
unambiguous falsification criterion — zero improvisation on the executor day.
Step plan: (1) data-path audit + baseline + tension finding [THIS TICK];
(2) build bin/wind-coupling.py, regression-verified vs the 12-21 memo correlation table;
(3) operationalization stamp (registry deadline_note / runbook) + memo close + mirror sync.
DoD: single-command check + pinned operationalization + baseline recorded, all before
the 2027-02-01 due date.

## Step 1 findings

### 1. Data path audit (read-only)

- Wind share: `bin/ci-aggregates-fetch.py` fetch_wind_monthly() -> aggregates.jsonl
  variable_code `energy-charts/wind-share/se-national` (national, ISE-modeled; @60min
  variant for 2025-12 only). Coverage now: 2025-12 .. 2026-12; the 2026-12 row (37.8%)
  was retrieved 12-21 = PARTIAL MONTH, not usable as the final December value.
- mFRR prices: `bin/svk-frr-backfill.py` (idempotent, rc0-verified in trio rehearsal) ->
  `svk/mFRR-price/<zone>/<up|down>` monthly. Coverage now: 2025-12 .. 2026-11 only.
- Join key: period_start month. Executor prerequisite (after 2027-01-31): re-run BOTH
  fetchers so complete 2026-12 + 2027-01 rows exist on both sides; the Dec-2026 wind row
  must be re-fetched (current row is mid-month).

### 2. Baseline join table (12 months, computed this tick from live aggregates.jsonl)

Down-spread = mFRR down minus up, EUR-MW monthly (12-21 memo convention).

| month   | wind% | SE1   | SE2   | SE3    | SE4    |
|---------|-------|-------|-------|--------|--------|
| 2025-12 | 34.2  | +2.24 | -0.59 | -10.03 | -19.14 |
| 2026-01 | 22.0  | -7.09 | -11.45| -19.12 | -20.84 |
| 2026-02 | 22.3  | -2.73 | -5.87 | -16.95 | -19.86 |
| 2026-03 | 39.6  | +23.75| +18.97| -3.75  | -23.32 |
| 2026-04 | 35.2  | +25.47| +7.53 | -2.48  | -15.56 |
| 2026-05 | 31.0  | +8.51 | +1.18 | -9.03  | -14.17 |
| 2026-06 | 27.3  | +9.88 | +7.03 | -9.48  | -19.49 |
| 2026-07 | 32.3  | +21.16| +15.38| -4.70  | -24.65 |
| 2026-08 | 29.9  | +17.25| +7.80 | -1.60  | -13.34 |
| 2026-09 | 31.3  | +18.48| +6.07 | -3.35  | -25.81 |
| 2026-10 | 44.3  | +11.59| +1.30 | -1.60  | -43.12 |
| 2026-11 | 38.2  | +6.27 | +0.15 | -4.44  | -33.11 |
| 2026-12 | 37.8* | --    | --    | --     | --     |

*partial month (retrieved 12-21). mFRR side ends 2026-11.

### 3. TENSION FINDING — the prediction's rationale contradicts two sibling memos

WIND-P1 as registered: "Dec-2026/Jan-2027 wind share >35% months keep SE1/SE2 down-spread
at or above ~+10 EUR-MW (winter baseline elevation)."

(a) The "(winter baseline elevation)" rationale is contradicted by the lab's own
    12-19 seasonality result (reserve-market-trend-test-2026-12-19.md, Result 3):
    down-prices in SE1-SE3 "peak in SPRING (Mar-May, 20-30 EUR-MW) and fall toward
    winter — contrary to a winter-scarcity prior." The baseline table confirms: the three
    winter months (Dec25, Jan26, Feb26) are the LOW-spread or negative months of the
    window. Winter does not elevate the SE1/SE2 spread baseline; spring does.

(b) The conditional form already fails in-sample for SE2. Months with wind >35% in the
    source window: Mar (39.6), Apr (35.2), Oct (44.3), Nov (38.2). Spread >= +10 holds
    for SE1 in 3/4 (Mar +23.75, Apr +25.47, Oct +11.59; Nov +6.27 fails) and for SE2 in
    only 1/4 (Mar +18.97; Apr +7.53, Oct +1.30, Nov +0.15 fail). So "keep SE1/SE2 ... at
    or above ~+10" was already half-falsified inside the window that motivated it.

Implication: the executor should expect FALSIFICATION-or-refinement on 2027-02-01, and
the operationalization must be pinned BEFORE the executor day, not improvised on it:
  - which months qualify (Dec-2026 AND Jan-2027, or either >35%?)
  - both zones required, or either zone (SE2 is the fragile side)?
  - threshold strictness ("~+10": >= +10? >= +9? within noise?)
  - what counts as the falsification outcome vs. a refinement (P2-style window argument)?
Recommendation: stamp the operationalization into the registry deadline_note / runbook
in step 3 of this project (append-only), sourced from the 12-21 memo's own pre-registration
text plus the corrections above.

### 4. Tool GAP (same class as the 14:47 trio finding)

No single-command coupling re-run exists: the 12-21 analysis was manual (scratch), and
bin/frr-trend.py covers spreads/slopes only — not the wind-share join or the correlations.
Step 2 builds bin/wind-coupling.py (stdlib, read-only, arbitrary window, regression-verified
against ALL 12-21 memo numbers: level/first-diff/partial/detrended r per zone) plus a
--p1 mode that evaluates the threshold check once the operationalization is pinned.

## Registry watch note

Registry recheck this tick: 0 DUE (next window 2027-01-01 trio; WIND-P1 in 39 d).
No deferral rule engagement (nothing due before/after the 07:30 digest boundary).
---

## Step 2 addendum — 2026-12-24 ~06:0x CET (tick continuation): tool built + regression PASSED

`bin/wind-coupling.py` built (stdlib, read-only, never writes). Default window = every month
where wind share AND all 4 zones x up/down mFRR prices exist (auto-extends as fetchers add
rows; --start/--end override; --json available).

**Regression vs the 12-21 memo: 16/16 numbers reproduce exactly** (4 zones x level /
first-diff / partial / detrended r, incl. all t-values and significance labels), window
2025-12..2026-11 n=12. Per the 2026-12-23 convention this verifies the tool, it is NOT an
independent-machinery check.

Two conventions had to be recovered to reproduce the memo (both now documented in the tool
docstring):
1. **Load control uses the corrected `@60min` variant** for 2025-12 (load 12656.1 vs base
   3164.0). Dedup = last-wins by `retrieved_utc` across base + @60min variants of
   wind-share and load. With the base-only load series the partial correlations come out
   SE1 +0.506 / SE2 +0.431 / SE3 +0.763 / SE4 -0.692 — wrong. With the @60min variant:
   +0.540 / +0.439 / +0.862 / -0.656 — exact memo match. The 12-21 analysis evidently used
   the corrected variant (consistent with its own note that the 2025-12 wind row "uses the
   corrected @60min variant").
2. **Partial-correlation t uses df = n-2** (the memo's recorded t-values 2.03 / 1.54 / 5.38
   / -2.75 reproduce only with n-2; the textbook convention is n-3). Significance labels are
   identical under either df on this corpus, so only the t-values were affected.

**--p1 mode** implements the threshold check with the tool's literal-reading defaults:
months = the two months after the last complete month (Dec-2026 + Jan-2027), each month
evaluated only if wind share >35% (non-qualifying month = vacuous, not a fail); zones
SE1+SE2 with require=ALL; threshold spread >= +10.0 EUR-MW strict. Flags override all four
(--p1-months / --p1-zones / --p1-require ALL|EITHER / --p1-ge). Partial-month rows
(retrieved before month end — e.g. the current 2026-12 wind row) are flagged and force
VERDICT INCONCLUSIVE (rc 2), never PASS. Branch-tested live: PASS (2026-03 -> rc 0),
FAIL (2026-11 -> rc 1), INCONCLUSIVE (missing/partial -> rc 2).

## Step 3 addendum — operationalization stamp (PROVISIONAL, user veto window open)

Stamped into the WIND-P1 registry `deadline_note` (append-only): the executor is the single
command `python3 bin/wind-coupling.py --p1` with the defaults above; prerequisite = re-run
`bin/ci-aggregates-fetch.py` AND `bin/svk-frr-backfill.py` after 2027-01-31 so complete
2026-12/2027-01 rows exist on BOTH sides. The four step-1 open questions are resolved by
the literal pre-registration reading (ALL-zones, strict >= +10, both months each gated at
>35%); ALL-vs-EITHER is the one genuinely ambiguous point (SE2 is the fragile side per the
in-sample half-falsification) and stays in open_threads for user override before 2027-02-01.
The stamp is marked PROVISIONAL in the registry so the executor day cannot mistake it for a
user decision.

## Definition of done — status

- [x] Single-command coupling check exists (`bin/wind-coupling.py`, regression 16/16).
- [x] Operationalization pinned (provisional stamp; user veto window open until 2027-02-01).
- [x] Baseline recorded (step-1 table, 12 complete months + partial 2026-12).
- [x] Mirror sync (lab-archive-tools) — done with this addendum's commit.
