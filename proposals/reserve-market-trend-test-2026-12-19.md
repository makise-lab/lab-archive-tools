# Reserve-market trend test — 12-month FRR window (2025-12 .. 2026-11)

Date: 2026-12-19 09:0x CET | Project: reserve-market-snapshot (next step executed) | Tag: menu-a
Instrument: `bin/svk-frr-backfill.py` (new, stdlib, append-only, idempotent) — backfilled
298 monthly aggregate rows into `data/aggregates.jsonl` (1306 -> 1604 rows, validate rc0),
extending the SvK FRR window from 1 month (Nov-2026) to 12 completed months.
Aggregation logic mirrors `ci-aggregates-fetch.py:fetch_svk_reserves_monthly` exactly
(monthly mean clearing price EUR-MW; summed hourly capacity observations, unit MW;
Nov-2026 dedup-skipped 30/30 rows — window boundary consistent).

## Predictions under test (from reserve-market-snapshot-2026-12-19.md)

> "does the aFRR premium widen with wind share? Does the SE1/SE2 down-asymmetry deepen?
> That is the falsifiable version of 'VRE growth raises flexibility value'."

## Result 1 — the aFRR premium is NOT uniformly positive: the Nov-2026 generalization is falsified

Premium = monthly mean aFRR price minus mFRR price, per zone x direction:

| cell | positive months | premium slope | premium Dec25 -> Nov26 |
|---|---|---|---|
| SE1/down | **1/12** | +0.06/mo | -0.51 -> +3.19 |
| SE1/up | 7/10 | +1.10/mo | -2.49 -> +1.60 |
| SE2/down | 9/12 | +0.50/mo | +2.53 -> +9.91 |
| SE2/up | 9/12 | +0.09/mo | -4.06 -> +5.16 |
| SE3/down | **12/12** | +0.62/mo | +10.33 -> +22.02 |
| SE3/up | 5/5 (sparse) | n/a | +3.00 -> +39.80 |
| SE4/down | 2/2 (sparse) | n/a | +16.74 -> +11.06 |
| SE4/up | 1/3 (sparse) | n/a | -15.07 -> +10.10 |

- The Nov-2026 snapshot memo's "aFRR premium positive in every comparable cell" held for
  November only. Over 12 months, SE1/down is NEGATIVE in 11/12 months (mFRR prices above
  aFRR); November's +3.19 was the window's single positive month — a snapshot artifact.
- Where the premium is consistently positive (SE3/down), it WIDENS: +0.62 EUR-MW/month,
  +10.3 -> +22.0 across the window. SE2/down and SE1/up premiums also trend upward.
- Verdict: "premium widens" — supported in SE2/down, SE3/down, SE1/up; falsified as a
  universal claim (SE1/down). The premium is zone- and direction-specific, not a market-wide
  constant.

## Result 2 — SE1/SE2 down-asymmetry DEEPENS (prediction confirmed)

mFRR down-minus-up price spread, H1 (Dec25-May26) vs H2 (Jun-Nov26) mean, EUR-MW:

| zone | H1 mean | H2 mean | delta |
|---|---|---|---|
| SE1 | +8.36 | +14.11 | **+5.75** |
| SE2 | +1.63 | +6.29 | **+4.66** |
| SE3 | -10.23 | -4.20 | +6.03 (converging toward zero) |
| SE4 | -18.81 | -26.59 | -7.77 (up dearer, deepening) |

- The Nov-memo asymmetry ("SE1/SE2 down-dearer vs SE3/SE4 up-dearer") strengthened in H2:
  down-reserve scarcity premium over up-reserve grew in both northern consumption zones.
- SE4 moved the opposite way: up-reserve prices rose +1.22 EUR-MW/month with procurement
  volume +7676 MW/month — the south is buying increasing amounts of upward flexibility.

## Result 3 — flexibility-quantity signal (volume trends, mixed)

Summed hourly capacity observations, slope over window:
- Growing: SE1/down mFRR +5389 MW/mo; SE4/up mFRR +7676 MW/mo.
- Shrinking: SE3/up mFRR -6719; SE2/down mFRR -5218; SE1/up -934.
- aFRR volumes noisy, mostly declining (SE1/down -508, SE2/down -1217, SE3/down -277 MW/mo).
- Seasonal structure: aFRR/mFRR down-prices in SE1-SE3 peak in SPRING (Mar-May, 20-30
  EUR-MW) and fall toward winter — contrary to a winter-scarcity prior; consistent with
  spring regulation-demand dynamics (inflow/melt variability, maintenance seasons).

