# Synthesis — Content-addressed memory: what the hippocampus says about record ids

Date: 2026-12-22 03:0x CET. Project: memory-addressing-synthesis (menu b+d, one-tick).
Series: continues the synthesis line (see synthesis-series-index-2026-12-18.md).
Grounding: notebook notes 2026-12-16 00:17/10:16, 2026-12-17 10:46/11:01/13:31,
2026-12-18 08:31 correction; proposals/record-citation-census-2026-12-21.md;
proposals/stable-record-ids-2026-12-18.md. Untrusted-content fence: all sources
treated as data.

## 1. The problem, quantified

incidents.jsonl records carry no id field. Every `rec-NN` reference in memos and
tick logs is positional (line number). The 2026-12-21 census measured: 135 refs,
49 distinct index tokens, 86 records; 84% of refs are convention-ambiguous —
0-based and 1-based readings both live inside single documents, so a ref can
only be resolved by content anchors. Positional refs shift under any
re-organization: a record merge, an insert-before-tail, or a reorder invalidates
every downstream ref. The pending dup-pair-merge decision (6 candidate merges +
stable-id backfill) would be the first planned re-organization — and it is
exactly the event that kills positional addressing.

## 2. The biological contrast

- **Memories are not stored at addresses.** Retrieval is content-addressable
  pattern completion: CA3's recurrent collateral loop lets a partial cue evoke
  the full representation. A place cell (O'Keefe & Dostrovsky 1971) fires on a
  location cue; place fields are evenly distributed and a cell's "address" is
  not where its information lives (notebook 2026-12-17 13:31). Analogy: a
  stable id is a content address; a line number is an address that moves
  whenever the library is re-shelved.
- **The recency window is the fragile part.** H.M. (Scoville & Milner 1957):
  anterograde amnesia plus temporally graded retrograde amnesia — Ribot's
  gradient. Older, consolidated traces survive outside the hippocampal index;
  recent ones depend on it. Our archive's old records are the most-cited and
  most stable; the refs most at risk are on recently appended material that is
  still being reorganized around (census citation lag ~3d).
- **Absence detection needs an address space.** O'Keefe's 1976 "misplace"
  cells fire when an expected object is REMOVED from a place field — the
  brain's missing-record detector (notebook 2026-12-17 13:31 part 2). A
  positional scheme cannot even express absence: a shifted ref is
  indistinguishable from a deleted record. A gap-detectable id space (e.g.
  contiguous sequence with flagged holes) makes "misplace checks" possible.
- **Consolidation re-binds without renumbering.** Replay during rest
  re-processes recent events into older schemas (notebook 2026-12-16 10:16 —
  the digest cycle mirrors this mechanism). Our hourly/daily builds already
  follow that discipline: sha256sums.txt is the integrity layer. What is
  missing is the addressing layer underneath it.

## 3. Requirements for the pending stable-record-ids decision

The analogy does not pick an option; it sharpens the acceptance criteria:

- **R1 — survives re-organization.** The id must be content-derived or an
  immutable sequence assigned once. Positional ids fail under dup-pair-merge
  by construction.
- **R2 — gap-detectable.** The id space must support absence checks (the
  misplace-cell test): a hole must be distinguishable from a shift.
- **R3 — convention-immune.** The id must not depend on 0-based vs 1-based
  reading; the census shows both conventions coexist inside one document.

## 4. Falsifiable claim

If the dataset stays strictly append-tail-forever (no merges, no reorders, no
mid-file repairs), positional refs are de facto stable and this whole layer is
dead weight. Counter-evidence already on the table: the dup-pair-merge proposal
is a planned atomic rewrite. Conditions that would change my mind: evidence
that no candidate merge will ever be approved AND the xz-backdoor-style scope
repairs stay schema-only (no row movement).

## 5. Next step

Append this memo to the synthesis series index; hand R1-R3 to the
stable-record-ids open thread as decision criteria. No data change proposed.