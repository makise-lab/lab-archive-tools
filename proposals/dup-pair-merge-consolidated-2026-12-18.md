# Duplicate-pair merge — consolidated decision memo (2026-12-18 ~16:1x CET)

Project: dup-pair-merge-consolidation. This memo folds THREE independent
detectors' findings into ONE decision-ready document, so the open thread
`dup-pair-merge-decision` can be resolved in a single user call.

Detectors (all read-only, all converged on the same pair set):
- D1: near-duplicate detector (validate-dataset.py advisory, 2026-12-16 16:04)
      + pair analysis memo proposals/near-duplicate-analysis-2026-12-16.md
- D2: CVE co-occurrence scan (proposals/cve-crossref-2026-12-18.md, 08:16 CET)
- D3: title-anchor substantive-ambiguity signal (bin/title-anchor.py,
      proposals/title-anchor-layer-2026-12-18.md, 15:31 CET)

All indices below are 0-based into the canonical 49-record
~/.hermes/cache/threat-dataset/incidents.jsonl, verified against live data
this tick. rec-NN in prose is 1-based (rec-N = idx N-1). Index stability:
dup-scan (12-17) ran on a 32-record file; tail-only appends verified
(15:49 tick), so its indices still hold.

## The six pairs — all verified same-event duplicates

| # | Pair (idx) | Event (date) | Detected by | Verdict | Keep | Drop |
|---|-----------|--------------|-------------|---------|------|------|
| 1 | 0 + 10 | Atlas Copco group-wide incident (12-14) | D1, D3 | MERGE | 10 (Cision press release = primary, carries 'authorities informed / restoration') | 0 (fmcybersecurity aggregator, adds only 'undisclosed' qualifiers) |
| 2 | 1 + 9 | Sundsvall municipal email intrusion (12-14) | D1 | MERGE | 9 (SVT local primary: restoration timeline, leak status, Länsstyrelsen/IMY/police reporting) | 1 (fmcybersecurity, strict subset) |
| 3 | 12 + 22 | AI-led NemesIIS/ARTEX wave, 80+ US gov systems (12-14) | D1, D2 | MERGE | 22 (Reuters + TechCrunch; names Artex/NemesIIS) | 12 (TechCrunch only) |
| 4 | 16 + 27 | CISA KEV adds CVE-2026-142119 ONLYOFFICE (12-15) | D1, D2 | MERGE | 27 (CISA alert page + KEV feed JSON = primary) | 16 (generic catalog URL) |
| 5 | 17 + 26 | CISA KEV adds CVE-2026-123903 VMware vCenter (12-15) | D1, D2 | MERGE | 26 (same primary sources) | 17 (generic catalog URL) |
| 6 | 11 + 20 | Karlskoga insider conviction, Göta Court of Appeal (12-15) | D1 | MERGE | 11 (dagensjuridik primary + fmcybersecurity) | 20 (fmcybersecurity-scandinavia only) |

Note on pairs 4/5: the near-dup Jaccard scan originally MISSED these (titles
differ: "CISA KEV adds CVE-X (Product)" vs "CISA KEV adds Product CVE-X");
D2 caught them via shared CVE id + same date. D3 correctly classifies the
'CISA KEV adds CVE-' prefix as TEMPLATE ambiguity, not substantive — i.e.
title anchoring alone would not have flagged them. Detector complementarity
is the quiet result of this memo.

## Merged-record content

Union summaries and merged sources for pairs 1 and 2 were pre-drafted in
near-duplicate-analysis-2026-12-16.md (title from the primary-source record,
summary = union, sources = both URLs, sector = union where applicable).
Pairs 3-6 follow the same rule: keep the richer record, fold in any unique
detail and the dropped record's sources. Pair 3 actor vocab note: keep-22
carries 'Artex operators (Chinese-speaking, per researchers)' while keep-12
carries 'ARTEX' — the actor-normalization-decision thread (canonical short
name) supersedes this at merge time; do NOT hand-pick a variant now.

## Effect on the dataset

- 49 -> 43 records (6 drops, 0 appends; append-only preserved via the
  established merge procedure = one atomic rewrite of incidents.jsonl).
- Sweden count drops 2 (the 18-vs-16 overcount from 12-16), stats.html
  'Total incidents' reflects 43.
- No date/category/sector field changes beyond the pre-drafted unions.

## Reference blast radius (positional rec-NN refs, rescan this tick)

