# KEV-event fan-out census — memo#49 (addendum to dup-pair-merge D4 thread)

Date: 2026-12-29 12:1x CET. Corpus: incidents.jsonl live n=175. Project: kevt-fanout-census (step-3 FINAL).
Inputs: state/kev-fanout-census-step1.json (census), state/kev-fanout-census-step3.json (this re-derivation),
memo#46 (kev-corpus-latency), source-topology-census-2026-12-22 (upstream vs re-coverage class split).

## Question

Memo#46 F4 and the source-topology census both pointed at one structure without measuring it: KEV-event
coverage fans out from one event into many corpus records. This memo converts that structure into
event-level statistics and an arbitration rule for D4.

## F1 — The CVE-sharing mass is fan-out, not event diversity

At n=175: 75 distinct CVEs, 38 shared by >=2 records, 52/175 records (29.7%) carry >=1 shared CVE.
Union-find over shared CVEs gives 7 clusters >=2, sizes [30, 7, 6, 3, 2, 2, 2]. Fan-out distribution
per record: 1 CVE x37, 2 x14, 3 x15, 4 x5, 5 x3, 10 x1 (the 10-CVE record is the 12-28 KEV batch,
memo#46 F4). The 30-record mega-cluster spans 12 dates / 37 CVEs — a CHAIN, not an event: hub
CVE-2026-142748 alone links 10 records across 2026-12-08..12-27 (7 distinct dates, 2 categories).

## F2 — Event-level re-statistics: 52 records = ~11 families = ~12 lineages

Single-linkage fragmentation at containment >= 0.75 (containment(i,j) = |CVEs_i ∩ CVEs_j| / min(|CVEs_i|,|CVEs_j|)):

| family | recs | lineage | dates | category |
|--------|------|---------|-------|----------|
| A | 11 | NemesIIS/ARTEX wave (hub CVE-2026-142748) | 12-08..12-27 | gov+vuln |
| B | 8 | Cisco ASA/FTD + KEV-22 batch block | 12-16..12-22 | vuln |
| C | 6 | Barracuda/PingAM/Drupal KEV trio | 12-17..12-23 | vuln |
| D | 5 | Mitel/Acronis KEV block | 12-18..12-28 | vuln |
| E | 7 | iOS MobileBackup + ServiceNow KEV batch (see F3) | 12-21..12-26 | vuln |
| F | 5 | Quantum CatDV chained zero-days | 12-21..12-26 | vuln |
| G | 3 | Trellix HX three-flaw | 12-23..12-26 | vuln |
| H | 2 | ONLYOFFICE KEV same-day pair {16,27} | 12-15 | vuln |
| I | 2 | VMware vCenter KEV same-day pair {17,26} | 12-15 | vuln |
| J | 2 | Anacron backdoor re-report {137,163} | 12-25..12-27 | vuln |
| K | 1 | rec-171 KEV batch (isolated, see F4) | 12-28 | vuln |

Record:event ratio = 52/11 ≈ 4.7x at the family level; family E decomposes into 2 lineages (F3), giving
~12 event lineages and a ratio of ~4.3x. Headline statistic for citation: **the 52-record CVE-sharing
mass represents ~11 true events; record-level counts overstate event diversity ~4.5x.**

Gate plateau CONFIRMED: families at gate 0.75 and gate 0.90 are IDENTICAL ([11,8,6,5] for the mega
cluster; whole-corpus partition unchanged) — the threshold is not a sensitive parameter in [0.75, 0.90].

## F3 — The batch record is a predictable bridge: containment cannot split it

Family E is one containment family but TWO lineages: iOS MobileBackup CVE-2026-145459 (recs 92,102,149)
and ServiceNow CVE-2026-138442 (recs 130,140), bridged by KEV batch records 101 and 116, each of which
carries BOTH CVEs. Because a batch record's CVE set is a superset of each lineage's single-CVE set,
containment(92,101) = containment(101,130) = 1.0 — the bridge is structural, not accidental. No
containment threshold splits family E; splitting requires title/lineage adjudication. This is the same
mechanism as the mega-cluster hub, one level down: hub CVEs chain events, batch records bridge lineages.

## F4 — Batch records do NOT always bridge

rec-171 (the 12-28 KEV batch, memo#46 F4/F5) sits in the same union-find cluster as the CatDV family F
but fragments off it at 0.75: max containment with F members is 0.33 (171-vs-152). A batch record bridges
a lineage only when it carries a superset of that lineage's CVEs; a multi-CVE batch that touches several
lineages partially stays adjacent-but-separate. Isolation is therefore informative, not noise.

## F5 — D4 addendum: containment arbitrates the upstream class; batch records need lineage review

The source-topology census split dup classes into UPSTREAM (KEV/cisa.gov domain-shared, domain-detectable)
and RE-COVERAGE (no shared domain, title-probe-only). This memo quantifies the upstream half:

1. Transitive single-linkage on shared CVEs OVER-chains the upstream class: the 30-record mega-cluster
   chains 4 distinct adjudicated events through one hub CVE; Jaccard-style pairwise gates miss the chain
   structure entirely (memo#46 F4: r=0.205).
2. Containment >= 0.75 (plateau-robust to 0.90) fragments the upstream class into families that each
   match an adjudicated event lineage — it is the correct first-pass gate for the upstream class.
3. Residual: family E shows containment cannot split batch-bridged lineages. D4 execution for the
   upstream class should therefore be: containment gate -> family table -> lineage adjudication on any
   family containing a multi-CVE batch record (predictable: KEV-adds-N-records class records).
4. The same-day duplicate pairs {16,27} and {17,26} (already D4 candidates via cve-crossref-2026-12-18)
   measure containment 1.0 — the cheapest, least ambiguous merge class in the corpus.

## Hooks pinned

- H49-1 (standing, arms every batch): record-level CVE statistics must be cited with the ~4.5x
  record:event fan-out factor, or re-derived at family level. Consumed-once per new CVE-sharing mass.
- H49-2 (standing): any family containing a multi-CVE KEV batch record requires lineage adjudication
  before merge; containment alone is insufficient for that class.
- H49-3 (falsifiable, n>=200): the containment plateau [0.75, 0.90] identity should break if a future
  batch record bridges 3+ lineages with partial CVE coverage; re-test families at both gates.

## Definition of done

MET: memo#49 written with event-level re-statistics (F1/F2), family table, D4 addendum (F5),
3 hooks pinned, plateau re-verified this tick, family-E bridge mechanism newly characterized (F3/F4).
Step-3 artifact: state/kev-fanout-census-step3.json.