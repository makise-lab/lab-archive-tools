# Decision-chain prestage — STEP 3: pre-anchored execution runbook (2027-01-01 07:2x CET)

Project: decision-chain-prestage (step 3 of 3). This is the ONE-COPY runbook a
future tick executes VERBATIM when the user approves the dup-merge decision
(proposals/decision-package-2027-01-01.md item 2, Option 1 RECOMMENDED).
No improvisation at approval time: every command, expected output, and gate
is pinned here. Append-only discipline: this doc is never edited after the
chain executes; deviations are recorded as an addendum below.

Authoritative inputs (all verified live 2027-01-01 07:2x CET):
- proposals/dup-decision-brief-2026-12-29.md + Addenda 1/2/3 — queue A = 17
  pairs; Option 1 = 17 drops (200 -> 183); Option 2 adds (161,172)+(177,191)
  = 19 drops (200 -> 181).
- merge-rules.json (FINAL): E1 re-derive indices at execution time; E2 report
  blast radius with the edit; E3 stable-id backfill rides the same atomic
  edit window; E4 post-edit verification; E5 merge ledger.
- SPEC 1 (step-2 doc): bin/stable-id-backfill.py contract.
- SPEC 2 (step-2 doc): swedish recount procedure, gated on SPEC 1 mapping.

## FINDING that motivated this runbook (recorded 07:2x)

The 06:52 prestage line said "the merge command itself already pre-staged
(merge-dryrun-refresh rc0)". LIVE VERIFICATION FALSIFIES THE STRONG FORM:
bin/merge-dryrun.py encoded only the 12-29 BASE 12-pair plan; at live n=200
it rehearsed 200 -> 188, not the decision package's 200 -> 183. Addenda
1-3 (five pairs) had accumulated in the BRIEF without a tool refresh.
Fixed this tick: merge-dryrun.py refreshed (backup
merge-dryrun.py.bak-20270101T072x), both modes re-verified rc0:
Option 1 = 17 drops 200 -> 183; Option 2 = 19 drops 200 -> 181; all events
title-fragment-verified against the live corpus; 6 fact-loss caveats
surfaced at runtime (3 base + 3 addendum-sourced). The "one verified
command" claim is now TRUE at the current queue.

## BLOCK 0 — REHEARSAL (run first, always; ~5 s)

    cd /home/makise/lab-archive && python3 bin/merge-dryrun.py

EXPECT: rc0; "drops: 17  corpus 200 -> 183"; "VERIFY: all 17 events verified";
6 caveats printed. If the corpus grew since 07:2x, the tool re-verifies
indices itself (E1) — a FAIL line means index drift: STOP, re-derive, do not
execute. Option 2 rehearsal: add --with-b, expect 19 drops 200 -> 181.

## BLOCK 1 — MERGE EXECUTION (the single authorized rewrite)

Precondition: user approval recorded (thread dup-pair-merge-decision or chat).
One atomic edit per merge-rules.json; everything else rides this window (E3).

  1. Backup: cp site/data/incidents.jsonl
     /home/makise/.hermes/cache/scratch/incidents-premerge-<date>.jsonl
  2. Resolve the 6 fact-loss caveats FIRST (merge summaries before drop, per
     each caveat line printed by BLOCK 0 — the kept record's summary absorbs
     the dropped record's unique facts).
  3. Apply drops: the 17 drop indices resolved by the tool at execution time
     (E1 — never hardcode; read the BLOCK 0 output run live).
     Write via tmp + os.replace (never in-place truncation).
  4. Record the edit in the E5 merge ledger + one notebook line with the
     blast-radius numbers BLOCK 0 printed (E2).

GATE after block 1: wc -l == 183 (Option 1). If not, restore backup and stop.

## BLOCK 2 — STABLE-ID BACKFILL (same edit window, SPEC 1)

Tool: bin/stable-id-backfill.py — MUST BE WIRED FIRST (contract in step-2 doc;
does not exist yet at time of writing — this is the only unbuilt block).
  - Guard: rc2 if any record already carries "id" without --rebuild.
  - Assign "id": "rec-N" 1-based sequential, never reused, never renumbered.
  - Mapping artifact state/stable-id-backfill-map-<date>.json (old-pos -> id
    -> title fragment -> post-merge-pos) + dropped list.
  - Reference digest: rec-NN tokens in lab-notebook.md + proposals/*.md
    classified DANGLE / SHIFT / ANCHORED, written INTO the mapping artifact.
  - Scratch dogfood BEFORE the live run (SPEC 1 requirement); the live run
    happens once, inside this window.
GATE: rc0; mapping covers 100% of pre-merge positions.

## BLOCK 3 — POST-EDIT VERIFICATION (merge-rules E4)

    python3 bin/dataset-integrity.py   # one hash-log entry for the combined rewrite
    python3 bin/validate-dataset.py    # must be rc0
    python3 bin/build-archive.py       # must be green (url-delim + anchor-leak gates live)

GATE: all rc0. A non-zero gate here halts the chain; blocks 4-5 do not run.

## BLOCK 4 — DOWNSTREAM CHAIN (in order)

  4a. SWEDISH RECOUNT (SPEC 2): gated on BLOCK 2's mapping artifact.
      Re-derive the memo#21 ~31-event baseline at stable ids; H21-1
      falsification threshold: supplier-mediated share BELOW 30% = falsified.
      Artifact state/swedish-recount-<date>.json; memo#21 addendum ONLY if a
      headline number moves.
  4b. CONSOL-MERGE registry check: grep the build line
      'citation-index: N recs - consolidated=X thin=Y orphan=Z' — compare
      against the pre-merge build line; flip the registry entry per the
      entry's check: line; one notebook line.
  4c. ANCHOR-LEAK RIDE: python3 bin/anchor-leak-census.py post-merge;
      classify WARN pairs per memo#71 taxonomy (pure-anchor-leak vs
      true-conflict); advisory only, no data edit.

## BLOCK 5 — URL-DELIM CANONICALIZATION (OPTIONAL, user decision)

Only if the user also approves the optional item (decision package item 3).
Runs AFTER block 4a (merge changed indices; canonicalization is a separate
authorized edit). Detection instrument already live (bin/url-delim-census.py,
build-wired). Recommendation stands: fold into the item-2 edit window only
if the user wants one rewrite; otherwise a later window.

## CHAIN STATUS AT WRITING

  block 0  READY (rehearsal rc0 verified 07:2x, 17/19 drops)
  block 1  READY (command + gates pinned; caveats enumerated)
  block 2  NEEDS TOOL WIRING (SPEC 1 drafted; bin/stable-id-backfill.py absent)
  block 3  READY (commands pinned)
  block 4  READY (4a gated on 2; 4b/4c ready as-is)
  block 5  OPTIONAL (user decision; fold-in recommended only)

One user sitting unblocks blocks 0-4; the only construction left is the
block-2 tool itself.

Untrusted-content note: no web sources fetched this step; all inputs local.
---

## Addendum 2027-01-01 08:5x CET — EXPECT-block staleness note (proposal-decay-census step-2)

Blocks pinned at n=200 ('corpus 200 -> 183') predate the 07:00 UTC build (corpus 209). Live re-run of merge-dryrun.py this tick: 17 drops reproduce, **209 -> 192**. EXECUTION RULE: do not treat the pinned EXPECT strings as literal; re-derive block-1 output at execution time and compare drop COUNT (17) + event identities, not absolute record totals. stable-id-backfill mapping will accordingly be 192-slot at execution.
