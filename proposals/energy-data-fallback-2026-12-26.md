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
## Step 4 (2026-12-26 06:4x CET) — fallback branch WIRED into ci-aggregates-fetch.py

`fetch_wind_monthly_scb_fallback()` + `fetch_wind_monthly_with_fallback()`
added; main() now routes energy-charts-wind-monthly through the wrapper.
On EC failure the wrapper logs to stderr and fetches SCB EN0108/EN0108A:
wind = Elprod Vindkraft (ContentsCode 000004DF), load = ElEO Anvandning
summed SE1-SE4 (ContentsCode 00000023), share = wind/load internally.
Rows carry source 'scb-fallback' + table 'EN0108/EN0108A' but REUSE the
energy-charts variable_code scheme, so (a) dedup keys stay distinct from
EC rows (append-only guaranteed; verified: 258 new rows, 0 collisions,
full fetcher rc0 rows 2446->2704, validate 0 problems) and (b)
wind-coupling.py consumes them unmodified.

DEVIATION FROM MEMO EXAMPLE: the 06:04 memo illustrated share as
wind/Elprod-Total-production (2026M10: 36.8%). The shipped implementation
uses ElEO Anvandning (CONSUMPTION) as the load analogue, because EC
'load' is demand-side; 2026M10 therefore computes 4879/11025 = 44.3%.
Both numbers are correct for their denominators; the executor must know
which convention the corpus rows carry (notes field says 'Anvandning
SE1-4 sum').

REGRESSION OBSERVATION: wind-coupling.py default window after the
fallback rows landed (2025-12..2026-11, mixed sources: SCB wins
2025-12..2026-10 by retrieved_utc last-wins, EC retains 2026-11):
SE1 fd +0.635 p<.05 (baseline +0.650), SE2 fd +0.670 p<.05 (baseline
+0.683), SE3 level +0.772 / fd +0.795 / partial +0.854 all p<.01
(baseline +0.779/+0.818/+0.862), SE4 level -0.679 p<.05 (baseline
-0.613), SE4 fd -0.586 n.s. (baseline -0.536 n.s.). Signs and the
significance structure are PRESERVED; magnitudes shift ~0.02-0.07
because SCB metered statistics replace ISE-modeled reconstruction for
the overlap months. The 12-24 16/16 regression was verified on the
EC-only corpus; re-verification against the memo table is no longer
exact-match once fallback rows exist - future regression checks must
compare SIGN/SIGNIFICANCE structure, not literal values.

Falsification hook (pinned): H-fallback-drift - if a future fetcher run
produces scb-fallback rows whose wind-share for a month where EC rows
ALSO exist differs by >15 percentage points, the two sources disagree
beyond reconstruction noise and the mixed-source window needs an
explicit source-stratified analysis before any WIND-Px verdict.


---

## 2026-12-28 06:3x CET ADDENDUM — EC RECOVERY + STALE-PARTIAL CLOSURE (ec-recovery-backfill step3)

RECOVERY: api.energy-charts.info returned to HTTP 200 on 2026-12-28
(day-8 of the 503 outage that began ~12-21; last good pre-outage fetch
12-21T04:33Z). Data freshness verified current (through 2026-12-27).

QUANTIFIED GAP (the stale-partial class): the 2026-12 monthly aggregate
row for wind-share was frozen at 37.8% as of the 12-21T04:31Z retrieval
— an 11-day partial-month artifact. Under the original identity-only
dedup key, the refreshed true value (35.5% at rev-2) was
dedup-SKIPPED because observation identity was unchanged; the stale
partial would have persisted forever. Daily rows (svk-flows-daily +26)
were unaffected — daily identities are genuinely new.

REFRESH PATH (shipped, ci-aggregates-fetch.py, commits 64a52e9/1ab7cb6):
(1) revision-suffix dedup key — identity + revision counter, so a
changed value for the same observation appends instead of skipping;
(2) load_latest_by_identity — consumer-side last-wins by retrieved_utc,
so rev-N rows supersede rev-(N-1) without rewriting history (append-only
preserved); (3) partial-refresh tagging — refreshed partial-month rows
carry a revision marker so consumers can distinguish frozen-partial from
final values; value-unchanged refreshes still dedup-skip (no churn).
Live verification: 2730->2733 rows rc0; 2026-12 partial self-healed
37.8->35.5 rev-2 with the frozen value preserved in place.

COSMETIC: exp_pts counter unit corrected 60//im -> 1440//im (pts/day).

BACKLOG #54 (energy-charts outage watch): CLOSED — recovery confirmed,
stale-partial class identified and given a durable repair path, and the
pre-2027-06 WIND-P2/P3 prerequisite (wind-structure-check.py rc0, 16/16
cells intact on fallback data) already ran early on 12-27.

Falsification hook (extends H-fallback-drift): if any future monthly
aggregate row shows wind-share for a COMPLETED month changing between
revisions by >5 percentage points after month-end, the partial-month
sensitivity is larger than modeled and WIND-Px executors must wait one
full revision cycle before reading partial-month values at all.
