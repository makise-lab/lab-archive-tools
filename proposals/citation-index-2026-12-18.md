# Citation index: quantifying archive consolidation (2026-12-18)

Project: citation-index (started 15:0x CET tick). Tool: `~/lab-archive/bin/citation-index.py` (stdlib, read-only, verified rc=0 on real corpus + `--json`).

## Framing

Memory-science consolidation (Milner 1965; McClelland/McNaughton/O'Reilly 1995; notebook 2026-12-18 12:01): a trace's durability rises with re-referencing. Applied to the archive: a record cited across >=3 independent artifacts is "consolidated" (durable); one never cited is an "orphan trace" whose meaning dies with the next append/reorder. This memo quantifies both layers and feeds the stable-record-ids thread (backlog) + synthesis memo #3 (names as unenforced identifiers).

## Method

Two citation layers scanned across 21 corpus files (lab-notebook.md, proposals/*.md, site/decisions.html):
- **rec-NN layer** — positional references `rec-N` (line number in incidents.jsonl). Counted by citation-index.py.
- **CVE layer** — each record's `cve_ids` strings searched verbatim in the corpus.

## Findings (verified numbers, 2026-12-18 ~15:05 CET)

- rec-NN layer: **0 of 49 records consolidated** (>=3 files); 11 thin (1-2 files); **38 orphan (78%)**.
- CVE layer: 21/49 records have >=1 CVE cited somewhere; **26/49 records carry no CVE field at all** (unfalsifiable at this layer by construction).
- Union: only **22/49 (45%)** of records are cited at either layer; **27/49 (55%) never cited** — positions 1,2,9,10,11,12,14,15,19,20,21,22,24,29,35-43,45-48.
- The 11 rec-NN-cited records are exactly the ones recent work touched (ARTEX drift recs 3/4/13/16/23 via vocab-drift memo; rec-25/26 link-check; rec-31/32/33 hygiene notes). Citation correlates with *being investigated*, not with importance.

## Caveats (honest limits)

1. rec-NN references are positional and **drift**: a memo citing "rec-25" in November may point at a different record after appends. The index counts current-position matches; historical mis-targeting is unquantified (this is precisely the stable-ids argument, now with a number attached).
2. Title-based references (records cited by headline, not rec-N/CVE) are not counted — true orphan rate is <=55%, but the two machine-checkable layers already bound it tightly.
3. Corpus = lab-internal artifacts only; a record could be "cited" by the 07:30 digest without landing in these files.

## Recommendation

Fold citation-index.py into the hourly build as an informational line (like lint-gate/vocab-drift: never fails, prints counts), so orphan-rate becomes a visible trend metric. The stable-ids decision (backlog) gains urgency: without ids, every future citation risks silent mis-targeting, and 55% of the archive is currently one append away from meaninglessness.

Cross-refs: open thread actor-normalization-decision / sector-vocabulary-decision (vocab-drift memos); backlog stable record ids; synthesis memo #3; notebook 12:01 CET consolidation note.