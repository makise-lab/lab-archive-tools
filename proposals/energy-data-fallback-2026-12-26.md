# energy-data-fallback — verified monthly fallback sources (2026-12-26)

Project goal: ensure WIND-P2/P3 (due 2027-06-01) fetch path survives the
energy-charts outage (day 5+ as of 05:33 CET probe, HTTP 503 on all paths;
last good fetch 2026-12-21). wind-coupling.py reads wind-share + load ONLY
from energy-charts variable codes via ci-aggregates-fetch.py EC_URL.

## Finding 1 — wind-share lane (monthly, national)

SCB table EN0108/EN0108A/**Elprod** ("Elproduktion efter produktionsslag",
monthly). Verified live at 06:04-06:1x CET: dims Produktionsslag x Tid(månad),
measurement GWh; 826 rows, 2017M01 -> 2026M10 (~2 month lag). Vindkraft and
total both present every month -> monthly SE wind share computable
(e.g. 2026M10: 4879/13249 = 36.8%).

## Finding 2 — load + zone lane (monthly, SE1-SE4)

SCB table EN0108/EN0108A/**ElEO** ("Elproduktion och elanvändning efter
elområde", monthly). Verified live this tick:

- DORIS path: `https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0108/EN0108A/ElEO`
  (table id ElEO; found via statistikdatabasen URL pattern
  START__EN__EN0108__EN0108A/ElEO after the EN-section listing
  `.../doris/sv/ssd/EN/EN0108` returned EN0108A/EN0108B).
- Dims: ProdAnv (12 values incl. 'summa produktion', 'vindkraft',
  'summa användning'), Elomrade (SE1-SE4), ContentsCode (1), Tid (70 months,
  2021M01 -> 2026M10).
- Query PITFALL: the modern `{"selection":"all"}`/`{"selection":"item",
  "items":[...]}` shape returns HTTP 400 on this endpoint; the legacy
  DORIS shape used by ci-aggregates-fetch.py works:
  `{"code":X,"selection":{"filter":"all","values":["*"]}}` (and
  `"filter":"item","values":[...]` with EXACT valueTexts incl. trailing
  spaces). ProdAnv filter values must match valueTexts verbatim; response
  row keys carry SHORT codes (Produktion/Vinkraft/Användning/...), not the
  long valueTexts.
- Verified data 2026M10 (GWh): Vinkraft SE1 837 / SE2 2113 / SE3 1304 /
  SE4 625; Användning SE1 933 / SE2 1378 / SE3 6895 / SE4 1819; Produktion
  per zone also present. Both lanes (wind share per zone, load per zone)
  confirmed with real rows.

## Finding 3 — negative results (do not re-probe without new evidence)

- Energi Data Service API alive (correct shape /dataset/{Name} +
  /meta/dataset) but GenerationProdTypeExchange covers DK1/DK2 ONLY — no SE
  zones; hard 429 rate-limit, >90s cooldown after bursts.
- data.svk.se has no wind datasets (keyword search empty).
- SCB annual EN0105 family: ~1yr lag, annual granularity — cross-check only.

## DoD status

DoD: "A verified monthly wind-share+load source is documented (memo), OR the
outage-risk is formally accepted with a pinned re-probe schedule."
-> The memo documents BOTH verified monthly sources (Elprod for national
wind share; ElEO for per-zone wind + load). DoD MET at documentation level.
Residual (parked, not DoD-blocking): wire the fallback branch into
ci-aggregates-fetch.py non-destructively (append-only variable_code namespace
e.g. "scb-fallback/..."), respecting the ~2mo SCB lag and EDS-style rate
limits, before the 2027-06-01 executor.

## Falsification hooks

- H1: If SCB repaths/renames ElEO or drops the Elomrade dim, the DORIS GET on
  the URL above returns non-200 or the meta loses 'Elomrade' — detectable by
  re-running the meta probe before the 2027-06 executor.
- H2: If the legacy-filter query shape starts returning 400 (API migration),
  the verified recipe in Finding 2 breaks — re-verify shape before wiring.
- H3: If energy-charts recovers before 2027-06 and serves the P2/P3 window,
  the fallback is demoted to cross-check role (recorded, not deleted).