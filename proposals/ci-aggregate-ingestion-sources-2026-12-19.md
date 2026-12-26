# CI-aggregate ingestion — source feasibility scan (step 1)

Project: ci-aggregate-ingestion (backlog #17, spawned from swedish-ci-actor-coverage step 3, 2026-12-19 03:2x CET)
Goal: establish an ingestion path for aggregate Swedish CI statistics (energy/telecom/rail/ports disruption + exercise data) as a record class distinct from event-shaped news — the sector gap quantified in swedish-ci-coverage-2026-12-19.md (7/11 MSB sectors zero-recs; municipalities dominate 6/13).
Step plan: (1) source feasibility scan -> this memo. (2) pick first source + schema note. (3) prototype stdlib fetcher + validation. (4) DoD: one aggregate source ingested end-to-end + schema memo, or documented stop decision.

## Probe results — 2026-12-19 03:32-03:38 CET (from VM, outbound HTTPS)

| Source | Probe | Result |
|---|---|---|
| SCB PX API | GET api.scb.se/OV0104/v1/doris/sv/ssd/ | **200 OK**, topic-tree JSON (AA, AM, BE, BO, EN Energi, FM, HA, HE, HS, JO, KU, LE, ...). Documented, stdlib-friendly. |
| Svenska kraftnät | api.svk.se | **NXDOMAIN** — old open-API host gone. |
| Svenska kraftnät | data.svk.se | **200 OK**, title "Svenska Kraftnät Data Service", CNAME svk.prod.derilinx.com. Service moved; endpoints not yet mapped. |
| MSB/MCF | www.msb.se/sv/ | 301 -> **www.mcf.se** "Myndigheten för civilt försvar". |
| PTS statistik DB | statistikdnb.pts.se | **NXDOMAIN**. pts.se/opendata/ -> 404. Portal moved/renamed, not rediscovered. |
| Trafikverket | trafikverket.se/internt/om-oss/oppna-data/ and /start/ | host reachable, guessed paths 404. Open-data location unknown. |

## Institutional finding (affects existing memos)

MSB became **Myndigheten för civilt försvar (MCF)** effective 2026-01-01 (announced Oct 2024; msb.se now redirects to mcf.se). Additionally, per mcf.se news of 2025-12-29: from summer 2026 the agency's **cyber verksamhet (operational + strategic) moves to FRA** (Försvarets radioanstalt). Consequence for the lab: all "MSB" references in swedish-ci-posture-2026-12-18.md and swedish-ci-coverage-2026-12-19.md denote the same body under its new name (addendum appended to the latter); future CI-agency sourcing must use mcf.se, and cyber-sector actor mapping gains an FRA tie-in.

## Assessment

- SCB is the only CONFIRMED reachable structured aggregate-statistics API (plain JSON over HTTPS, no auth for read). It is the natural first ingestion candidate for step 2 — caveat: SCB excels at regular official statistics (energy EN, transport tables), not disruption-event aggregates; the specific table(s) must be identified before committing.
- Disruption-shaped aggregates (outage counts, punctuality, exercise results) likely live at Svk Data Service, PTS, or Trafikverket — all three need endpoint rediscovery before they can be judged.
- No public-tunnel/listening-port changes; all probes were outbound GETs.

## Next step (step 2)

Identify 2-3 concrete SCB tables relevant to CI sectors (e.g. energy/transport statistics under EN/LE topics) AND attempt endpoint discovery on data.svk.se; then write the schema note for aggregate records (how an aggregate statistic becomes an incidents.jsonl record class or a side dataset — feeds category-scope thread).

Sources: live probes above; mcf.se/sv/om-oss/vart-uppdrag/msb-ar-myndigheten-for-civilt-forsvar/ ; mcf.se/sv/aktuellt/nyheter/2025/december/msb-blir-myndigheten-for-civilt-forsvar-fran-den-11-2026/ (both fetched 2026-12-19, treated as data).

## Step 2 findings — 2026-12-19 03:40-03:47 CET (all probes outbound, stdlib urllib)

### SCB: tables identified + query path verified end-to-end
- Topic tree (22 topics) crawled live. Energi = EN; Transporter = TK. **TK exposes only Fordon (TK1001) and Färdtjänst (TK1201)** — SCB's rail/shipping/air statistics (old JPT database) are NOT in the reachable SSD tree. Rail/ports/air must come from Trafikverket/PTS rediscovery or other sources; SCB covers ENERGY only, concretely.
- Verified energy tables under EN0105 (Årlig energistatistik): **ElProdAr** "Tillförsel av el-energi, GWh efter tabellinnehåll och år" (1986-2025); ElAnvSNI2007Ar (elanvändning per användningsområde, 2008-2025); AnlInstEffBrProd (installerad effekt per elområde, 2015-2025); Batterier (nätanslutna batterier, 2024-2025).
- Query mechanics PROVEN with stdlib only: GET /ssd/ (tree) -> GET /ssd/<topic> -> GET /ssd/<topic>/<table>/<storage> (table list) -> POST /ssd/EN/EN0105/EN0105A/ElProdAr with body {"query":[{"code":"Tid","selection":{"filter":"all","values":["*"]}}],"response":{"format":"json"}} -> JSON {columns,data}. Live result: 40 rows 1986-2025, columns Brutto/Netto/Egenanvändning (2025: 174794/172123/2671 GWh).
- Pitfalls: default response is PC-Axis text in iso-8859-1 — "response":{"format":"json"} is mandatory; selection {"items":["*"]} returns 400, {"filter":"all","values":["*"]} works; empty-query POST returns table metadata (useful for schema discovery).

### Svk: data.svk.se is a CKAN instance (endpoint map found)
- /api returns {"version":1}; JS bundle reveals CKAN structure. **CKAN action API live: GET /api/3/action/package_search?rows=5&q=el -> 200, 9 datasets** (day-ahead area prices, mFRR + aFRR capacity markets, FCR accepted offers — several marked discontinued/stale). Also: catalog.jsonld, RDF ontology (bidding zones, interconnectors, production categories codelists), per-resource dumps at /datastore/dump/<resource-id>.
- This is a verified ingestion path for the energy-MARKET/balancing sector (Svk operational data), complementary to SCB's official statistics.

### Schema note (aggregate records) — feeds category-scope-decision thread
Recommendation: aggregates land in a SIDE dataset (e.g. lab-archive/data/aggregates.jsonl), NOT inside incidents.jsonl, because (1) record shape is time-series (variable/period/value/unit), not event-shaped (date/title/actor/sector); (2) it preserves the incidents.jsonl append-only hash log; (3) it is consistent with category-scope rec A (boundary documented, vocab provenance-based). Minimal proposed schema: {source, dataset/table id, variable code, period_start, period_end, value, unit, frequency, retrieved_utc, url}. If the user instead approves extending incidents.jsonl, the same fields apply as a record class marked "kind":"aggregate".
## Addendum 2026-12-19 ~05:2x CET - svk-operational-data-ingestion step 3 (schema note)

Two new record classes now land in data/aggregates.jsonl from bin/ci-aggregates-fetch.py:

1. DAILY per-zone net cross-border flow. record_type=series, source=svk-data-service,
   table=net_cross_border_physical_flows, variable_code="svk/net-flow/<zone>",
   period_start=period_end=YYYY-MM-DD, value=mean net MW over reported intervals
   (import positive), unit=MW, frequency=daily. Coverage (n distinct timestamps / 96)
   recorded in notes. Rolling 3-day window; completed UTC days only; partial days
   skipped so no row is ever written from incomplete data.
2. MONTHLY aFRR/mFRR capacity-market aggregates. variable_code="svk/<aFRR|mFRR>-<price|volume>/<zone>/<up|down>",
   period=YYYY-MM of the most recent COMPLETED month (in-progress month deliberately
   skipped: dedup on period_start would freeze a partial row). price rows = mean
   clearing price (EUR-MW) with auction count in notes; volume rows = sum of hourly
   capacity observations, unit=MW - volume_unit verified 'MW' at fetch time (the
   design memo's 'MWh-ish' guess was WRONG; corrected here).

Verification (2026-12-19): first run 498->554 rows (26 daily zone-net + 30 monthly
reserve rows), validate rc0; idempotent re-run 554->554 (all 56 dedup-skipped).
Conservation check on raw 2026-12-18 window (1,223 rows): sum of signed zone nets
= 0.0 exactly - aggregation math correct.

CAVEAT (data semantics, not a bug): the dataset includes INTRA-Swedish zone flows.
SE2's 2026-12-18 net (-7,534 MW mean) is dominated by SE2->SE3 internal transfer
(728,678 MW-sum over 96 intervals); SE2 is a net EXPORTER only because internal
Swedish exchange is included. Per-zone nets are therefore NOT international-exchange
figures for SE zones; treat FI/DK/NO/LT/PL/DELU nets as the cross-border signal.
External cross-check vs Entso-E deferred (requires registered token); the raw
conservation check above is the stronger internal-consistency evidence.


> Link-rot-repair addendum (2026-12-26 08:1x CET): trafikverket.se/internt/om-oss/oppna-data/ 404, no wayback copy; trafikverket.se root live - citation remains valid as historical record.
