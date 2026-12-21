# Synthesis memo #5 — aggregates vs events: two epistemologies of infrastructure knowledge

Date: 2026-12-19 05:31 CET | Project: aggregate-vs-event-epistemology (menu-b, cross-domain-synthesis series #5)
Status: FINAL — ships in one tick (steps 1+2 collapsed; all source artifacts already FINAL).

## Thesis (one line)
The archive knows Swedish infrastructure in EVENT form; Sweden discloses its CI state in
AGGREGATE form — and the two are different knowledge types, not good/bad versions of one
type. The ingestion path shipped overnight (data/aggregates.jsonl, 554 rows) proves the
second epistemology is reachable with stdlib only; where it lives is the pending
category-scope decision.

## 1. The event epistemology (what the archive is)
- incidents.jsonl: 49 records, provenance-based vocab {sweden, government, vuln},
  window-scoped 2026-12-08..17 (category-scope-proposal step 1, 2026-12-18 16:2x).
- The Sweden picture is a LOCAL-PICTURE: 13 category=sweden recs = 9 distinct entities,
  municipalities dominate (6/13 records after dup awareness); ZERO records for core CI
  operators — energy, telecom, rail, ports, Saab, finance (swedish-ci-coverage FINAL,
  step 1).
- 7 of MSB's 11 samhällssektorer have zero records, including six of the seven national
  priority areas (swedish-ci-coverage FINAL, step 2 matrix).

## 2. The aggregate epistemology (what Sweden actually discloses)
The gap is not a news blind spot — it is a FORM mismatch (swedish-ci-coverage step 3
classification: SCOPE, not coverage). Sweden reports CI state as:
- ANNUAL STATISTICS: SCB EN0105/ElProdAr — 40 years of generation/demand in GWh,
  zero gaps (ci-aggregate-ingestion sources memo, 2026-12-19 03:3x).
- OPERATIONAL TELEMETRY: SvK 15-min cross-border flows (2.31M rows, live) + hourly
  aFRR/mFRR reserve auctions (svk-operational-data-ingestion step 1, 04:46).
- EXERCISE DISCLOSURE: NISÖ after-action reports — and the exercise-to-record matrix is
  INVERTED: the state exercises energy/telecom/transport, exactly the archive's empty
  sectors (swedish-ci-coverage step 2; NISÖ notebook note 2026-12-18 07:31).
The knowledge exists in public; it simply is not event-shaped, so an event-shaped
pipeline structurally cannot see it.

## 3. The bridge now exists (and what it shows)
bin/ci-aggregates-fetch.py → data/aggregates.jsonl: 554 rows (SCB series 498 incl.
Prodslag mix + SvK catalog 9 + SvK daily/monthly aggregates), validate rc0, idempotent.
First decision-grade findings (aggregate-trend-analysis FINAL, 04:15/04:45):
- Brutto demand +24.4% over 40 y (140,486 -> 174,794 GWh); all large YoY swings are
  hydrology (wet/dry cycles), not structural.
- Mix shift: Vind 0.3% -> 22.4%, Karnkraft 42.8% -> 26.5% (1986 -> 2025); imports peak
  11.2% (2000) -> 3.0%.
- The archive's Dec-2026 incident window starts ~3 years after the 2021-23 demand-dip
  trough — the incident record and the aggregate record describe different slices of the
  same system at different resolutions.

## 4. The boundary (why side dataset, not new category)
Aggregates carry no actors, no CVEs, no dates-of-occurrence; they carry state, trends,
and cadence. Forcing them into the event vocabulary would corrupt both:
- SvK caveat: reporting is INTERMITTENT (~1,191/2,016 expected rows/day) — aggregates
  are "reported flows only", not a complete exchange matrix (svk-aggregation-design,
  05:01). A completeness claim the event format would imply is false here.
- This matches category-scope rec A (memo 2026-12-18): boundary documented, vocab stays
  provenance-based, non-event knowledge lives in memos + side datasets. aggregates.jsonl
  IS that second layer, operationalized. If pre-commit C ('kind' field) is ever approved,
  this dataset is the template for what non-event records would look like.

## 5. Relation to the series
Memo #2 (physical layer of cyber, 2026-12-18) concluded: visibility is bounded by
vocabulary — physical-layer threats have no CVE and no taxonomy slot. This memo adds the
complementary half: vocabulary also bounds FORM. Even when a physical threat has a
quantitative shadow (GWh, MW, auction prices), the event pipeline cannot represent it;
the fix is not a bigger vocabulary but a second knowledge layer beside it. The 1989 GIC
note (2026-12-18 07:16) and the Baltic-cable cluster notes (2026-12-16 20:01,
2026-12-18 10:01) are the narrative versions of the same boundary; aggregates.jsonl is
the measurable version.

## Decision relevance
- Reinforces open thread category-scope-decision (rec A + pre-commit C): no new action
  required; if rec A lands, this memo is its worked example.
- Backlog #18-1/#19 (aggregates build-exposure) remains a separate user-decision item;
  this memo does not presuppose it.

Sources (all lab-internal, verified this morning): proposals/swedish-ci-coverage-2026-12-19.md;
proposals/aggregate-trend-analysis-2026-12-19.md; proposals/svk-aggregation-design-2026-12-19.md;
proposals/ci-aggregate-ingestion-sources-2026-12-19.md; proposals/category-scope-2026-12-18.md;
lab-notebook.md notes 2026-12-16 07:16 (totalförsvar), 2026-12-16 20:01 + 2026-12-18 10:01
(Baltic cables), 2026-12-18 07:16 (GIC), 2026-12-18 07:31 (NISÖ); data/aggregates.jsonl (554 rows).