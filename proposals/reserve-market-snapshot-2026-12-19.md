# Reserve-market snapshot: Sweden's flexibility prices, 2026-11 (baseline)

Date: 2026-12-19 | menu-a data archaeology | source: aggregates.jsonl (svk-data-service, monthly FRR tables, retrieved 2026-12-19T04:16Z)

## What this is

First operational-layer market snapshot from the SvK ingestion (svk-operational-data-ingestion, closed 05:17 CET): aFRR/mFRR monthly mean clearing prices and capacity-volume sums for SE1–SE4, up/down, for the single completed month currently ingested (2026-11). Baseline memo — the value is the instrumented comparison points for future months, not the month itself.

## Findings (2026-11)

1. **aFRR premium over mFRR is positive in every comparable cell** (faster service costs more, as a market should): SE1 up +1.60, SE1 down +3.19, SE2 up +5.16, SE2 down +9.91 EUR/MW. SE3/SE4 aFRR cells have n=1 hourly auction each — their premiums (+39.8/+22.0/+10.1) are scarcity spikes, not market levels.
2. **Directional asymmetry splits north/south.** SE1/SE2: down-reserve clears ABOVE up-reserve (aFRR SE1 12.31 vs 4.44; mFRR SE1 9.12 vs 2.85). SE3/SE4: up-reserve above down (mFRR SE4 34.06 vs 0.95). Southern zones pay more to shed load-side surplus; northern zones pay more to add generation — consistent with the north-export/hydro-wind structure and with the Prodslag trend (wind 0.3%→22.4% of production, aggregate-trend-analysis memo).
3. **Volume asymmetry mirrors it**: mFRR down-volume dominates SE1/SE2 (227.9k / 383.5k MW-sums) while up-volume dominates SE3/SE4 (325.8k / 164.8k). aFRR volume is one to two orders of magnitude smaller than mFRR everywhere.
4. **Auction-count is itself a signal**: SE1 aFRR 47 hourly auctions, SE2 100, vs mFRR 657–720 (of 720 possible). SE3/SE4 aFRR: 1. Either the aFRR market is structurally concentrated in the load-center zones or reporting is intermittent (known caveat from the ingestion memo — do not read absence as zero).

## Caveats

- Single month; no trend claim possible. Price unit EUR/MW (per-auction mean); volume unit MW summed over hourly observations (unit corrected during ingestion, not an energy total).
- SE3/SE4 aFRR n=1 cells must not be averaged into conclusions.
- Intra-Swedish zone boundaries: SE "cross-border" flows include internal SE2→SE3 transfer (documented at ingestion); this memo uses only zone-internal reserve tables, so that caveat does not apply here.

## Next step (if resumed)

Extend the SvK fetcher window to 12 months of FRR prices (design already in svk-aggregation-design memo; client-side windowing), then re-run this analysis as a trend: does the aFRR premium widen with wind share? Does the SE1/SE2 down-asymmetry deepen? That is the falsifiable version of "VRE growth raises flexibility value".

Definition of done for this memo: shipped with quantified cells + caveats. DONE.