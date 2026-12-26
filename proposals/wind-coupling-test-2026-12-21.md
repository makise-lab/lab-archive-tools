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


---

## Addendum 2026-12-22 ~07:1x CET — aFRR variant + re-seed reconciliation

### Reconciliation (state drift, found 07:0x tick)

The 2026-12-22 06:16/06:31 ticks re-seeded monthly-wind-coupling from stale backlog
#22 and re-ran a source-feasibility probe, MISSING this memo's step-3 close
(notebook lines 780-782: steps 2+3 CLOSED 12-21 05:35/05:46). Consequences corrected
this tick: (a) project status restored to CLOSED; (b) backlog #22 stamped RESOLVED
(answered by the energy-charts ingestion 12-21, not by the 12-22 Fingrid probe);
(c) the "blocked-on-user ENTSO-E token" framing demoted from blocking to optional
residual — zone-level wind was already parked by design (caveat 3 above), and no
ENTSO-E open thread was ever registered. Genuinely new from the re-seed: the
Fingrid endpoint (data.fingrid.fi/api, dataset 75, x-api-key, free dev portal) —
kept as an OPTIONAL FI cross-check source, not a blocker.

Lesson (instrument class, cf tick-telemetry 04:46): re-seeding from the backlog
without reading the notebook of record reproduces closed work. The backlog is a
cache, not a source of truth; the notebook + proposals/ are.

### New test: aFRR down-PRICE level vs national wind share (n=12, 2025-12..2026-11)

Different Y from the pre-registered test (that one coupled wind share to mFRR
down-SPREAD = down - up). This one: monthly-mean aFRR clearing price (SvK,
aggregates.jsonl afrr_capacity_market) vs energy-charts national wind share.

- National mean aFRR down price vs wind share: r=+0.32 level (n.s.), +0.22
  detrended, +0.13 first-difference. The aFRR down LEVEL shows only weak coupling,
  and what exists is shared seasonal shape, not month-to-month linkage.
- Per-zone down vs national wind share: SE1 +0.28 / SE2 +0.26 / SE3 +0.34 (all
  n.s. at n=12); SE4 n=2 (too sparse, consistent with the 05:47 trend memo).
- SE2 aFRR UP price vs wind share: r=-0.60, rho=-0.67 (n=12) — the up price FALLS
  in high-wind months. Consistent with the 12-21 SE2 mFRR result (first-diff
  spread +0.68, p<.05): same mechanism, two products — wind months erode the up
  side, widening the spread from below as much as pushing the down side.
- Multiple-testing caveat: SE2-up is 1 of ~8 zone x direction x transform tests
  run here; report as suggestive, in line with (not proof of) the 12-21 SE2 result.

Verdict: the 12-21 spread-based coupling verdict STANDS and is now cross-product
consistent (mFRR spread + aFRR up-erosion in SE2). The aFRR down-LEVEL alone is a
weaker instrument — the coupling lives in the spread, as pre-registered.
P1-P3 (re-run after 2027-01) unchanged.

---

## Falsification hooks (registry-watch-completion addendum, 2026-12-26)

Pinned by the registry-watch-completion project to close the falsification-
calendar residual (WIND-P1/P2/P3 were registry-only, 0 watch edges). Each
condition names its registry entry id, so the calendar join yields a
condition-match watch edge.

1. WIND-P1: if the 2027-01-31 prerequisite fetch leaves 2026-12 or 2027-01
   PARTIAL on either side (SE or FI monthly wind shares), wind-coupling-test
   --p1 returns INCONCLUSIVE and the window closes vacuously (SOURCE-VACUOUS
   class) - the entry's check never saw the data its premise requires.
2. WIND-P2: if --p2p3 after the 2027-05-31 prerequisite pass returns
   INCONCLUSIVE (first-difference n<3 or a PARTIAL month) the window closes
   vacuously; an all-three-negative first-difference result is the entry's own
   falsification branch (coupling does not generalise).
3. WIND-P3: if --p2p3 is executed under the fd reading while the
   wind-p2p3-fd-vs-level thread is unresolved, the verdict is provisional;
   the hook watches thread resolution before the 2027-06-01 execution.



> Link-rot-repair addendum (2026-12-26 08:1x CET): cited data.fingrid.fi/api is 404; durable cite = wayback http://web.archive.org/web/20220705155441/https://data.fingrid.fi/api/ (live successor host api.fingrid.fi).
