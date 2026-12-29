# Country-axis census — memo#48 (addendum to sector-countries-schema-drift thread)

Date: 2026-12-29 11:0x CET. Corpus: incidents.jsonl live n=175. Baseline: sector-axis-census 2026-12-22 (n=94).
Project: country-axis-census (steps 1-3). Step-1 findings in state/country-axis-census-step1.json.

## Findings

### F1 (step-1, restated): notation drift is live and large
ISO-coded share fell 76% -> 49% (76/155 instances) vs the 12-22 baseline. Full-name instances 73, scope markers 6, empty field 38/175 (21.7%).

### F5 (step-2): between-record notation splitting is the dominant distortion
9 countries carry BOTH spellings across different records:

| iso | variants (instances) |
|-----|----------------------|
| SE | Sweden 30, SE 22 |
| US | United States 21, US 21 |
| CA | CA 5, Canada 3 |
| CH | CH 2, Switzerland 2 |
| BE | BE 2, Belgium 1 |
| JP | JP 2, Japan 1 |
| KR | KR 2, South Korea 1 |
| NZ | New Zealand 2, NZ 1 |
| SG | Singapore 1, SG 1 |

Raw token rankings therefore misrepresent the field: Switzerland ranks #14 raw but #5 normalized (+9 shift); France, New Zealand and Denmark vanish from the raw top-15 entirely because their instances split below threshold; the US splits 21/21 between two tokens that each read as a separate country.

### F6 (step-2): within-record mixing is zero — distortion is purely between-record
Instance counts equal record-unique counts for every country (inflation 0 across SE/US/CH/FR/NZ/DK/KR/CA), consistent with step-1 F3 (0/175 records mix spellings). Aggregation distortion comes exclusively from the label dimension (one country = two labels), not from duplicate tokens inside one record.

### F4 cross-check (actor-normalization thread, corpus-temporal F4)
The F4 claim — "country/sector recurrence is inflated by vocab-drift surface variants" — is CONFIRMED in both directions on the countries axis:
1. Distinct-label count is inflated: 9 countries contribute 18 labels instead of 9.
2. Per-label recurrence is DEFLATED: raw Sweden reads 30 where the true per-country recurrence is 52; raw US reads 21 vs true 42.
Recurrence tracking on the raw countries field is therefore meaningful only AFTER normalization, exactly as F4 predicted — now quantified, not just asserted.

## Verdict on the A/B/C decision (countries half)

The 12-22 evidence (65 ISO vs 20 name instances at n=94) no longer describes the field; the live composition at n=175 is 49% ISO / 47% full-name. The decision substance is UNCHANGED and strengthened: a one-time type+notation repair (Option A repair map, proposals/schema-drift-repair-map-2026-12-17.md) plus a vocabulary-guidance sentence on the digest prompt remains the coherent fix. New evidence for the memo: the drift is batch-episodic (F3/F6: never intra-record), so a repair is a clean one-shot edit with no intra-record ambiguity to resolve.

## Definition of done

Met: memo written with re-derived composition at live n=175, explicit verdict on the countries half of the A/B/C decision vs the 12-22 evidence, F4 cross-check quantified.
