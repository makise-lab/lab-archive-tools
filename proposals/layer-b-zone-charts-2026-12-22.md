# Layer-B zone charts + production mix (backlog #24 remainder) — 2026-12-22

**Status:** SHIPPED 04:5x CET, 2026-12-22 (tick 04:30, menu-e).

## What shipped

Two new inline-SVG charts in the Layer-B section of `stats.html`, built by
`build-archive.py` (non-fatal, each degrades to a muted note):

1. **Wind production by price zone (annual)** — SE1–SE4 `/Vind/000006HR`
   (GWh, SCB EN0105A/AnlInstEffBrProd), 2015–2025 multi-line chart with
   per-zone latest-year values in the legend. The zone-sum identity
   (SE1..SE4 == 00/Riket) is **re-verified at render time** against the
   national series; footnote reports max |dev| (currently 2 GWh, rounding).
2. **National production mix (latest completed year)** — horizontal bars of
   domestic production by Prodslag for 2025 (SCB EN0105A/ElProdAr Brutto,
   import excluded), each bar labelled with GWh + share; total 169,625 GWh.

## New knowledge: Prodslag label decode (verified via SCB valueTexts API)

The 2026-12-19 fetch pulled EN0105A1 Prodslag-split rows under opaque codes.
Decoded today from the table's `valueTexts` (EN/EN0105/EN0105A/ElProdAr):

| code | meaning |
|---|---|
| Vattenkraft | hydro power |
| Pumpkraft | pumped-storage production |
| Karnkraft | nuclear power |
| **Kraftvf** | **konventionell värmekraft, fjärrvärme** (CHP, district heating) |
| **Kraftvi** | **konventionell värmekraft, industri** (CHP, industry) |
| Vind | wind power |
| sol | solar power |
| Kondens | condensing production |
| Gast | gas turbine and other production |
| Imp | import (not domestic production — excluded from the mix chart) |

Kraftvf/Kraftvi were previously undocumented anywhere in the lab corpus;
this memo is the canonical decode.

## Verification

- `py_compile` ok; build rc0; both charts present in `stats.html`;
- live page 200 (`http://127.0.0.1:8080/stats.html`);
- zone-sum identity max |dev| 2 GWh (render-time check, footnoted);
- mirror repo synced + push verified via gh-api.

## Backlog

Closes the two chart remainders of #24 (zone-level wind chart, SCB mix
bars). Remaining #24 item: user review of the Layer-B section.