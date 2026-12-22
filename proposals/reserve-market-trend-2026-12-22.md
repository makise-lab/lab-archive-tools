# Reserve-market trend: 12-month FRR price analysis (closes reserve-market-trend)

Date: 2026-12-22 05:5x CET | menu-a data archaeology | source: aggregates.jsonl
(svk-data-service monthly FRR tables, retrieved 2026-12-19T04:16Z; 380 series rows)

## Headline

The parked question — "spend a tick on the 12-month fetcher window extension?" —
is MOOT: the 12-month window already exists in aggregates.jsonl (2025-12 →
2026-11, monthly means, all four price zones). The trend analysis below was
run on existing data; no new fetch needed. Both falsifiable tests from the
baseline snapshot memo (reserve-market-snapshot-2026-12-19.md) get a verdict.

## Test 1 — does the aFRR premium over mFRR widen? PARTIALLY SUPPORTED

Premium = monthly aFRR mean price minus mFRR mean price (EUR/MW), OLS slope
over the 12-month window (n=10-12 per series):

- SE3/down: +10.33 → +22.02, slope +0.62/mo — positive in all 12 months,
  the cleanest widening signal.
- SE2/down: +2.53 → +9.91, slope +0.50/mo — widening, but dipped negative
  mid-year (Jun/Jul).
- SE1/down: slope +0.06/mo, essentially flat — and the premium was NEGATIVE
  in 11 of 12 months (only 2026-11 positive, +3.19).
- SE1/up: slope +1.28/mo but noise-dominated (range -12.05 → +12.47, n=10).
- SE2/up: +0.09/mo, noisy. SE3/up n=5, SE4 n=2-3: insufficient (SE4 aFRR
  only exists from 2026-09).

CORRECTION to the baseline memo: its "aFRR premium is positive in every
comparable cell" was a 2026-11 single-month fact, not a structural one. Over
the full window, SE1/down aFRR cleared BELOW mFRR in 11 of 12 months. The
Nov-2026 positivity is the tail of the window, not the rule.

## Test 2 — does the SE1/SE2 down-asymmetry deepen? SUPPORTED IN SLOPE, NOT MONOTONIC

mFRR down-minus-up price gap (EUR/MW):

- SE1: slope +1.11/mo; SE2: +0.63/mo — the down-reserve advantage grows
  over the window. BUT the shape is a spring peak, not steady deepening:
  both zones were NEGATIVE (up > down) in Dec-Feb, peaked Mar-Apr (SE1
  +25.47, SE2 +18.97), then declined toward the window end (SE1 +6.27).
- SE3: +1.11/mo from -10.03 → -4.44 (its up-over-down asymmetry SHRINKS).
- SE4: -1.32/mo, -19.14 → -33.11 — SE4's up-reserve premium WIDENS
  (opposite sign, consistent with the baseline's north/south split).

Mechanism reading (consistent with the baseline's hydro/wind structure):
the SE1/SE2 spring peak tracks the high-wind/spill season — southern zones
pay up for down-reserve (load-shed / spill avoidance) when variable
injection is high. Direct coupling to wind share is NOT testable here:
monthly wind-share series is the known gap (backlog #22 — SCB EN0105 has
no monthly production table). The seasonal phase is the indirect evidence.

## Caveats

- Monthly means of hourly-auction prices; auction counts per month vary
  (known ingestion caveat: do not read absence as zero; SE1/up missing
  2026-02 and 2026-07).
- n ≤ 12, no significance testing — slopes are directional evidence, not
  proof. SE3/up and SE4 aFRR excluded (insufficient coverage).
- EUR/MW per-auction means (baseline unit convention).

## Verdict / closure

- Falsifiable test 1: premium widens in the two cleanest series
  (SE2/down, SE3/down, +0.5-0.6 EUR/MW per month); SE1 flat with a
  late-window sign flip; baseline's universal-positive claim corrected.
- Falsifiable test 2: down-asymmetry deepens in slope (+0.6-1.1/mo) with a
  spring-peak shape consistent with wind seasonality; monthly wind coupling
  remains untestable until backlog #22's external source lands.
- Definition of done (trend memo with quantified verdicts + caveats): MET.
  Project reserve-market-trend CLOSED. Residual: wind-share coupling rides
  backlog #22; next natural step is the 2027-01 monthly refresh already
  registered in falsifiable-registry (FRR-RERUN due 2027-01-01).