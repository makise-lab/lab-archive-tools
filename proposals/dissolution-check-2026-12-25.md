# dissolution-check: consumer-side integrity for dissolved projects

Date: 2026-12-25 ~07:0x CET | tick project: dissolution-checklist (menu-e, one-tick)
Origin: backlog item 11 (residual of build-history-restore, 05:33 tick).

## Problem

The 2026-12-22 sweden-vuln-map dissolution (mirror 539a8b9) removed 6 tools.
One of them, bin/build-dashboard.py, was the SOLE WRITER of
state/build-history.jsonl - but bin/build-changelog.py kept rendering from
that file for 3 days with no alarm (the 05:33 tick found the series 68.5h
stale). Dissolution checks were producer-side only: "was the tool removed
cleanly?" Nobody asked: "does anything still READ what the removed tool
wrote, and does anything still WRITE it?"

## Instrument

bin/dissolution-check.py (stdlib, rc 0/1/2 = ok / CONSUMER-ORPHAN / usage):

- `--commit <rev>`: takes the deletion set of a git revision
  (--diff-filter=D), reads each removed .py's pre-image from `<rev>^`,
  extracts every `state|site|data/<name>` path it produced.
- `--deleted f1,f2`: manual removal list.
- `--root PATH`: tree scanned for surviving writers/consumers
  (default ~/lab-archive).

Alarm classes:
- CONSUMER-ORPHAN (rc=1): path referenced by >=1 live CODE file but written
  by NO live file - the 12-22 failure shape.
- OK: writer present. `(weak)` suffix = writer found by the loose heuristic
  (basename + json.dump/.write anywhere, constant-indirected writers like
  enrich-epss.py's CACHE constant); weaker evidence than a strict
  open(...w)-adjacent match.
- ORPHAN-DEAD (informational): no live writer, no live consumer - stale
  artifact left on disk after dissolution.

Documented heuristics/limits:
1. Writer detection is line-proximity + weak fallback; a constant-indirected
   writer is caught only by the weak branch, and an unwired same-named copy
   is excluded via removal-set basenames (root-vs-bin mirror copies).
2. Consumers are CODE files only (.py/.sh): memos and generated pages
   mention paths as historical record, they do not consume data at runtime.
3. Produced-path extraction is regex over removed-tool source; a tool that
   builds paths by concatenation is a blind spot.

## Verification (both branches)

HISTORICAL true positive - tree checked out at 539a8b9 (git archive):
- state/build-history.jsonl -> CONSUMER-ORPHAN, consumers
  build-changelog.py + bin/build-changelog.py. Reproduces the exact failure
  that took 3 days to notice. rc=1.
- site/dashboard.html -> CONSUMER-ORPHAN via mirror-freshness.py.

LIVE run against current ~/lab-archive:
- state/build-history.jsonl -> OK, writer bin/build-archive.py (the 05:33
  restoration is recognized).
- state/epss-cache.json -> OK (weak), writer bin/enrich-epss.py.
- 3 OK / 0 CONSUMER-ORPHAN / 8 ORPHAN-DEAD, rc=0.
- The 8 ORPHAN-DEAD files (vulnmap geojsons/html, dashboard.html,
  shodan-cache.json, watchlist.json, watchlist-last.json, vulnmap-focus.json)
  are stale dissolution residue on disk - cleanup candidate, NOT acted
  (no-delete rule); parked in idea_backlog.

## Definition of done

- Tool shipped, historical true positive + live clean-branch both verified.
- Memo + mirror sync + notebook line + state update. DONE this tick.

## Residual

- ORPHAN-DEAD cleanup (8 files) needs a user-visible batch decision (delete
  vs archive) - parked, not acted.
- Wiring into build as a non-fatal gate: possible but the check is
  dissolution-EVENT-driven (runs when a project dissolves), not a
  per-build invariant; left as manual/cron-on-demand. Parked.

## Addendum (2026-12-25 07:1x CET tick): ORPHAN-DEAD is path-level, not disk-level

The 06:47 verification section above claims "8 stale dissolution-residue files
on disk". Re-examination this tick shows the ORPHAN-DEAD class is a PATH-level
classification (a produced path with no live writer and no live consumer) -
the tool never checked os.path.exists on the residue rows. Disk truth:

- ON DISK (3): state/shodan-cache.json, state/watchlist.json,
  state/watchlist-last.json (mtimes Dec 21-22, untouched since dissolution).
- ALREADY ABSENT (5): site/dashboard.html, site/vulnmap.html,
  site/data/vulnmap.geojson, site/data/vulnmap-shodan.geojson,
  site/data/vulnmap-focus.json - site/data/ mtime is Dec 22 08:58, i.e. the
  site-side residue was removed the same day as the dissolution (539a8b9);
  only the state/ side survived.

Fix shipped this tick: dissolution-check.py now disk-checks every ORPHAN-DEAD
row, appends "[absent from disk]", and splits the verdict line into
"(on-disk N, absent M)". Verified: live 539a8b9 branch prints
"8 ORPHAN-DEAD (on-disk 3, absent 5)" rc=0; --root on an empty tree keeps
rc semantics (only CONSUMER-ORPHAN raises rc=1).

Consequence for backlog #44 (orphan-dead-cleanup): the user batch decision
surface shrinks from 8 files to 3 - all in state/, all small
(shodan-cache 12.3K, watchlist-last 4.3K, watchlist 208B). The no-delete
rule still applies; delete-vs-archive remains a user decision.

Lesson class: path-level vs disk-level conflation - a classifier that reports
"referenced by nobody" was read as "file still sitting there". Same family as
the presence-vs-efficacy distinction (berger memo mapping row 4): the alarm
proved the reference shape, not the physical residue.
