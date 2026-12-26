# falsification-board — 2026-12-26

Project: falsification-board (seeded + step 1+2 SHIPPED this tick, menu-e).
Goal: give the falsification calendar (closed 03:0x with 11/11 watch coverage)
a human-readable face — one page answering "what falsifies when, watched by
whom" — instead of a JSON state file only tools can read.

## Shipped
- bin/falsification-board.py (stdlib): renders state/falsification-calendar.json
  -> site/falsify.html. Dark-theme table matching site conventions: dated
  predictions sorted by deadline (due / entry / status / source memo / check
  command / watching hooks + edge classes), event-driven section, coverage
  summary. Prints a one-line summary (citation-index pattern).
- build-archive.py wiring: non-fatal render call after the ledger-census block
  (ledger-census pattern) + index.html link + sitemap auto-includes the page.
- Verified: manual build rc=0 prints
  "falsification-board: falsify.html -> ... (watch 11/11, live hooks 36)";
  falsify.html renders 11 rows (8 dated + 3 event-driven, KEV-DEC and
  CONSOL-MERGE present); index.html links it; check-internal-links 935 links
  0 broken.

## Why
The calendar chain (falsification-calendar -> registry-watch-completion ->
registry-watch-refinement) produced complete coverage but the artifact stayed
machine-only. An instrument nobody can read is one step from an instrument
nobody remembers exists — the same failure mode the ledger-census memo named
("an instrument without a reader is an unmeasured instrument"), one layer up.

## Falsification hooks (pinned)
- H1 (board-render-staleness): if the calendar JSON schema changes (timeline
  entry field renamed/dropped) and falsify.html still renders all rows after
  the next hourly build, the renderer is silently dropping fields — check
  row content vs calendar JSON, not just row count.
- H2 (registry-flip-propagation): when registry-watch flips an entry status
  (e.g. KEV-DEC resolved 2027-01-01), falsify.html must show the new status
  after the next build; a stale status = the render or the calendar re-run
  skipped. Detectable by diffing falsify.html status cells across builds.

## Next step
Idle-eligible close: project is one-tick complete (DoD: page rendered, wired
into hourly build, verified end-to-end). Future extension candidate (backlog):
cross-link board rows to hook-verdicts verdicts (FIRED/PENDING per hook) once
the verdict table exposes a stable per-hook status field.
## Addendum 2026-12-26 05:1x CET — verdict-link extension (backlog #53 CONSUMED)

- The board now joins state/hook-verdicts.json results[].key (the same
  '<file>:<line>' token the calendar stores in watching_hooks) and renders an
  adjudication chip next to each watched hook: amber PENDING* = awaiting
  falsification, green FIRED* = condition observed (resolved), grey = closed
  non-firing class, red UNADJUDICATED = hook absent from the verdict table
  (drift alarm by design). The board now answers 'watched AND adjudicated'.
- Verified: live run rc=0 printing 'hook verdicts 12/12 adjudicated'; all 18
  rendered chips [PENDING] (12 distinct hooks; some hooks watch 2 entries).
  Branch battery: empty verdicts -> UNADJUDICATED chip, no crash; missing/
  corrupt verdict file -> {} degradation; live join 0 missing keys. Manual
  build rc=0 prints the extended summary line (wiring unchanged, still
  non-fatal).
- H3 (verdict-join-drift): when hook-verdicts.json flips a watched hook's
  status (e.g. PENDING -> FIRED after the 2027-01-01 trio), falsify.html must
  show the new chip after the next build; a stale chip = the board caches
  verdicts or the join key drifted. Any UNADJUDICATED chip = verdict table
  lagged the calendar (inventory/verdict re-run needed).