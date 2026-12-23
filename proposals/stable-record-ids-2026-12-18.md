# Stable record ids - blast radius + decision memo (2026-12-18 ~15:49 CET)

Project: stable-record-ids-proposal (backlog #13). Question: incidents.jsonl
records have NO id field; every 'rec-NN' reference in the corpus is positional
(line number). Should the archive add stable ids, and what breaks without them?

## Current state (verified 15:49 CET)
- Dataset: 49 records, ~/.hermes/cache/threat-dataset/incidents.jsonl.
  Field set (all records): actors, category, countries, cve_ids, date, sector,
  sources, summary, title. No id-like field.
- Corpus scan (notebook + proposals/ + decisions.html, same corpus as
  citation-index.py): 35 positional rec-NN references across 7 files -
  lab-notebook.md 19, title-anchor-layer memo 5, vocab-drift memo 5,
  citation-index memo 3, kev-flag/source-link/synthesis memos 1 each.
  15 distinct record numbers referenced; max referenced = rec-33.
- Index convention verified: dup-scan-2026-12-17.md 'idx N' is 0-based; its
  12-17 positions still map correctly onto today's dataset (appends are
  tail-only), e.g. idx 16/27 = 1-based 17/28 = the two ONLYOFFICE KEV records.

## Failure-mode analysis
- APPEND: safe. New records land at the tail; positions 1-49 unchanged.
  (Empirically confirmed: dataset grew 32 -> 49 since 12-17 with no positional
  drift in the dup-scan mapping.)
- TYPE-ONLY REPAIR (schema-drift Option A): safe. No line movement.
- DELETE / MERGE / REORDER: the only breaking operations. A positional
  reference does not error - it SILENTLY REPOINTS. 'rec-17' after a deletion
  above it names a different incident. dataset-integrity.py's sha256 hash log
  detects that a rewrite happened; it cannot tell you WHICH references moved.

## Blast radius of the pending dup-pair merge (open thread, needs user OK)
Drop positions if the 4 verified pairs are executed: 1-based {13, 17, 18, 21}
(ONLYOFFICE, VMware, Karlskoga, AI-wave; see dup-scan-2026-12-17.md).
Against the current 35 references: 5 DANGLE (reference a deleted position),
24 SHIFT (point past a deletion), only 6 safe (all < position 13).
=> 29/35 = 83% of all positional references are disturbed by one approved
data edit. Without stable ids, every citing memo would need manual repair.

## Existing mitigation (shipped today, 15:31 CET)
title-anchor.py: exact >=20-char title-fragment windows survive reordering;
under that lens the orphan rate drops 38 -> 15 (proposals/title-anchor-layer-
2026-12-18.md). Residual ambiguity is exactly the substantive dup pairs
(rec-1..rec-11 Atlas Copco family; the 4 dup pairs) - the dup-pair-merge
thread's problem, not an id problem.

## Options
- A. STORED MONOTONIC ID. 'id' field (rec-NN style, assigned at append time,
  never reused). Backfill = one-time rewrite of 49 records + one hash-log
  entry via the existing alias/merge procedure. References become
  edit-proof. Cost: schema change + rewrite; needs user OK.
- B. DERIVED STABLE ID AT BUILD TIME (short hash of date+title; kev-flag
  Option-D pattern, zero data edit). FLAW: the dup pairs that most need
  stability share date AND title -> hash collision; disambiguating with
  sources[0] changes the id when sources are merged - unstable exactly when
  needed. REJECTED.
- C. STATUS QUO + CITATION CONVENTION. Every rec-NN citation carries a
  >=20-char title fragment (title-anchor layer already measures compliance:
  positional lens consolidated=1/thin=14/orphan=34; anchored orphan=15).
  Re-evaluate the id question when a merge/reorder is executed. Zero cost.

## Recommendation
C now; execute A's backfill IN THE SAME EDIT if/when the user approves the
dup-pair merge (one rewrite, one hash-log entry, all 35 references pinned).
B rejected (collides where stability is needed). This keeps the archive
append-only until an edit is already authorized.

Cross-refs: backlog #13 (stable record ids); consolidation note 2026-12-18
12:01 (record durability rises with cross-referencing); dup-pair-merge-decision
open thread; proposals/citation-index-2026-12-18.md; proposals/title-anchor-
layer-2026-12-18.md; bin/dataset-integrity.py (hash log); bin/title-anchor.py.


## Addendum 2026-12-23 14:17 CET — live-corpus re-derivation (project: quantification-refresh step 2)

Re-derived on the live 106-record corpus (window now 2026-12-08 .. 2026-12-22;
+57 records since this memo) so the pending stable-record-ids decision lands
on current numbers. Reference surface: lab-notebook.md + proposals/*.md +
site/*.html (wider than the 12-18 memo's notebook+proposals+decisions.html).

- Reference census: 186 positional rec-NN refs across 29 docs, 55 distinct
  tokens, max index 105, 0 ghost refs (the 12-18 memo counted 35 on a
  49-record corpus; the 12-21 census counted 135 on 86 records). The
  reference layer has grown ~5x with the corpus — refs are written per-tick
  and never revised (append-only house rule).
- Blast radius under the REVISED 13-drop merge plan (12-23 dedup-probe
  advisory set: original six + Cisco 83 + KEV 64/82 + Polisen 68 + Cisco-66
  + Payex 53 + Mitel 91; 106 -> 93 records): DANGLE 31 refs, SHIFT 155,
  SAFE 0 => 186/186 = 100% of positional references disturbed by one
  approved data edit (vs 83% under the 12-18 6-drop arithmetic). SAFE 0 is
  structural: the minimum drop is idx 0, so every surviving ref sits above
  at least one deletion.
- The 12-21 ambiguity finding (114/135 = 84% convention-ambiguous without
  content anchors) is NOT re-derived here; the resolution mechanism
  (date+title anchor) is unchanged, so the ambiguity ratio is expected to
  hold. The recommendation stands and is STRENGTHENED: stable ids (Option
  C now + A backfill at merge execution) are now the only way the reference
  layer survives the pending merge with any integrity at all.
- No data modified. Analysis only.
