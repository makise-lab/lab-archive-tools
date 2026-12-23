# Monthly wind source feasibility — Energy-Charts API (FINAL, step 1 of monthly-wind-coupling)

Date: 2026-12-21 05:17 CET. Status: step 1 DONE — source confirmed, aggregation path proven.

## Question this serves
Backlog #22 parked a monthly wind series "unless a monthly question justifies the integration".
The question now exists: the zone-capacity-structure memo (2026-12-19) attributes the
SE1/SE2 FRR down-asymmetry deepening to wind additions; the 12-month FRR window
(2025-12..2026-11) is already ingested at monthly zone x direction granularity
(aggregates.jsonl). A monthly wind series closes the coupling test.

## Chosen source: Energy-Charts API (Fraunhofer ISE), v2 public_power
- Endpoint: `https://api.energy-charts.info/v2/public_power?country=se&start=YYYY-MM-DD&end=YYYY-MM-DD`
- Auth: none. Stdlib urllib only. UA header required (same pattern as Discord).
- Granularity: 15-minute (PT15M); a full month = 2880 points (verified 2026-06: 2880/2880).
- Series available per point: wind_onshore, wind_offshore, solar, nuclear, fossil_gas,
  hydro_water_reservoir, others, load, residual_load, cross_border_electricity_trading,
  renewable_share_of_load. (subtype param does NOT filter on se; take the dict and select keys.)
- Depth verified: data present at 2016-06-01, 2017-06-01, 2018-06-01 probes; freshness to
  2026-12-18 (day-of query returned full day).
- Freshness/freshness caveat: `available_from`/`available_until` in the response envelope
  delimit the returned window; trust them over request echoes.

## Proven aggregation (June 2026 test, this tick)
- wind energy = sum((wind_onshore + wind_offshore) * 0.25 h) = 2408.8 GWh
- load = 8819.7 GWh -> wind share of load = 27.3% (plausible windy-June value)
- onshore share of wind = 100.0% (Swedish offshore wind is negligible — consistent with reality)
- Cost: one request per month; 429 rate-limit observed on rapid consecutive calls ->
  fetcher MUST sleep between month calls (~5-30 s) and retry once on 429.

## Limitations (documented, accepted for step 3)
1. NATIONAL, not zone-level: CountryV2 enum has 'se' only; bidding zones (SE1..SE4) exist
   only as `bzn` on /v2/price* endpoints (day-ahead prices), NOT on public_power.
   -> National monthly wind share is a PROXY for the SE1/SE2 coupling test. Mitigation:
   SE1+SE2 dominate national wind additions (zone-capacity memo), so national share should
   still carry the signal; if the coupling is null, zone-level becomes the follow-up.
2. Zone-level alternatives if proxy fails: Nodata API (403 Cloudflare from this VM even with
   browser UA — needs different egress or key), entso-e transparency platform (free token,
   registration is a user decision), SvK per-zone operational reports.
3. Energy-Charts data is modeled/estimated (ISE reconstruction), not TSO metered values.

## Step plan (project monthly-wind-coupling)
- step 1 DONE (this memo).
- step 2: extend bin/ci-aggregates-fetch.py with fetch_wind_monthly() — 13 monthly calls
  (2025-12..2026-11 + current month partial), append-only rows into aggregates.jsonl
  (source='energy-charts', table='wind_monthly'), throttled + 429-retry, idempotent re-run.
- step 3: coupling analysis — monthly wind share of load vs SE1/SE2 down-asymmetry spread
  (existing FRR monthly rows) over 12 months; memo with >=1 falsifiable prediction.
  Falsifiable pre-registration: if wind drives the deepening, months with higher wind share
  should show wider SE1/SE2 down-spread; a null result redirects to zone-level source search.

DoD (project): one monthly wind source ingested end-to-end OR documented stop; if ingested,
coupling memo + falsifiable prediction; backlog #22 closed either way.
## Addendum — step 2 DONE (2026-12-21 ~05:50 CET)

- fetch_wind_monthly() shipped in bin/ci-aggregates-fetch.py, wired into main().
  First run: 2138 -> 2203 rows (39 EC rows = 13 months x 3 variables), validate rc0.
  June-2026 cross-check vs this memo's proven aggregation: EXACT (wind 2408.8 GWh,
  load 8819.7 GWh, share 27.3%).
- FINDING (new source hazard): Energy-Charts DOWNSAMPLES older months. 2025-12 is
  served at P1H (24 pts/day; 744 pts for the month) while the envelope still claims
  full-month coverage (available_from/until span the whole month). A fixed 0.25 h
  factor under-summed it 4x (load 3164 vs true 12656 GWh). The response's
  interval_minutes (=60) is the authoritative scale source.
- FIX: scale = interval_minutes/60; downsampled months carry an "@60min"
  variable_code suffix, so their dedup key differs from the P15M rows. The
  erroneous bare-code 2025-12 rows stay in the file (append-only); analyses must
  prefer the "@60min" rows for 2025-12. Wind SHARE is factor-invariant (34.2%
  either way), so only the two GWh rows were materially wrong.
- Correction appended: 2025-12 @60min rows - wind 4328.9 GWh, load 12656.1 GWh,
  share 34.2%. Idempotency verified same run: re-fetch -> 36/39 dedup-skipped,
  +3 corrections, validate rc0 (2203 -> 2206 rows, 0 problems).
- DST artifacts (harmless, documented): 2026-10 coverage 2980/2976 (autumn
  repeat hour), 2026-03 2972/2976 (spring-forward). Real elapsed time; values
  correct; coverage denominators now use days x (60/interval_minutes).
- Window ingested for step 3: 2025-12..2026-11 complete + 2026-12 partial
  (record_type 'partial', through 2026-12-20). Monthly wind-share range
  22.0-44.3%; winter/spring high, summer low - seasonality visible as expected.
- Step 3 (next): coupling analysis - monthly wind share vs SE1/SE2 FRR
  down-asymmetry spread over the 12-month window; falsifiable pre-registration
  unchanged (higher-wind months -> wider down-spread; null -> zone-level search).

Addendum 2026-12-23 11:0x CET (link-sweep): api.energy-charts.info availability is INTERMITTENT from this VM -
root path handshake timeout, /v2/public_power returned 503 once then hung; not DEAD (42 rows fetched
successfully in the past; WIND-P1 registry recheck 2027-01-01 will re-verify). The fetch tool's
throttle + 429-retry design (step above) is the correct mitigation; do not treat a single 503 as
source loss. Remaining proposals/ citations swept same tick: svk.se / pts.se / ncsc.se / cisa.gov /
ei.se (redirects to apex, alive) / web.archive.org all 200 OK; rib.msb.se 4/4 PDFs + msb.se page-level
rot already covered by 10:46-10:47 ticks. Proposals corpus now fully link-verified.
