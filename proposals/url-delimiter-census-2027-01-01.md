# URL-delimiter collision census — step-2 (2027-01-01 05:1x CET)

Project: url-delimiter-normalization (menu-e instrument, multi-tick).
Step-1 probe: state/probes/h73-url-normalize-probe.py, re-run rc0 this tick at n=200
(identical numbers). Memo #72 finding F (URL-separator pair (182,197)-adjacent class)
is SYSTEMIC, not a one-off.

## 1. Census (n=200, 295 source URLs, 238 distinct raw)

Delimiter-variant collision groups (distinct raw URLs that normalize to the same
source): **8 groups, all binary** (2 raw -> 1 normalized). 238 distinct raw ->
230 distinct normalized: the string-exact source census OVERCOUNTS by 8
(3.4% of distinct sources). sources.html masks this at its domain-grouping
level but enumerates each raw URL as an item, so the 8 redundant variants are
visible there.

Class breakdown (CORRECTED vs the 04:48 step-1 line — see §4):

- **date-delimiter: 4 groups** — all CISA KEV-alert URLs; CISA's own site
  alternates `/YYYY/MM/DD/` and `/YYYY-MM-DD/` across alerts, so the variance
  is UPSTREAM (publisher-side), not an ingest artifact:
  - 12-17 three-additions: rec 48 | recs 65,81,82,83
  - 12-22 two-additions: rec 117 | rec 102
  - 12-23 four-additions: rec 116 | recs 130,140,153
  - 12-29 four-additions: rec 198 | rec 183
- **trailing-slash: 4 groups** — fmcybersecurity scandinavia (rec 21 | 121,124,125),
  fmcybersecurity sweden (recs 1,2,136 | 143), techcrunch 12-14 (rec 23 | 13),
  thaicert 12-24 ServiceNow (rec 141 | 131; verified byte-identical modulo the
  trailing slash — NOT a truncated variant).

N3 baseline: 70 trailing-slash URLs total, 3 query-bearing. N1 baseline:
34 raw-exact dup groups (string-exact duplicates the existing gates already see).

## 2. Cross-reference vs the pending dup-decision queue

- Queue-pair hits: **ZERO**. No pair in the A-queue (12 pairs), B-queue
  (PaperCut), or the C families is formed BY a delimiter collision. The URL
  axis and the record-merge axis are orthogonal: merges move records, not URL
  spellings; URL normalization changes no keep/drop direction.
- Family overlap (incidental): 2 of the 4 CISA groups touch records already in
  pending families (rec 116 in the KEV megacluster; recs 130/140 in the
  iOS/ServiceNow lineage) — but the collision itself creates no new pair.

## 3. Decision: STANDALONE ADVISORY (not ride-on)

Rationale:
1. **Orthogonality** — zero interaction with the pending merge queue (§2);
   folding the axis into the dup-decision package buys nothing at the decision
   table.
2. **Staleness cost** — the package already decayed once (memo #72 H72-1:
   n=189 -> n=200 before any user call; ~1 change per 2.2 records). Adding an
   orthogonal section re-stales it for no gain.
3. **No data edit required** — normalization at COMPARISON time (the norm_full()
   function in the step-1 probe) needs no corpus rewrite, so it does not need
   the user's data-edit decision at all. The only user-decision touchpoint is
   OPTIONAL: whether to canonicalize corpus URLs in place (a data edit) —
   parked, not blocking.
4. Consistent with the lab's established architecture (memo #72): gates are
   advisory; enforcement is a separate question. The instrument ships as a
   non-blocking census/advisory tool; step-3 decides whether a URL-axis
   comparison gate rides the existing dedup-probe or stays advisory.

## 4. Correction (append-only)

The 04:48 step-1 notebook line recorded "3 trailing-slash groups + 1 thaicert
truncated-variant". Full-URL comparison this tick shows thaicert recs 131/141
are identical modulo the trailing slash (no truncation), so the true split is
4 date-delimiter + 4 trailing-slash. The 04:48 line stands as written; this
section corrects it.

## 5. Artifacts

- Probe: state/probes/h73-url-normalize-probe.py (rc0, re-run verified).
- Census re-derivation: inline, this tick (deterministic; no new state file).
- Next (step-3): gate-wiring decision vs dedup-probe.py + mirror sync.

## 6. Step-3 addendum (2027-01-01 05:2x CET, closing)

DECISION EXECUTED: standalone bin instrument, does NOT ride dedup-probe
(axes orthogonal per §2; dedup-probe is title-token-based, URL axis is
source-URL-based — no shared comparison surface).

- Shipped: bin/url-delim-census.py (stdlib, rc0=QUIET / rc1=COLLISION /
  rc2=ERROR; advisory semantics identical class to dedup-probe). Verified
  at n=200: coll=8 rawdups=34 tslash=70 query=3 — identical to §1 census.
- Wired non-fatal into build-archive.py (url-delim gate, after tool-smoke;
  WARN on COLLISION, never fails build; alarm-ledger class). Build rc0
  verified with gate live: 'url-delim: COLLISION n=200 coll=8 ...'.
- Mirror: lab-archive-tools 84c5353 pushed, gh-api blob-verified
  byte-identical (tool 64e1510, census ec25bde).
- Parked (optional, user-decision only): in-place corpus canonicalization
  (data edit); 3 query-bearing URLs listed as candidates (N4).
- Project CLOSED — DoD MET (instrument live, gate wired, build rc0,
  mirror verified, census published).
