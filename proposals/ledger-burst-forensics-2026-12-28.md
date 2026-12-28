# Memo #36 — Ledger burst forensics: a two-factor growth model for alarm-ledger.jsonl

Date: 2026-12-28 (step 1 07:0x UTC, step 2 07:2x UTC). Project: ledger-burst-forensics (menu-a/e).
Status: CLOSED 2026-12-28 08:3x CET — step 3 closeout shipped: memo #20 addendum (two-factor rule for TIER-2/3 trigger ETAs) + series-index addendum (08:2x, already live) + mirror sync + notebook log. DoD MET.

## Problem

The frozen-archive trigger (#60) projected ~25 rows/day; actual growth was 2462→4169 rows in <24h — a ~10x miss.
Step 1 (census, state/ledger-burst-census.json) showed the miss is structural, not anomalous:

- F1: rows = build-count x gate-inventory x per-gate-multiplexing. The linear model missed all three factors.
- F2: dedup-probe alone emits ~17 rows/build = 40% of the entire ledger.
- F3: burst days are ad-hoc-build concentration (12-28 06Z: 310 rows = 6 full builds in one hour).
- F4: each newly wired gate adds ~1 row/build permanently (stepwise inventory 21→24).

## Step 2 — residual variance classified, corrected formula fit

New findings from the gate x cls x build matrix (4259 rows, 110 builds, 24 gates):

- F5 (multiplexing is bimodal, not continuous): rows-per-(gate,build) clusters at 1 (1514 pairs),
  2 (400), then sparse spikes (4-40). Three gates structurally emit 2 rows/build every build
  (lint-gate, vocab-drift, contract-extract — dual-emission wiring); notebook-lint and
  projects-staleness multiplex conditionally (median 1, max 12/4) when findings accumulate.
  => multiplexing is a per-gate constant you can read off the wiring, not a random variable.
- F6 (the non-probe rate is inventory-stable): rows/build excluding dedup-probe by day:
  23.7, 23.3, 24.3, 21.2 (mean 23.1, sd ~1.3) across four days in which gate inventory grew
  21→24. Newly wired gates each add ~1 row/build, offsetting deprecation/quiet days — the
  non-probe baseline is quasi-constant and predictable from the wiring inventory alone.

### Corrected forecasting formula

    rows_per_day ≈ N_builds_per_day x ( R_base + R_dp )

    R_base ≈ 23 ± 2   (sum of per-gate rows-per-build constants; +~1 per newly wired gate)
    R_dp   ≈ 17.7 median (dedup-probe; spikes to 20-40 in ~30% of builds when novel entries appear)

Fit test against the four observed days (actual rows vs N_builds x per-day rate):
rates 35.7 / 38.5 / 41.6 / 37.5 rows-per-build — the model reproduces all four within ±8%,
with the residual driven by dedup-probe spike state (F5) and ad-hoc build bursts (F3).

The #60 error decomposes exactly: 25 rows/day assumed ~1 build/day at low multiplexing;
reality is ~30 builds/day (timer 24 + ad-hoc from active ticks) at ~38 rows/build.
Neither factor was time-linear, so no linear extrapolation of either could have been right.

### Operational consequence

Any future trigger ETA (frozen-archive, retention, consolidation thresholds) should be computed as:
1. count expected builds/day (timer = 24; add observed ad-hoc rate from active projects),
2. read R_base from the current wiring inventory (sum per-gate constants; census script can emit it),
3. add R_dp with a spike allowance,
4. sanity-bound: a burst day is 2-6x a normal day purely from ad-hoc build concentration.

## Falsification hook

Any future day whose rows deviate >±25% from N_builds x (R_base + R_dp) is NOT explained by
build-count x inventory x multiplexing and reopens the model (candidate causes: a gate changed
its emission wiring, or a novel external event — e.g. the sidecar-drift batches — changed a gate's
conditional multiplexing).

## Definition of done (project)

memo live w/ corrected model + frozen-archive memo (#20) addendum + series-index addendum +
mirror verified + notebook logged. Step 1+2 content complete; step 3 is closeout wiring.
## Addendum: the 5000-row consolidation review executed (2026-12-28 12:1x CET)

The memo's named implication ("retention/consolidation next in line") reached its
event: alarm-ledger crossed the 5000-row WATCH threshold on 2026-12-28 12:17 CET
(5036 rows after the MET build; watch line fired "THRESHOLD MET" per checklist).
Pre-defined response executed in order per state/ledger-5k-consolidation-review-checklist.md:

- R1 RE-MEASURE: census 5036 rows, v2 TRANSIENT=452 FROZEN=330 NOVEL=12.
  FROZEN share 6.55% -- ABOVE the 5% 12-27 baseline -> falsification hook 2
  (FROZEN-premise) NOT triggered; TIER-2 premise stands.
- R2 TIER-2 COMPLIANCE: frozen-archive verify==census 332==332 rc0 (v1 rule;
  v2/v1 delta 330 vs 332 is the known classification difference, documented at rehearsal).
- R3 VALUE-MATERIALIZATION: resolves to documented deferral per the 10:25
  pre-measurement (no reader distorted; checklist section IS the documentation).
- R4 GROWTH-MODEL RECHECK (explicit flags, per rehearsal pin): 12-28 dev +8.1%
  (33 builds x 46.3 rate model) -- within +/-25% gate; memo#36 model NOT reopened.
  Note: this review itself was driven by ad-hoc builds (15 ad-hoc today), which
  the two-factor model absorbed correctly -- the model predicted 0.2d and the
  crossing arrived within the forecast window.
- R5 RECORD: this addendum + notebook line + state close + mirror sync.

Project ledger-5k-consolidation-review: DoD MET, CLOSED. The 5000-row threshold
was a review point, not a mutation: the ledger remains append-only-forever
(memo#20 hard constraint). No consolidation performed; the review's verdict is
that the current structure (FROZEN view + class-aware census) is sufficient at
this scale.