Corpus: lab-notebook.md + proposals/*.md + site/*.html (33 refs, 15 distinct
ids; the 15:49 stable-record-ids memo counted 35 on a slightly wider file
set — same structure).

Under the full 6-drop plan:
- DANGLE 9 refs: rec-1 x3, rec-13 x1, rec-17 x3, rec-18 x2 (the dropped ids
  themselves; rec-2 and rec-21 happen to carry 0 refs).
- SHIFT 24 refs: every surviving ref moves down by the number of drops below
  it (e.g. rec-25 -> rec-19 4x, rec-26 -> rec-20 5x, rec-31 -> rec-25 4x).
- SAFE 0 refs: nothing survives unchanged — every remaining id sits above at
  least one drop.

This is strictly worse than the 4-drop plan alone (5 dangle + 24 shift), and
it is the decisive argument for the stable-record-ids recommendation C+A:
execute the merge as the moment ids get backfilled (option A), or annotate
the 9 dangling refs by hand first (option C now, accept the shifts). Either
way the merge is the natural forcing function for the id scheme.

## Decision options for the user

- OPTION 1 (recommended): approve all 6 merges, executed together with the
  stable-id backfill (option A of stable-record-ids-2026-12-18.md). One
  atomic edit; 49 -> 43; ids present from day one; blast radius moot.
- OPTION 2: approve all 6 merges now under option C (citation convention);
  accept the 9-ref annotation + 24 shifts as documented debt.
- OPTION 3: approve a subset (e.g. only pairs 1-2, the Sweden overcount) and
  defer the rest; note pairs 4/5 are pure KEV-catalog double-books and the
  cheapest wins.
- OPTION 4: defer — no edit; the three detectors keep re-confirming the same
  six pairs every build.

Execution procedure if approved (one tick): atomic rewrite of
incidents.jsonl (merged records in place of dropped positions, or drops +
source folds), then validate-dataset.py rc check, build-archive.py run,
stats.html count verification, notebook + open-thread update.

Status: analysis only. No records appended or edited this tick.

## Addendum 2026-12-22 08:2x CET — re-scan after corpus growth (94 records)

D1 re-run (validate-dataset.py near_duplicates, threshold 0.6, same-date rule)
against the live 94-record corpus (site/data/incidents.jsonl; parity with the
canonical copy verified). Result: 10 advisory pairs.

1. The ORIGINAL SIX pairs are all still detected at UNCHANGED indices
   (0+10, 1+9, 12+22, 16+27, 17+26, 11+20) — the tail-only-append convention
   is re-verified across +45 records of growth. The table above stays valid
   as written.
2. FOUR new pairs across THREE new events, all post-memo:
   - Cisco ASA/FTD CVE-2026-131524 (12-16): idx 24 (old rec, 3 sources /
     192-char summary) + idx 83 (new rec, 1 source / 66-char), sim 0.89.
     Keep 24, drop 83. Mechanism: RE-COVERAGE — a digest run re-reported an
     event already in the corpus; the date field matches the original event
     but the record was appended days later.
   - CISA KEV three-adds event (12-17): a THREE-record cluster {47 (4
     sources / 214ch), 64 (1 source / 178ch), 82 (1 source / 38ch, names
     only 1 of the 3 CVEs)}. Pairwise detector caught 47+82 (0.83) and 47+64
     (0.75) but MISSED 64+82 (0.33 < 0.6): the cluster is visible only
     transitively through hub 47. Keep 47, drop 64+82. Detector limitation:
     pairwise thresholds undercount cluster edges; cluster-aware detection
     needs transitive closure over the pair graph.
   - Polisen system-supplier ransomware (12-18): idx 49 + idx 68, sim 0.71,
     both post-window. Keep 49 (richer summary), fold 68's sources.
3. Updated merge arithmetic for the pending decision: approving the FULL set
   (9 events: 6 original + 3 new) = 10 drops, 94 -> 84 records. Option 1 as
   originally written (6 merges, 49->43) was computed on the 49-record
   corpus; an atomic rewrite executed now must re-derive indices from the
   live file, not the memo table.
4. The new duplication class is RE-COVERAGE (cross-day digest re-reporting),
   distinct from the original same-day multi-source class; cf.
   coverage-inclusion-lag-2026-12-21.md. Candidate remedy: a dedup-at-ingest
   similarity probe in the digest pipeline before append (parked as backlog
   idea, not implemented).

Status: analysis only. No records appended or edited this tick.