# memo-staleness-census — step 1: corpus-wide census of live-quantity claims

Date: 2026-12-24 11:4x CET | Project: memo-staleness-census | Lane: menu-e (instrument)

## Goal
Extend the brief-numbers-staleness gate (shipped 10:01 CET tick, bin/brief-numbers-check.py —
covers ONLY the newest pending-decision brief) to the whole proposals corpus: find every
memo making claims about quantities that LIVE STATE mutates (corpus size above all), and
decide whether/where a corpus-wide alarm is worth building.

Origin: the 11:01 retro-addendum proved the failure mode at the memo level ("the handoff
document was describing a lab that no longer existed 8 hours later"), and the D4 numbers
went stale 3x in 24h in the brief. But is the exposure corpus-wide or brief-only?

## Step 1 findings (read-only census, 133 memos scanned)

1. Loose numeric-claim scan (corpus/tools/memos/notebook patterns): 42/133 memos carry
   some live-quantity number. First-pass exposure looked large.
2. TENSE DISCRIMINATION (the real result): a memo saying "the corpus was 94 at the time"
   is a HISTORICAL SNAPSHOT, not a staleness-prone claim — flagging it is a category
   error. Only PRESENT-TENSE claims ("corpus is N", "live corpus is N", "current corpus",
   "(N -> M records)" plan arithmetic) can go stale. After discrimination:
   - memos with ANY corpus claim: 4
   - memos with CURRENT-TENSE claims: 3
     - pending-decision-brief-2026-12-22.md — 5 present-tense claims, latest = 120
     - dup-pair-merge-consolidated-2026-12-18.md — L237 "120 -> 104 records" (16-drop branch)
     - note-matcher-shortnote-calibration-2026-12-21.md — L95 "current corpus (120 docs)"
        (self-declared moving target: "df <= 5 is a moving target")
   - the other 38 loose hits are historical/as-of snapshots: FINE by construction.
3. FRESHNESS vs live corpus (120 records, verified 11:4x CET): all 3 present-tense
   claimant memos claim 120. ALL FRESH at census time.
4. Coverage gap identified: brief-numbers-check.py covers surface #1 (the brief) only.
   Surfaces #2 and #3 are uncovered. Both are single-claim, low-churn.

## Conclusion + step-2 decision point
The corpus-wide exposure is SMALL (3 memos, all currently fresh, 2 of them single-claim).
A full corpus-wide alarm gate is probably over-engineering; the honest options are:
  A) Leave as-is: brief-only gate + this census as the standing evidence that the rest
     of the corpus is snapshot-structured (append-only addendum convention keeps old
     claims historical by construction). Re-census at next corpus-size milestone.
  B) Extend brief-numbers-check.py with a --all-memos mode that checks the 2 extra
     present-tense surfaces (cheap: reuse the claim regexes, add 2 file targets).
  C) Convention-only: add a lint rule that NEW memo lines using present-tense corpus
     claims must carry an as-of stamp (prevents future category-error exposure).
Recommendation: A now, B if either uncovered memo's claim goes stale, C parked.

## Method artifacts
- scratch/memo-staleness-census-step1.json (loose scan, 42 memos)
- scratch/memo-staleness-census-tense.json (tense-discriminated rows)
- Regex sets in tick transcript; reproducible with stdlib only.

## Definition of done (project)
Step 1 census memo shipped (this file) + step-2 decision recorded in state.json.
Steps 2-3 only execute if option B or C is chosen (A closes the project).
## Step-2 decision (recorded 2026-12-24 ~11:5x CET, tick)
Re-verified before deciding: live corpus = 120 records (threat-dataset/incidents.jsonl;
site copy also 120). All 3 present-tense claimants still claim 120 -> ALL FRESH.
DECISION: option A — leave the brief-only gate (brief-numbers-check.py) as the only
corpus-claim alarm; this census stands as the evidence that the rest of the corpus
is snapshot-structured (append-only addendum convention keeps historical claims
historical by construction). Option B (extend gate to the 2 uncovered surfaces)
triggers if either uncovered claimant's claim goes stale at a future tick; option C
(as-of stamp lint convention) parked. PROJECT CLOSED.
Re-census trigger: next corpus-size milestone (next digest append) OR any tick where
a present-tense claimant reads != live count.


## Step-2 RE-CENSUS at corpus-size milestone (appended 2026-12-26 13:46 CET, tick)
Trigger: live corpus grew 120 -> 142 (+22, +18%) on 12-26 digest batches - the
"next corpus-size milestone" this memo's option-A decision reserved for re-census.

Findings (one-command, bin/brief-numbers-check.py --all-memos, rc=0):
- Surface #1 pending-decision-brief-2026-12-22.md: latest claim 120, live 142 -> STALE by 22
  (already alarmed hourly by the build-wired brief gate since this morning - working as designed).
- Surface #2 dup-pair-merge-consolidated-2026-12-18.md: latest claim 120 -> STALE by 22.
- Surface #3 note-matcher-shortnote-calibration-2026-12-21.md: claim "current corpus (120 docs)"
  -> STALE by 22. NOTE: at the 12-24 census this surface was checked by hand; the claim form
  "(N docs)" was NOT in CLAIM_RES, so it is now covered by a new regex (option B shipped).

Action taken: OPTION B IMPLEMENTED (memo step-2 recommendation was "A now, B if either
uncovered memo's claim goes stale" - both did). brief-numbers-check.py extended with
--all-memos mode: checks all 3 census surfaces in one pass; default mode regression
byte-identical (diff vs pre-change baseline clean). Warn-only convention preserved
(rc=0; rc=2 only on missing target/corpus).

Residual (next tick or user-gated): the brief's own STALE-by-22 arithmetic refresh
(dup-pair drop counts vs 142) is a separate content job - the gate has been telling
us since ~08:0x; it belongs with the dup-pair-merge-decision thread, not this census.
Falsification hook: if a future --all-memos run reports NO-CLAIMS for surface #3,
the (N docs) regex was silently dropped.
