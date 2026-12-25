# orphan-state-cleanup: decision brief for the 3 orphaned state files

Date: 2026-12-25 ~12:5x CET | tick project: orphan-state-cleanup (menu-e, multi-tick, step 1)
Origin: backlog #44 (orphan-dead-cleanup, 2026-12-25 07:0x, PARKED pending user
batch decision under the no-delete rule). This memo is the decision surface:
one user reply executes the whole batch.

## Background

The 2026-12-22 sweden-vuln-map dissolution (mirror 539a8b9) removed 6 tools.
bin/dissolution-check.py (shipped 2026-12-25 06:47) finds 8 ORPHAN-DEAD
artifact paths from that removal set; the 07:03 tick's disk-split corrected
the count: 5 were already removed from disk 12-22 08:58, leaving 3 state/
files. Authoritative live verdict (re-run this tick, rc 0):

    3 OK / 0 CONSUMER-ORPHAN / 8 ORPHAN-DEAD (on-disk 3, absent 5)

ORPHAN-DEAD is the informational class: no live writer AND no live consumer.
The files are harmless — they break nothing — but the lab's no-delete rule
makes the disposition of persistent files a user decision, which is why this
lane sat parked. This brief quantifies it so the decision is one reply.

## Per-file inventory (verified 2026-12-25 12:5x CET)

1. state/shodan-cache.json — 12,306 B, mtime 2026-12-21 15:08 UTC.
   - Writer: the vulnmap/shodan survey tool (sweden-vuln-map family, removed
     in the 12-22 dissolution).
   - Content: 25 product keys (tomcat, apache, iis, windows, grafana,
     nextjs, cisco-asa, zyxel, ...), each {ts, data:{total, cities[]}} —
     a Sweden internet-exposure snapshot as of 12-21.
   - Consumers: none in live bin/ (dissolution-check scan); the only
     surviving mentions are historical memos.
   - Value: the ONLY persisted record of the 12-21 shodan survey; the tool
     that consumed it is gone. Irreplaceable without re-surveying.

2. state/watchlist.json — 208 B, mtime 2026-12-21 12:57 UTC.
   - Writer: the dashboard tier-3 watchlist-notify family (12-21 project,
     tool removed at dissolution).
   - Content: 3 watch items, shape {name, f, c, q} (e.g. 'IKEA
     (supply-chain watch)').
   - Consumers: none in live code.

3. state/watchlist-last.json — 4,341 B, mtime 2026-12-22 08:05 UTC.
   - Writer: same family (dedup state: per-watch {ids[], updated}).
   - Content: last-seen incident ids per watch (version 1).
   - Consumers: none in live code.

Total footprint: 16.9 KB. Disk pressure: none (root at 12%).

## Options (one reply decides the batch)

- R1 ARCHIVE (recommended): move all 3 files to state/orphaned-archive/
  with a one-line README. Respects the no-delete rule (rename, not rm),
  reversible, clears the live state directory; next dissolution-check run
  marks them '[absent from disk]' and the ORPHAN-DEAD rows retire.
- R2 DELETE: explicit one-off exception to the no-delete rule. Simplest;
  loses the 12-21 shodan snapshot permanently.
- R3 KEEP (status quo): zero risk — the files are benign (rc0
  informational class); the only cost is future confusion ("does a writer
  exist?") that dissolution-check will keep re-surfacing.

Recommendation: R1. The shodan snapshot is the only irreplaceable artifact;
the two watchlist files are pure tool-state with no analytic value, but R1
preserves all three uniformly — no per-file split needed at 16.9 KB.

## Falsification hooks

1. If any future tick/build finds a LIVE consumer of any of the 3 files,
   the consumer scan above is falsified and the decision must be revisited
   (the files are then load-bearing, not orphaned).
2. If R1 executes and the next dissolution-check run still lists the 3
   files as on-disk ORPHAN-DEAD, the move was incomplete.

## Plan / DoD

- Step 1 (this tick): brief shipped (this memo) + open thread
  orphan-state-cleanup-decision + backlog #44 consumption stamped.
- Step 2 (post user reply): execute the chosen batch (R1 move with README /
  R2 delete / R3 close), re-run dissolution-check.py, record outcome,
  close project.
- DoD: brief delivered + decision recorded in open_threads; execution only
  on approval.