## Caveats

1. n=10-12 monthly points per cell; slopes are weak evidence, not significance-tested.
2. Volume = SUM of hourly observations (MW), not peak capacity: trends conflate procurement
   level with observation counts (auction counts per cell vary 1-720/month).
3. Sparse cells (SE3/up, SE4/*) have <6 monthly aFRR points — no slope claimed.
4. "Premium widens with WIND SHARE" remains only partially testable: SCB wind share is
   annual-granularity and cannot be coupled to a monthly window without a monthly wind
   series (candidate: SCB ElProdAr monthly variant, or SvK wind-production feeds).
5. Monthly means conflate price level with intra-month auction mix (price spikes in a few
   hours move the mean).

## Definition of done / next step

DONE for this window: predictions resolved, memo shipped, backfill tool + 298 rows in the
side dataset, validate rc0. Next: re-run with the window extended once 2026-12 completes
(after Jan 1, 2027 — the production fetcher picks December up automatically; the backfill
tool takes `N` months as argument). Parked otherwise.

## Addendum 2026-12-19 ~09:2x CET — zone capacity structure: the structural half of the wind-share coupling (caveat 4, partial)

Caveat 4 left "premium widens with wind share" only partially testable: no monthly
wind series exists in the lab's data. Two negative findings + one positive:

1. NEGATIVE FINDING (new): SCB EN0105 has NO monthly electricity-production table.
   EN0105A lists 13 tables, all "Ar" (annual); EN0105O is legacy. The monthly
   candidate named in caveat 4 does not exist under EN0105. The SvK CKAN catalog
   (9 datasets) carries no wind-production feed either. The monthly coupling stays
   open until an external source (e.g. Nodata/entso-e) is justified.
2. POSITIVE: SCB AnlInstEffBrProd (zone x kraftslag, 2015-2025) ingested - 534 rows
   (1604 -> 2138, validate rc0, idempotent 534 -> 0 new on re-run). Zone-sum
   identity SE1..SE4 == Riket verified on 108 cells: 96 exact, 11 rounding +/-1-2,
   1 real mismatch (2015 Konv installed MW: zone sum 7751 vs Riket 7551, +200 MW -
   documented, not silently dropped).
3. The 2025 structure explains the ASYMMETRY DIRECTION of results 1-2:
   - Wind+solar share of installed MW: SE4 59.2% > SE2 47.4% > SE1 37.6% > SE3 36.5%.
     SE3 is the low-VRE zone because it concentrates the nation's nuclear (7,001 MW,
     100% of national) and conventional thermal - not because it lacks wind.
   - 2015 -> 2025 wind capacity growth: SE2 +5,787 MW (largest), SE1 +2,802,
     SE3 +2,618, SE4 +1,102 (smallest). National 5,818 -> 18,127 MW (x3.1).
   - 2025 national gross production mix: hydro 39.7%, nuclear 27.3%, wind 23.1%,
     conventional 7.2%, solar 2.6%.
   - Tie-in: the H2 down-asymmetry DEEPENED exactly in the two zones with the
     largest wind additions (SE1 +5.75, SE2 +4.66 EUR-MW), while SE4 - the smallest
     addition (+1,102 MW) - moved the opposite way (up-dearer deepening). Consistent
     with "VRE growth raises the value of DOWNWARD flexibility" at zone granularity;
     n=4 zones, so this is coherence, not proof.
   - The SE3/down premium (12/12 positive, widening +0.62/mo) sits in the
     nuclear-thermal zone: fast down-reserve scarcity there is structural (large
     inflexible baseload, smallest hydro share of the north-south split), which is
     a DIFFERENT mechanism than the SE1/SE2 wind story. The memo's zone-specific
     verdict ("premium is zone- and direction-specific") is thereby mechanistically
     supported: two mechanisms, two zones, two price signatures.

Limitation added: capacity is annual and stock-based; it cannot explain month-to-
month price variation, only the cross-zone pattern. The monthly wind-share series
caveat 4 remains open (now with the SCB dead-end documented).
