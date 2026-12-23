# Merge-rules spec for incidents.jsonl — FINAL (step 5 shipped 2026-12-23 ~03:1x CET)

Status: **FINAL** — §1 census complete; §2-§4 drafted from existing sources;
§5 publication format shipped: `merge-rules.json` (machine-readable artifact,
lab-archive root) is the executable companion to this memo. Cite as FINAL.

Goal: one publishable rules artifact covering the whole dedup/merge procedure,
so decision D4 (dup-pair-merge) approval is a single edit executed against a
written spec instead of a procedure re-derived from five scattered memos.
Precedent: AIR (Kumar et al., arXiv 2609.11030) publishes its merge AND split
rules as data; ours currently live in code + memos only (deep-slot lit-review
2026-12-22 16:32 CET).

## §1 Convention census (step 1 result)

| Convention | Where it lives today | Machine-readable? |
|---|---|---|
| Similarity metric + threshold (containment, >=0.6, stopword set) | bin/dedup-probe.py lines 10-14, 72 | yes (code) |
| Transitive clustering (union-find; fixes pairwise undercount of KEV 3-cluster) | bin/dedup-probe.py line 125ff | yes (code) |
| Ingestion probe mode (--since N) + pre-append title check (--check-title) | bin/dedup-probe.py; digest prompt PRE-APPEND DUP CHECK clause | yes (code+prompt) |
| Two-detector / two-class rule (UPSTREAM = same-date+shared-domain; RE-COVERAGE = title-based only) | proposals/source-topology-census-2026-12-22.md | no (prose) |
| Verdict rule: keep-rich/drop-poor; fold in unique detail + dropped record's sources | proposals/dup-pair-merge-consolidated-2026-12-18.md lines 43-45 | no (prose) |
| Cluster review required for transitive hubs (KEV {47,64,82} chains ~3 real events) | consolidated memo addendum; dedup-at-ingest memo | no (prose) |
| Blast-radius convention: re-derive indices from LIVE file; dangle/shift classes counted pre-edit | consolidated memo lines 63-72 | no (prose) |
| Stable-id coupling (option C now + A backfill in the same edit at merge execution) | proposals/stable-record-ids-2026-12-18.md; thread | no (prose) |
| Append-only preservation via alias/ledger (no rewrite of hash log) | sector-countries-schema-drift thread convention | no (prose) |

Finding: 9 conventions, only 3 machine-readable, and the 3 that are are split
between a script and a prompt clause. The verdict + execution procedure —
exactly what an executor needs at approval time — is prose-only in 4 memos.

## §2 Detector rules (drafted from dedup-probe.py + source-topology memo)

- D1 (title similarity): token containment over title tokens (stopword-filtered),
  threshold 0.6, transitive closure via union-find. Catches both classes.
- D2 (source topology): same date + shared source domain => UPSTREAM candidate.
  Near-zero false positives; catches ONLY the upstream class (domain diversity
  81 domains/94 recs means RE-COVERAGE arrives through new outlets daily).
- D3 (pre-append): same-date + title containment >=0.6 vs existing recs before
  a digest append (digest prompt PRE-APPEND DUP CHECK clause; --check-title rc1).
- Known limitation (recorded, not fixed): pairwise containment undercounts
  3+-member clusters; union-find is the mitigation and D1 is run on the full
  corpus, not per-pair.

## §3 Verdict rules (drafted from consolidated memo)

- V1 keep-rich/drop-poor: keep the record with more verified fields/sources;
  fold in any unique detail from the dropped record (incl. its source URLs and
  actor-vocab notes) into the kept record's content plan.
- V2 hub clusters: any union-find cluster >2 members gets a manual cluster
  review before verdict (KEV boilerplate mega-cluster chains ~3 real events;
  blind transitive merge 94->77 is wrong, cluster review keeps it honest).
- V3 ties: richer = more non-empty required fields, then more sources, then
  earlier date (original event wins re-coverage).

## §4 Execution conventions (drafted from consolidated memo + stable-ids memo)

- E1 re-derive all indices from the live file at execution time (decision
  numbers decay; the 08:2x re-scan already stale-ized the 12-18 numbers once).
- E2 pre-compute blast radius (dangle + shift counts) and report it with the
  edit; expected for the current full set: 10 drops, 94->84.
- E3 stable-id coupling: if D5 approved, id backfill rides the same atomic edit.
- E4 post-edit verification: validate-dataset.py rc0, build green, stats.html
  record count matches, dedup-probe full-corpus re-run shows no residual pairs.
- E5 ledger: dropped positions recorded in an append-only merge ledger
  (old-index -> kept-index map), never a silent rewrite.

## §5 Publication format (SHIPPED 2026-12-23)

`merge-rules.json` (lab-archive root; schema `merge-rules/1`, status FINAL)
carries detectors D1-D3, verdicts V1-V3, execution E1-E5, known limitations,
and the D4/D5 decision coupling in machine-readable form. This memo is the
human-readable companion; pointers added to the corpus README (mirror repo)
and the pending-decision-brief D4 section.

## Cross-refs

- dup-pair-merge-consolidated-2026-12-18.md (+ addendum) — verdict source
- source-topology-census-2026-12-22.md — D2 class split
- dedup-at-ingest-2026-12-22.md — D3 pipeline clause
- stable-record-ids-2026-12-18.md — E3 coupling
- pending-decision-brief-2026-12-22.md — D4/D5 lane
- AIR arXiv 2609.11030 — precedent (rules published as data)