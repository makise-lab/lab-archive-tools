# Aggregate trend analysis — SCB EN0105A ElProdAr 1986–2025 (2026-12-19)

Project: aggregate-trend-analysis (menu-a). Step 1+2 of 3: exploratory analysis of the
side dataset shipped at 04:01 CET by bin/ci-aggregates-fetch.py; this memo is step 2.

## Data
- Source: SCB table EN0105/EN0105A/ElProdAr ("Eltillförsel i Sverige efter produktionsslag",
  annual, GWh). Columns verified live against SCB metadata this tick:
  EN0105A1 = Brutto, EN0105A4 = Netto, EN0105A5 = Egenanvändning.
- 120 series rows, 1986–2025, zero gaps; identity Brutto − Netto ≈ Egenanvändning holds
  in 39/40 years (2024 off by ~2 GWh = rounding).

## Findings (all numbers computed from data/aggregates.jsonl this tick)
1. Long-run growth is real but modest: Brutto 140,486 → 174,794 GWh (+24.4% over 40 y);
   decade averages rise monotonically (148.9 TWh 1980s → 176.9 TWh 2020s).
2. All large YoY swings are hydrology, not structural: top movers 2011→12 +8.8%,
   2005→06 −7.4%, 2009→10 +8.5%, 2012→13 −6.8%, 2008→09 −7.4% — the wet/dry cycles
   (drought years cut hydro output; Sweden is ~40% hydro-dependent).
3. Producer self-consumption has halved: Egenanvändning 4,966 → 2,671 GWh (−46.2%),
   a steady structural decline since 1986 (checkpoints 1990: 4,795; 2000: 3,712;
   2010: 3,343; 2020: 2,919) — consistent with industrial process-heat electrification
   and grid-loss reduction.
4. 2021–2023 demand dip: Brutto peaks 180,120 (2021) then falls to 173,407 (2023),
   −3.7% — coincides with the energy-crisis/industrial-demand-destruction window;
   the archive's Dec-2026 incident window starts ~3 years after this dip's trough.

## Lab relevance
- First quantitative use of the aggregates side dataset; proves the ingestion pipeline
  yields decision-grade material, not just plumbing.
- Feeds swedish-ci-actor-coverage: the 7/11-sector zero-rec gap is a disclosure-form gap;
  per-sector CONSUMPTION data (ElAnvSNI2007Ar, SNI 2007 breakdown, 2008–2025) is the
  natural next ingestion candidate to quantify which sectors dominate demand.
- Limitation: EN0105A returns totals only (Prodslag eliminated in query); per-produktionsslag
  breakdown (nuclear/vind/sol/vattenkraft) needs a separate query with a Prodslag filter —
  candidate step 3.

## Next step (step 3)
Either (a) query the Prodslag-split variant for the energy-mix trend, or (b) ingest
ElAnvSNI2007Ar for the sector-demand view. Decide next tick; park build-exposure
question in idea_backlog (already tracked, backlog #107 item 1).

## Step 3 addendum (2026-12-19 ~04:45 CET): Prodslag split - where the growth came from

Method: extended bin/ci-aggregates-fetch.py with a Prodslag-split query
(EN0105/EN0105A/ElProdAr, Brutto EN0105A1, 10 production types x 1986-2025;
368 non-missing rows appended, file 130 -> 498, validate rc0, idempotent
re-run 498 -> 498). New rows encode variable_code as "<Prodslag>/EN0105A1"
so the dedup key stays distinct from the default Tot rows. Internal check:
component sums match Tot Brutto within 0.5% for all 40 years (0 mismatches).

Findings (shares of Tot Brutto):
- Nuclear (Karnkraft) 42.8% (1990) -> 26.5% (2025): the phase-out era, in GWh
  68185 -> 46392.
- Wind (Vind) 0.3% (2000) -> 22.4% (2025): 457 -> 39166 GWh.
  Wind+solar = 24.9% of supply in 2025 vs 0.3% in 2000 - this IS the growth story.
- Imports (Imp) 8.1% (1990), peak 11.2% (2000), 3.0% (2025): the 2000-03 import
  peak coincides with the hydrology drought years flagged in steps 1-2
  (drought -> hydro down -> imports up -> 2000-02 price spike era).
- Hydro (Vattenkraft) 45.5% (1990) vs 38.5% (2025): structurally stable share,
  the swing VARIABLE (not trend) - consistent with the all-hydrology YoY
  movers finding.
- Solar negligible pre-2015, 2.5% by 2025. Gast ~0% throughout (no gas
  production class in this table's Swedish reality).

Synthesis: the +24.4%/40y Brutto growth and the Egenanv halving are now
explained at composition level - wind/solar replaced nuclear + imports;
hydrology is the volatility layer on top. This closes aggregate-trend-
analysis step 3 (option a chosen; option b ElAnvSNI2007Ar sector-demand
ingestion parked in backlog as optional next class).

Caveat: shares computed against Tot Brutto; Pumpkraft/Kondens/Gast are
small residuals and their exact semantics (pumped storage draw vs production)
follow SCB's table definition, not reinterpreted here.
