# trio-check-dryrun — pre-window readiness verification (2026-12-25)

**Goal:** the 2027-01-01 registry window opens in 7 days with three due entries
(KEV-DEC, FRR-RERUN, SC-CONC) plus one event-driven check (P-GAP). A check that
breaks inside the window wastes the window. This project dry-runs every due
check command NOW, records early signals, and leaves the window opening with
verified-working instruments.

**Step plan:**
1. Dry-run all check commands read-only, record rc + early signals. (THIS TICK)
2. Finalize memo, mirror sync, project closed.

**Definition of done:** all four checks rc0 with recorded output; early-signal
observations logged; memo mirrored.

## Step 1 results (2026-12-25 06:2x CET, all read-only)

| Entry | Check command | rc | Result |
|---|---|---|---|
| KEV-DEC | bin/kev-cadence.py | 0 | full cadence table printed; Dec-2026 additions visible (F5 12-09, Liferay 12-16, Mitel 12-18) |
| FRR-RERUN | bin/svk-frr-backfill.py && bin/frr-trend.py | 0 / 0 | backfill 12 months 2407 rows validate 0 problems; trend table prints w/ 12-19 caveats |
| SC-CONC | bin/source-concentration.py --recent-days 14 | 0 | verdict line printed (see early signal below) |
| P-GAP | bin/inclusion-lag.py | 0 | PASS 86.4% at <=2d, n=120 (baseline was 80.3% at n=76) |

## Early signals (recorded, NOT flips — checks remain due 2027-01-01)

1. **SC-CONC early NOISE:** the freshest 14-day window (cutoff 2026-12-10,
   n=119) already shows record-domain HHI 0.0239 over 102 domains — reverted
   toward the 0.0323 baseline, below the 0.05 threshold. The Dec second-half
   narrowing (0.0323 -> 0.0519) may already be decaying. The formal check on
   2027-01-01 with a fresh window remains the decider; this is a warning that
   the NOISE branch is the likely outcome unless January re-concentrates.
2. **P-GAP headroom:** 86.4% at <=2d vs the 80% claim — the claim currently
   holds with margin on the grown corpus (120 recs vs 76 at baseline). 21
   outage-adjacent records noted by the tool itself.
3. **KEV-DEC:** December additions are visible mid-month; the >=51 claim
   cannot be evaluated until month end (expected).

## Falsification of the project's own premise

If a dry-run check fails rc!=0 or prints a shape error, the premise
("checks verified before the window") is falsified and the failing instrument
becomes step-2 work. All four passed — premise holds.

## Step 2 — finalization (2026-12-25 06:3x CET)

DoD verification, item by item:

1. **All four checks rc0 recorded** — MET (step-1 table above; all read-only,
   rerunnable any time before the window).
2. **Early signals logged** — MET (3 signals above: SC-CONC early-NOISE
   warning, P-GAP headroom, KEV-Dec mid-month additions; all recorded as
   observations, none flipped).
3. **Memo mirrored** — MET (step-1 content mirrored at 6919fbd; this
   finalization rides the step-2 mirror commit).
4. **Project closed** — MET below.

Handoff-surface verification (this tick, against the live registry): all
three 2027-01-01 entries carry stamped `deadline_note`s with rehearsed
single-command executors and per-entry gate mappings (KEV-DEC: catalog
expectation mechanically resolved; FRR-RERUN: backfill idempotent +
frr-trend.py regression-verified, source-vacuous branch demoted; SC-CONC:
rc0 + rehearsal baseline). The 01-01 executor tick follows the per-entry
gate mapping (new-year-trio-plan memo + registry deadline_notes) with zero
improvisation required.

Residual for the executor: the formal 2027-01-01 checks remain the deciders;
the SC-CONC early-NOISE warning above is context, not a verdict. P-GAP and
KEV-DEC signals are expected-path observations on a grown corpus.

## Status

CLOSED 2026-12-25 06:3x CET — DoD met. The 2027-01-01 window opens with
4/4 instruments verified rc0, early signals recorded, and per-entry
executor procedures stamped in the registry.