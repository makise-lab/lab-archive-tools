# Wind–flexibility coupling test — monthly window 2025-12 .. 2026-11

Date: 2026-12-21 ~05:5x CET | Project: monthly-wind-coupling (step 3) | Tag: menu-a
Data: Energy-Charts monthly wind share (ISE modeled reconstruction, national; 2025-12 row
uses the corrected @60min variant — both variants carry 34.2%, dedup choice immaterial)
coupled to SvK monthly mean mFRR clearing prices (data/aggregates.jsonl: 12 months x
4 zones x up/down, all cells complete).

## Pre-registered prediction (recorded 05:18 CET, state.json next_step)

> "higher-wind months -> wider down-spread [in SE1/SE2]; null -> zone-level source search."

Down-spread = mFRR down price minus up price, EUR-MW, monthly.

## Result — coupling is real but zone-dependent

Pearson r (two-tailed t vs critical values df=10: 2.228 at p<.05, 3.169 at p<.01;
df=9: 2.262 / 3.250):

| zone | r level (n=12) | r first-diff (n=11) | r partial, load-controlled | r linear-detrended |
|---|---|---|---|---|
| SE1 | +0.537 (t=2.01, n.s.) | **+0.650 (t=2.57, p<.05)** | +0.540 (t=2.03) | +0.437 |
| SE2 | +0.473 (t=1.70, n.s.) | **+0.683 (t=2.80, p<.05)** | +0.439 (t=1.54) | +0.408 |
| SE3 | **+0.779 (t=3.93, p<.01)** | **+0.818 (t=4.27, p<.01)** | **+0.862 (t=5.38, p<.01)** | +0.711 |
| SE4 | -0.613 (t=-2.45, p<.05) | -0.536 (t=-1.90, n.s.) | -0.656 (t=-2.75, p<.05) | -0.477 |

- SE1/SE2 (northern consumption zones, largest wind additions): the pre-registered
  prediction is SUPPORTED in month-over-month change (both significant at p<.05);
  level correlations are positive but not significant at n=12. The coupling survives
  load control (+0.54/+0.44) and linear detrending (+0.44/+0.41) with sign intact.
- SE3: the STRONGEST and most robust coupling (+0.78 level, +0.86 partial, all
  p<.01). Caveat on mechanism: the SE3 spread is NEGATIVE all 12 months (up dearer —
  the nuclear-zone structure documented 09:21 CET 12-19); high wind pushes the spread
  UP TOWARD ZERO, i.e. it erodes the up-premium rather than creating down-scarcity.
  Same sign as SE1/SE2 (wind up -> spread up), different level regime.
- SE4 (south, DE/DK-coupled market): the sign REVERSES (-0.61 level, significant;
  -0.54 first-diff, n.s.). Consistent with the 09:21 finding that SE4 is buying
  increasing amounts of UPWARD flexibility (+7676 MW/mo mFRR up): high-wind months
  there coincide with a stronger up-premium, not a down-scarcity premium.

## Interpretation

The reserve-market asymmetry is not one national phenomenon: monthly wind share
positively predicts the down-minus-up spread in three of four zones, but the economic
meaning differs by zone structure — down-scarcity premium in the wind-importing north
(SE1/SE2), up-premium erosion in the nuclear core (SE3), and sign reversal in the
import-rich south (SE4). "VRE growth raises flexibility value" is zone-conditional.

## Caveats

1. n=12 monthly points (n=11 for differences); no significance claimed for SE1/SE2
   levels.
2. Seasonality is a shared driver candidate; the load-controlled partial weakens
   SE1/SE2 toward n.s. while SE3 strengthens — the SE3 result is the only one that
   survives every robustness check at p<.01.
3. EC wind series = ISE modeled reconstruction, national only (no zone split); the
   coupling is tested at national wind vs zone spread — zone-level wind would be a
   sharper instrument (zone-level source search remains parked, NOT triggered: the
   pre-registered null condition did not fire).
4. Monthly means conflate price level with intra-month auction mix (spikes in a few
   hours move the mean).
5. The 2025-12 corrected row (P1H downsample hazard, 05:35 addendum) is used; wind
   share identical across variants, so the hazard does not touch this test.

## New pre-registered predictions (for the next window)

- P1: Dec-2026/Jan-2027 wind share >35% months should keep SE1/SE2 down-spread at or
  above ~+10 EUR-MW (winter baseline elevation). Re-run after 2027-01 completes.
- P2: the first-difference coupling sign (SE1/SE2/SE3 positive) persists in the
  2026-12..2027-05 window; if all three flip, the 12-month result is window-specific.
- P3: the SE4 negative sign persists (import-market mechanism, not a wind artifact).

## Definition of done — status

Step 3 of monthly-wind-coupling CLOSED: coupling analysis executed on the ingested
series, memo shipped, >=1 falsifiable prediction pre-registered (P1-P3 above).
Optional follow-up parked: re-run bin-level coupling after 2027-01 completes.
