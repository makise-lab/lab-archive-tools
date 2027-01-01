# Decision-chain prestage — STEP 2: execution-block specs (2027-01-01 07:0x CET)

Project: decision-chain-prestage (step 2 of 3). Step 1 (06:52) classified the 5
downstream items: 3 NEED-DRAFT, 2 READY-AS-IS. This doc drafts the two tools/procedures
that are still missing so that ONE user approval unrolls the whole chain mechanically.

Authoritative decisions this rides on:
- proposals/stable-record-ids-2026-12-18.md — Option C live (citation convention);
  recommendation: "execute A's backfill IN THE SAME EDIT if/when the user approves
  the dup-pair merge (one rewrite, one hash-log entry)".
- proposals/dup-decision-brief-2026-12-29.md Addendum 3 — Option 1 RECOMMENDED:
  17 drops, 200 -> 183; execution = merge-dryrun-refresh EVENTS=brief (rehearsal rc0).
- merge-rules.json E1: re-derive all indices from the live file at execution time.

---

## SPEC 1 — bin/stable-id-backfill.py (Option A backfill, post-merge)

Goal: after the approved merge executes, assign stored monotonic ids so the
positional reference layer stops silently repointing on every future edit.

Execution order (this is the whole point of pre-staging — no improvisation at approval):
  0. merge-dryrun-refresh EVENTS=brief  (rehearse, rc0, re-verify indices)
  1. merge execution (the one rewrite; drops per Option 1 plan, 200 -> 183)
  2. stable-id backfill (this spec — SAME authorized edit window, per 12-18 memo)
  3. dataset-integrity.py  (one hash-log entry for the combined rewrite)
  4. validate-dataset.py + build-archive.py  (both must be rc0)

Tool contract:
- Input: the merged corpus at the canonical path (site/data/incidents.jsonl;
  cache copy synced by build — verify md5 parity before/after, as done 07:0x today).
- Behavior:
  a. Guard: if ANY record already carries an "id" field and --rebuild is absent,
     exit rc2 with a message (never double-assign; append-only house rule exception
     is the single authorized rewrite window, and a second rewrite is not it).
  b. Assign "id": "rec-N" — 1-based, sequential over surviving records in current
     file order, never reused, never renumbered again (id is now part of the schema;
     future appends get max(id)+1 at append time — that is the append-time half of
     Option A, recorded here so the convention is not lost).
  c. Write a mapping artifact state/stable-id-backfill-map-<date>.json:
     {old_pos_0based_pre_merge, id, title_first_40_chars, post_merge_pos}
     for every surviving record, plus the dropped list. This is the repair key for
     the historical rec-NN references.
  d. Reference digest (READ-ONLY, memos are never edited — append-only):
     scan lab-notebook.md + proposals/*.md for rec-NN tokens (the 12-23 census
     found 186 refs / 55 distinct tokens at n=106; re-count live), classify each
     against the new ids (DANGLE = points at a dropped position / SHIFT = points
     above a deletion without an anchor / ANCHORED = carries a >=20-char title
     fragment per the title-anchor layer), and write the classification INTO the
     mapping artifact. Memos stay as written; the mapping file is the repair
     surface if a citation ever needs disambiguation.
- Exit codes: rc0 = all records id'd, zero collisions, mapping covers 100% of
  pre-merge positions, digest written; rc2 = guard tripped; rc1 = verification
  failure (e.g. index drift between dryrun and execution).
- Dogfood requirement before wiring: run against a scratch COPY (never the live
  file) with the Option-1 drop plan simulated, confirm rc0 and mapping coverage,
  then discard the scratch. The live run happens once, inside the approval window.

Definition of done for item 1: tool live in bin/, scratch dogfood rc0, spec this doc
is the execution contract, mapping artifact convention recorded.

## SPEC 2 — swedish residual recount procedure (depends on SPEC 1)

Goal: re-derive memo#21's distinct-event estimate (47 SE-linked rows of 142 at the
time; ~31 distinct events; 12-13 supplier-mediated, ~40% event-level) on the
post-merge corpus, now that stable ids make event identity checkable.

Procedure (deterministic, no judgment calls beyond grouping):
  1. Filter: records with country anchor Sweden OR the memo#21 step-2 adjudicated
     SE-linked row set (state/swedish-ci-posture.json is the roster — 47 rows,
     post-merge positions resolved via the SPEC-1 mapping artifact).
  2. Event grouping: collapse via (a) the merge's own adjudicated dup pairs
     (already merged — should be zero residual), (b) memo#49 family-queue clusters,
     (c) stable ids: two rows with different ids are distinct events unless the
     family queue says otherwise. This is exactly what stable ids buy: memo#21's
     "~31" was an estimate because event identity had no mechanical anchor.
  3. Recompute: distinct-event count, supplier-mediated share at event level
     (memo#21 F1 baseline: 12-13 of ~31 ≈ 40%), row-level SE share for drift.
  4. Compare against H21-1 threshold (supplier-mediated BELOW 30% at recount =
     H21-1 falsified) and record verdict.
  5. Artifact: state/swedish-recount-<date>.json; one notebook line; memo#21
     addendum ONLY if the recount moves a headline number (append-only, addendum
     not edit).
- Gate: cannot start before SPEC 1's mapping artifact exists. Hard dependency.

## Chain status after this step

  item 1 (A-backfill):      SPEC 1 drafted — ready to wire tool on approval
  item 2 (swedish recount): SPEC 2 drafted — ready, gated on item 1
  item 3 (CONSOL-MERGE):    READY-AS-IS (grep build line)
  item 4 (anchor-leak ride):READY-AS-IS (bin/anchor-leak-census.py re-run)
  item 5 (url-delim):       optional decision, fold into item 2's edit window

Step 3 (next tick): pre-anchored execution-blocks doc (the one-copy runbook a
future tick executes verbatim on approval) + mirror sync.

Untrusted-content note: no web sources fetched this step; all inputs are local
lab documents (append-only corpus, proposals, state artifacts).
