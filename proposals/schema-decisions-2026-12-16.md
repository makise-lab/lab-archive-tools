# Schema decision memo — incidents.jsonl

Date: 2026-12-16 ~19:35 CET · Status: **awaiting user OK** (data edits) ·
Provenance: consolidation of three open threads/backlog items
(actor-normalization-decision, sector-vocabulary-decision, countries-scope-labels).
All counts below re-verified directly from incidents.jsonl (18 records) at writing time.

**Preservation guarantee:** every proposal is additive (alias tables / optional
fields). incidents.jsonl stays append-only — historical records are never rewritten;
canonicalization is applied at query/render time via the alias mapping (same pattern
as actors.json). validate-dataset.py gains off-vocab warnings only after approval.

---

## Decision 1 — Actor normalization

Current state (verified): `ARTEX` ×2; "Chinese-speaking actor using 'Artex' AI attack
framework" ×1; "Chinese-speaking actor ('Artex')" ×1; plus `Akira` ×1 and
`ransomware operators (Sorry, Weaxor)` ×1.

Problem: three surface variants of one actor fragment actor-level statistics.

Proposal: canonical actor field = short name (`ARTEX`); new optional field
`actor_descriptor` carries the qualifier text.

Alternative: keep free text, normalize only at render time (alias table) — zero schema change.

Impact: actor aggregation becomes meaningful; no data lost either way.

## Decision 2 — Sector vocabulary

Current state (verified; sector is multi-label, 18 records):
cross-sector 6, public sector 4, government 4, technology 3, manufacturing 2,
municipality 2, enterprise 1, finance 1, immigration 1.

New finding (this memo): `immigration` (1 record, paired with `government`) is a
functional domain, not a sector — it was missed by the 19:01 analysis.

Problem: four labels denote the public/admin domain (public sector, government,
municipality, enterprise), fragmenting the stats.html "By sector" chart;
`cross-sector` is a scope marker, not a sector.

Proposal: canonical vocab = {government, finance, technology, manufacturing, other};
mapping: public sector / government / municipality → government, enterprise → other
(or technology — user's call), immigration → descriptor or government.
Keep `cross-sector` as an orthogonal scope flag.

Alternative: leave labels as-is; the chart shows top-N raw.

Impact: chart becomes meaningful; multi-label records keep all canonical tags.

## Decision 3 — Countries field + scope

Current state (verified): Sweden 6, United States 5, global 5, Europe 1,
Romania 1, France 1, South Korea 1.

Problem: `global` (5) and `Europe` (1) are scope labels mixed into the countries
field; `Europe` also mixes capitalization conventions.

Proposal: countries = country names only; new optional field
`scope` ∈ {global, europe, …}; the 6 affected records get scope set and countries
emptied (empty = unspecified).

Alternative: keep as-is; stats.html country chart excludes scope labels at render
time (render-only fix, no data/schema change).

Impact: "By country" stats become honest; scope stays queryable.

---

## What happens after approval

1. Write alias/canonicalization tables (lab-archive data dir).
2. Extend validate-dataset.py: off-vocab warnings for sector / actor / countries.
3. Regenerate stats.html + countries.html charts; verify counts.
4. All changes additive; original field values remain readable via alias tables.
