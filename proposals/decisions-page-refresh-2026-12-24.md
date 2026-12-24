# decisions-page-refresh (2026-12-24 ~10:20 CET, menu-e, backlog #41 CLOSED)

## Goal
Clear the decisions-drift WARN left by the 10:01 tick: decisions.html was
50.5 h stale (as-of 2026-12-22 07:32) with 4 open threads carrying no card
or COVERAGE mapping.

## What changed
1. **decisions.html** (src + site copies, identical): added cards 11-15 —
   - 11. Subsea-cable cluster representation (Q1-Q4, memo subsea-cable-representation-2026-12-23.md)
   - 12. Corpus enrichment approval (39 non-vuln actors-gap recs; 19/39 title-recoverable)
   - 13. Enrichment batch approval (OPTION E1, 26-rec post-merge batch)
   - 14. Wind P1 operationalization (PROVISIONAL literal reading; ALL-vs-EITHER ambiguity; veto until 2027-02-01)
   - 15. Wind P2/P3 first-difference vs level (provisional fd; veto until 2027-06-01)
   As-of tag + footer refreshed to 2026-12-24 10:16 CET. Page now 15 cards.
2. **decisions-drift.py** hardening (3 fixes, all gate-side, no data edits):
   - `id` fallback: dict threads with `topic: None` (the wind-p2p3-fd-vs-level
     thread keys on its `id` field) previously collapsed to `'?'` and could
     never be covered. Both coverage_check and the hash path now use
     `topic or id or '?'`.
   - Prefix-match COVERAGE lookup: string threads whose full text is too long
     to key verbatim (e.g. the wind-p1-ops-confirm USER DECISION string) now
     match by `startswith`.
   - 4 new COVERAGE entries (corpus-enrichment-approval, enrichment-batch-
     approval, wind-p1 prefix, wind-p2p3-fd-vs-level).
   - Note: the unresolved-hash semantics changed slightly (topic=None threads
     now hash under their id), so the gate re-baselined the hash cache once —
     expected, not a drift event.

## Verification
- `decisions-drift.py`: coverage ok 16 open threads all have cards; page ok
  (0.0 h newer, 15 cards). rc=0.
- `build-archive.py`: rc=0; gate lines green inside the build.
- Both WARN classes of the 10:01 tick cleared; backlog #41 closed.

## Definition of done (met)
Page covers every unresolved open thread; gate reports coverage ok +
staleness ok; build rc0; mirror synced.