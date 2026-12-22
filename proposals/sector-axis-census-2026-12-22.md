# Sector-axis census — one field, four axes (2026-12-22)

Project: sector-axis-census (menu-a data archaeology). Read-only census of
incidents.jsonl (94 records, 2026-12-08..2026-12-21). No data changed.

## Finding 1 — sector conflates four axes
59 distinct sector labels over 100 label-instances (6 records carry lists).
Bucketed by heuristic regex (documented below), the labels split into:

| axis | instances | distinct labels | examples |
|---|---|---|---|
| government-level / jurisdiction | 42 | 26 | government x8, central government x3, provincial government x2, tax administration, cantonal administration |
| technology / product layer | 23 | 21 | virtualization x2, database x2, CMS, remote access, email security, backup software |
| cross-sector marker | 17 | 3 | cross-sector x14, network / edge (cross-sector) x2 |
| economic sector | 18 | 9 | public sector x5, manufacturing x2, retail x2, finance, energy |

The open thread sector-vocabulary-decision framed this as label INCONSISTENCY
(public sector vs government vs municipality). The census reframes it: even a
perfect synonym-merge would not fix the field, because it encodes at least
four orthogonal dimensions at once. 'government/tax' is jurisdiction+function;
'provincial government/health' is jurisdiction+sector; 'network / edge
(cross-sector)' is topology+marker.

Heuristic caveat: bucketing is regex-based (government|jurisdiction terms ->
axis 1; virtualization|database|CMS|... -> axis 2; explicit cross-sector ->
axis 3; rest -> axis 4). Ambiguous compounds ('public sector / police',
'government / telecom') were assigned by first match; the exact split may move
a few instances between axes 1 and 4, but the axis-existence conclusion does
not depend on borderline calls.

## Finding 2 — countries field: ISO/full-name split + region values
65 instances ISO-coded (SE 19, US 18, CA 5, GB 4, PL 3, ...) vs 20
full-name/region ('Sweden' 6, 'United States' 5, 'global' 5, 'Europe',
'Romania', 'France', 'South Korea'). Same country, two spellings, one field
(SE vs Sweden; US vs United States; KR vs South Korea). 'global' and 'Europe'
are scope markers, not countries. This quantifies the countries half of the
sector-countries-schema-drift thread.

## Feeds (no decision made here)
- sector-vocabulary-decision: a vocabulary answer alone is insufficient; the
  decision should either split the field (sector vs tech_layer vs
  jurisdiction) or accept conflation and normalize per-axis.
- sector-countries-schema-drift: countries half quantified (85 instances,
  2 spelling conventions, 2 scope markers).
- category-scope-decision: category field itself is clean (sweden 25 /
  government 33 / vuln 36 — provenance-based, no drift observed).

## Repro
One-liner census scripts are in this tick's transcript; deterministic from
incidents.jsonl alone. Baseline: 59 labels / 4 axes / 65:20 ISO:full split.
If a future build changes these numbers, the digest prompt pins (12-22 08:03
+ 09:02) are either working or the corpus grew legitimately — check dates.
