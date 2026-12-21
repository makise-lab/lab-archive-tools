# Sector demand vs archive coverage — 2026-12-19

Project: sector-demand-vs-coverage (menu-a/e). Data: SCB EN0105/EN0105A/ElAnvSNI2007Ar
ingested this tick (752 rows, 2008-2025, into data/aggregates.jsonl via extended
bin/ci-aggregates-fetch.py; validate rc0, idempotent 1306->1306).

Question: does the archive's sector coverage track the demand-side materiality of
Swedish electricity consumers? Decision-relevant input for the category-scope thread.

## 1. Identity verification (AnvOmrade is hierarchical, not flat)

Codes 64/65/Tot/Exp/StamF/Överf/StDi are AGGREGATES; the 35 numeric codes are leaves.
Verified on sampled years (2008, 2016, 2020, 2023, 2024, 2025):

- leaf-sum == 64 ("summa slutlig förbrukning exkl. förluster") — exact 2016+;
  2008 off by -1,318 GWh (classification change; limitation noted below).
- 64 + StamF + Överf + StDi == 65 (incl. losses + statistical differens) — exact.
- 65 + Exp == Tot ("summa förbrukad el") — exact.

2025: Tot 172,123 GWh = 65 (133,263) + Exp (38,860).

## 2. Demand structure, 2025 (shares of 64 = 123,075 GWh; analyst groupings)

| group | GWh | share |
|---|---|---|
| industry/construction/energy/water/waste (incl. mining SNI 5-32) | 51,425 | 41.8% |
| households (incl. fritid + Sol) | 33,995 | 27.6% |
| commerce/business services/ICT | 25,372 | 20.6% |
| public sector/welfare/municipal (street lighting, admin, edu, health) | 6,186 | 5.0% |
| transport/post | 3,842 | 3.1% |
| agriculture/forestry/fishing | 2,255 | 1.8% |

Largest single leaves: industry (26) 44,941; detached houses >10 MWh (51) 18,948.
Public administration + defence (46) alone: 1,570 GWh = 1.3%. ICT (15): 2.5%.

## 3. Demand plateau (export-driven Tot growth)

- Tot 2008->2025: +8.4% (158.7 -> 172.1 TWh); peak 176.9 TWh (2021); 2023-25
  170.4 -> 175.0 -> 172.1 TWh = flat-to-declining.
- FINAL domestic consumption (64): 133.5 (2008) -> 123.1 TWh (2025) = -7.8%.
  The Tot rise is export-driven, not domestic-demand growth.

## 4. Coverage vs materiality

Archive sector labels (49 recs): public/admin domain = 10 of 17 labeled recs
(public sector 4, government 4, municipality 2) vs enterprise 1, cross-sector 6.
Sweden-category recs: municipalities 5/13 (swedish-ci-coverage-2026-12-19.md).

Demand side: public sector = 5.0% of final consumption; public administration alone
= 1.3%. Industry+construction = 41.8%.

=> The archive's public/municipal skew does NOT track demand materiality. This is
consistent with the swedish-ci-coverage finding (gap = disclosure FORM, not news
blind spot) and reinforces category-scope rec A: the archive is a provenance event
log, not a sector sampler. Sector-prioritisation questions should consult the
demand structure (this memo), not record counts.

## 5. Limitations

- Groupings are analyst-defined; SNI-section boundaries approximate (street
  lighting assigned to public/municipal; water/waste split across groups).
- Sol ( PV self-consumption) is model-estimated per SCB metadata.
- 2008 classification drift (-1,318 GWh leaf-sum gap).
- 2025 may be preliminary (latest SCB annual vintage).

Status: FINAL. Feeds open thread category-scope-decision; no schema change needed.