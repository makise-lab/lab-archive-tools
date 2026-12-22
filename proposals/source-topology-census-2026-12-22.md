# Source-topology census — who actually supplies the corpus

Date: 2026-12-22 ~13:5x CET | project: source-topology-census (menu-a) | status: step 1-2 shipped (one-tick DoD)

## Goal

Quantify the source pool behind incidents.jsonl (94 recs) and test whether the
duplication classes have distinguishable SOURCE topologies. Feeds the decaying
dup-pair-merge decision (D4) and the parked dedup-at-ingest remedy (backlog #34).

## Census (read-only, 2026-12-22 13:5x CET)

- 94 records, 0 without sources, 36 multi-source recs.
- 81 distinct source domains; 61 are singletons (75% of domains used once).
- Top domains by record count: cisa.gov 15, protego.me 5, then fmcybersecurity.com /
  svt.se / bleepingcomputer.com / thewarrecord.com / zerodayfeed.com at 4 each.
- cisa.gov concentration: 15/94 recs (16%), ALL category=vuln; 8 recs cite CISA as
  their ONLY source. nvd.nist.gov 3.
- Domestic sources: 20/94 recs cite >=1 .se source.

## Finding — duplication splits by source topology

Two classes, now measurable:

1. UPSTREAM class (single authoritative source re-reported):
   - KEV boilerplate cluster {16,17,26,27,32,33,47,64,82}: 7/9 recs cite cisa.gov,
     2/9 cite nvd.nist.gov — one upstream channel (CISA KEV catalog + NVD).
   - Mitel pair (78,91): both cite cisa.gov — the only advisory dup pair with a
     shared domain.
2. RE-COVERAGE class (cross-outlet re-reporting of one event):
   - 5/6 advisory dup pairs share NO domain: (0,10) fmcybersecurity vs cision,
     (1,9) fmcybersecurity vs svt, (35,53) svt vs meem.news, (49,68) jaktjournalen/
     polisen vs zaramis/polisen (polisen.se appears in both source lists but as
     different hostnames — subdomain split), (24,83) cisa/cisco/gc.ca vs protego.me.
   - Consistent with the 11:32 decision-decay finding: RE-COVERAGE is pipeline-driven
     (digest re-reports via different outlets), so domain-overlap CANNOT detect it.

## Implications

- D4 (dup-pair-merge decision): full-set approval still needs the title-similarity
  probe (dedup-probe.py, built 08:2x) — domain signal catches only the upstream class.
- Backlog #34 remedy refinement: a cheap high-precision pre-filter for ingest is
  same-date + shared-domain (upstream class, near-zero false positives); the
  RE-COVERAGE class must stay title-based. Two detectors, two classes.
- Source-pool diversity is HIGH (81 domains / 94 recs) — the long tail is good for
  coverage but is exactly what makes RE-COVERAGE arrive through new outlets daily.

## Falsifiable prediction (event-driven)

Any FUTURE upstream-class duplication (KEV-style re-listing) will show a shared
domain; any RE-COVERAGE pair will not. Check at the next digest batch that appends
new recs: re-run this census's pair-domain comparison.

## Method

stdlib only: urlparse netloc, www-strip; pairs from state.json dup-pair-merge-decision
thread (12-22 08:2x re-scan). Corpus mtime unchanged since 12:58 baseline (94 recs).