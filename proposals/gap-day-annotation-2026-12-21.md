# gap-day-annotation — classified zero-incident day markers (2026-12-21)

Project: gap-day-annotation. Goal: make the hollow gap markers in stats.html's
incidents-per-day chart self-explaining by wiring in the coverage-gap-forensics
classification. Closes backlog #15's residual (markers shipped, reasons unexplained).

## Change

`bin/build-archive.py` `day_svg()` gap branch: each hollow marker now carries

1. an SVG `<title>` hover tooltip with the day + reason,
2. a color-coded `0` label, and
3. a legend line below the chart (only when >=1 gap day exists).

Classification (`gap_class()`, constants documented in source):

| class | rule | color | meaning |
|---|---|---|---|
| pre-archive | day < 2026-12-15 (digest job created 12-15 07:12Z) | #d29922 | structural gap — job never polled this day |
| lag-window | within 2 days of today (median inclusion lag 1d, coverage-inclusion-lag memo) | #8b949e | may still backfill via next-day inclusion |
| quiet | post-job, outside lag window | #484f58 | genuinely quiet |

## Verification

- Unit: gap_class over 12-09/12-12/12-16/12-19/12-20/12-21 vs today=12-21 — all three classes fire correctly.
- Build rc0; live stats.html (200 on :8080) contains tooltips for 12-09, 12-12, 12-13 (all pre-archive — the only gap days in the current window; 12-16..12-20 all carry records via inclusion lag, consistent with coverage-gap-forensics step 1) and the legend line.
- Mirror lab-archive-tools dc2a657 (+ memo commit) pushed, gh-api verified.

## Findings

- F1: the current window has exactly 3 gap days, all structural. The lag-window and quiet classes are dormant until a post-job zero day survives the 2-day window — the classification is future-proofed, not decorative.
- F2: 12-19/12-20 having records confirms the delayed-coverage mechanism from coverage-gap-forensics is still active; a day only becomes 'quiet' after the lag window closes, which is the honest semantics (a zero day is provisional for 2 days).

Tie-ins: coverage-inclusion-lag-2026-12-21.md (lag constants), coverage-gap-forensics (classification source, recorded in state.json), backlog #15 (closed).