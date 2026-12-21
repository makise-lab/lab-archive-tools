# SvK operational data - aggregation-first ingestion design (step 2)

Project: svk-operational-data-ingestion | 2026-12-19 05:01 CET | status: design + prototype PROVEN

## Constraint discovered (drives the whole design)
- `datastore_search_sql` is GONE on data.svk.se CKAN (HTTP 400 "Action name not
  known") -> NO server-side aggregation. All aggregation must be client-side over
  bounded windows via structured `datastore_search` (filters + pagination).
- Resource ids re-derived 2026-12-19: 9 datastore_active resources (step-1 list
  confirmed; catalog rows already in aggregates.jsonl).

## Dataset facts (measured 2026-12-19)
- net_cross_border_physical_flows (4aa94b88-...): 2,308,759 rows, 15-min,
  series starts 2025-04-11. Fields: start_time_utc, from/to_bidding_zone,
  power (MW), power_unit. Last 24h window: 1,191 rows / 21 zone pairs,
  fresh to 2026-12-19T01:45Z. CAVEAT: reporting is INTERMITTENT - a full
  21-pair x 96/day matrix would be ~2,016 rows/day; observed ~1,191/23h.
  Aggregates are therefore "reported flows only", not a complete exchange matrix.
- afrr_capacity_market (6351d2cc-...): 113,541 hourly rows from 2022-06.
  mfrr_capacity_market (0c56e30d-...): 192,519 hourly rows from 2025-01.
  Fields: bidding_zone, reserve_direction (up/down), price (EUR-MW), volume.
  Monthly window = ~1,460 rows (both directions) -> cheap to fetch whole months.
- market_data_day_ahead_area_prices: FROZEN 2025-12-02 (step-1 finding) -> skip
  until refreshed; noted as a catalog-level gap, not an ingestion target now.

## Design (aggregation-first, bounded windows)
1. FLOWS -> daily per-zone net: one row per UTC day per zone,
   variable_code "svk/net-flow/<zone>", value = mean net MW (import positive,
   sum over reported flows / intervals), unit MW, frequency daily.
   Window per fetch: rolling last 48h (idempotent per-day dedup makes repeated
   fetches harmless; a day's row is written once, from whatever data is fresh).
2. RESERVES -> monthly per zone x direction: mean clearing price + total volume,
   variable_code "svk/aFRR-price/<zone>/<dir>" and "...-volume/...",
   unit EUR-MW / MWh-ish (verify volume_unit field at fetch time), frequency
   monthly. Current month fetched every run; prior months backfillable one
   filtered fetch each (~2 pages/month/dataset).
3. Day-ahead prices: parked (frozen source).
- Dedup: existing key (source, table, variable_code, period_start, record_type)
  already makes both classes idempotent - no schema change needed.
- Guard: assert power_unit == "MW" per row (skip+count mismatches, never assume).

## Prototype evidence (this tick, scratch only - nothing appended yet)
- 24h flow window fetched in 0.71 s (2 pages of 1000): 1,191 rows.
- Net-per-zone computed: SE2 net exporter, FI/SE4/NO1/SE3 net importers over
  the window (sign convention: to-zone += , from-zone -= ; /96 -> mean MW).
  Directionally plausible for a December evening; NOT yet validated against
  SvK's own published figures - flag for step 3.

## Step 3 (next tick) - definition of done
- Extend bin/ci-aggregates-fetch.py with an svk-windowed aggregator
  (flows daily zone-net + reserves monthly): fetch -> aggregate -> append ->
  validate rc0 -> idempotent re-run (row count stable).
- Sanity cross-check: one day's zone nets vs a public SvK/Entso-E figure if
  reachable; else record the caveat in the memo.
- Parked follow-up: monthly flows history backfill (2025-04 -> present,
  ~20 filtered monthly fetches) only if a demand question needs it.

## Addendum - step 3 COMPLETE (2026-12-19 ~05:2x CET)
Fetcher extended (fetch_svk_flows_daily + fetch_svk_reserves_monthly, client-side
datastore_search pagination; datastore_search_sql confirmed absent). First run
498->554 rows rc0; idempotent re-run 554->554. Deviations from this design, all
documented in the sources-memo addendum: (1) volume_unit verified 'MW' not MWh;
(2) in-progress month skipped for reserves (dedup-freeze rationale); (3) intra-Swedish
flows caveat (SE2 'export' is internal SE2->SE3 transfer); (4) external Entso-E
cross-check deferred, raw conservation check (sum of zone nets = 0.0) used instead.
DoD met. Parked follow-up unchanged: monthly flows-history backfill 2025-04->present
only if a demand question needs it.
