# Source-concentration audit — incidents.jsonl (86 recs, 2026-12-08..12-20)

Date: 2026-12-21 10:5x CET. Project: source-concentration-audit, step 1-2.
Method: stdlib pass over canonical ~/.hermes/cache/threat-dataset/incidents.jsonl
(`sources` field present on 86/86 records). Domains normalized (lowercase, www. stripped).
No data modified.

## Headline numbers

- 86 records, 127 source URLs, **74 distinct domains**.
- HHI over URL shares = **0.0323** (uniform floor 1/74 = 0.0135) — the corpus is
  domain-diverse; no monoculture at the aggregate level. Top-5 domain share = 26.8%.
- Sources per record: 1 URL = 57 recs (66.3%), 2 = 24, 3 = 3, 4 = 2. Zero-url records: 0.
- Swedish-domestic URLs (svt.se, cert.se, polisen.se, af/dn/gp/msb/ir/smhi): 9/127 = 7.1%;
  7/86 records carry at least one domestic source.

## Findings

**F1 — Concentration lives at the RECORD level, not the domain level.**
Aggregate diversity is high, but two-thirds of records rest on a SINGLE source.
Single-source records are spread across all categories (sweden 16, vuln 21,
government 20) and across the whole window (peak 12-17: 14, 12-18: 13). The digest's
verification depth, not its source breadth, is the thin variable. This is the
record-level counterpart of the citation-index orphan/thin tiers — a candidate
tie-in if a 'single-source' flag ever joins the coverage heatmap.

**F2 — cisa.gov is a structural hub, not a bias.**
cisa.gov appears in 14/86 records (17 URLs). Expected signature: vuln-category
records cite CISA advisories/KEV natively. Excluding vuln records, the hub effect
should collapse; the hub is provenance, not editorial concentration.

**F3 — Second-half narrowing signal (weak, n small).**
Consistent record-domain-share HHI: first half (43 recs) = 0.0323 over 45 domains;
second half (43 recs) = 0.0519 over 36 domains. Direction = sources narrowing as
the corpus grows. With n=43 per half this is a HYPOTHESIS, not a trend.
Pre-registered falsifiable check (candidate for prediction-registry at step 3):
**SC-CONC** — on/after 2027-01-01 re-measure; if the December-window pattern was
real, a fresh 2-week window shows HHI at or above 0.05; if noise, it reverts
toward the 0.032 baseline.

**F4 — Domestic-source ratio is a policy question, not a measurement gap.**
7.1% Swedish-domestic URL share is low for a Sweden-scoped archive, but the corpus
is deliberately mixed (sweden/government/vuln categories). The 'sweden' category
itself is domestically sourced (polisen.se, svt.se, cert.se on the 7 records found).
No defect; flag only if the user ever wants a domestic-share target in the digest
prompt (same edit class as the cve-kev-crossref digest wiring, backlog #1).

## Tie-ins

- citation-index tiers (consolidated/thin/orphan): F1 suggests an orthogonal
  'single-source' dimension the tier system does not capture.
- inclusion-lag memo: URL-join machinery (normalized domains) reused here; both
  instruments read the same `sources` field.
- vocab-drift/sector threads: untouched; this audit is read-only.

## DoD status

Step 1 (measurement) DONE this tick. Step 2 (this memo) DONE.
Step 3 (optional): bin/source-concentration.py + non-fatal build line + SC-CONC
registration in prediction-registry.py.

## Addendum — step 3 CLOSED (2026-12-21 ~11:1x CET)

Instrument shipped: bin/source-concentration.py (stdlib, read-only, exit 0
always; --json for the build line; --recent-days N for the SC-CONC
evaluation). Deterministic replay verified: every memo headline reproduces
EXACT — 86/127/74, HHI 0.0323 / floor 0.0135 / top5 26.8%, single-source
57/86 = 66.3% (vuln 21 / government 20 / sweden 16, peaks 12-17:14,
12-18:13), cisa hub 14/14 vuln, half-window 0.0323/45 -> 0.0519/36,
domestic 9/127 = 7.1%.

Method clarifications found while replaying (documented in the tool
docstring):
1. The memo's "sources per record: 1 URL = 57 recs" uses UNIQUE-DOMAIN
   semantics (dist {1:57, 2:24, 3:3, 4:2}); raw len(sources) is
   {1:53, 2:27, 3:4, 2} — 4 records carry >=2 URLs on one domain. The
   tool reports both.
2. F4 MEMO DELTA: the memo's 7/86 domestic-record count matches
   EXACT-domain matching; subdomain-inclusive matching (which the memo's
   own 9/127 URL count requires, via reserv-onprem.polisen.se 12-18)
   yields 8/86. One-record internal inconsistency in the memo; the tool
   reports both counts.
3. F3 half-window method = per-record unique-domain sets, HHI over
   mention shares, index-order halves (append-only dataset).

Build integration: non-fatal informational line in build-archive.py
('source-concentration: HHI=... | single-source ... | SC-CONC PENDING'),
same pattern as inclusion-lag/kev-cadence; full build rc0 verified.

SC-CONC registered in prediction-registry.py (due 2027-01-01, check =
bin/source-concentration.py --recent-days 14). Registry now 12 entries /
8 PENDING. DoD step 3 met; project CLOSED.
