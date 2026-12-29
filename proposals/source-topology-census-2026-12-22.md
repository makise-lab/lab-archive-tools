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
---

## Addendum — 2026-12-29 10:3x CET (source-topology-refresh step-2/3)

Census re-derived at live n=175 (step-1, state/source-topology-refresh-step1.json):
137 domains / 98 singletons (71.5% vs 75.3% baseline — STABLE, not collapsing);
cisa.gov 15->23 recs (16.0%->13.1% share, still 100% category=vuln, still top
domain); domain-refs/record stable 1.41->1.43. New window (idx 94-174, n=81):
69 domains / 48 singletons (69.6%), cisa.gov +8.

### Adjudication of the 8 new-window cisa.gov recs (step-2)

| rec | class | verdict |
|---|---|---|
| {101,116} | UPSTREAM same-day | TRUE DUP — identical CVE set + identical cisa.gov alert URL, same date. RECLASSIFICATION: the 12-25 dup-rescan bulk-classified this pair as KEV-boilerplate FP; CVE-set identity proves same event (116 richer, 3 sources). |
| {115,139} | RE-COVERAGE cross-day | TRUE DUP — same 4 CVEs, shared 12-23 alert URL; 139 = ThaiCERT re-coverage. Parallels {78,91}/{100,112} precedents. |
| 129 | angle variant | NOT a dup — exploitation-details frame (securityweek primary), 2/4 CVE overlap. CERT-SE {96,109} precedent. |
| 152 | angle variant | NOT a dup — deadline-expiry + Six Apart new-attack frame (= memo#46 F7 record); {152,171} already adjudicated template-FP in digest-1229 R2. |
| 160 | weekly-summary | NOT a dup — aggregate "no additions" record; overlaps old recs 25/63/79 on deadline CVEs by design. |
| 171 | already adjudicated | digest-1229 R2 template-FP cluster; memo#46 step-2b caveat resolved. |

FAN-OUT: 4 of 8 new-window cisa recs (115/129/139/152) trace to ONE upstream
event (12-23 KEV add) — single-event fan-out via re-coverage + angle variants,
consistent with the memo#46 KEV fan-out finding.

### Verdict on the domain-shared pre-filter (D4 design input)

SURVIVES at scale for the UPSTREAM class: same-date+shared-domain catches
{101,116} and correctly does NOT fire on {115,139} (cross-day); the
RE-COVERAGE class stays title/CVE-based, and the CVE-overlap channel catches
{115,139} at 4/4 containment. The 12-22 two-detector/two-class split holds at
n=175. New class error found: bulk "formulaic KEV title" classification can
miss a true same-day dup when CVE sets are identical ({101,116}) — the
CVE-overlap channel, not title tokenization, is the arbiter.

Drop arithmetic: +2 pairs to the dup-pair-merge queue ({101,116} reclassified,
{115,139} new); user OK still pending (append-only convention).
