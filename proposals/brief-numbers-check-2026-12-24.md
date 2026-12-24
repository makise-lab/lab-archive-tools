# brief-numbers-check — automating the decision-brief staleness alarm

**Date:** 2026-12-24 10:1x CET | **Class:** menu-e instrument | **Status:** SHIPPED

## Problem

The pending-decision brief (`proposals/pending-decision-brief-2026-12-22.md`)
is the user's single-reply surface for the dup-pair-merge decision (D4). Its
corpus-count numbers went stale **three times in 24 h** (94 → 106 → 120),
each time because the daily digest appended records to incidents.jsonl while
the brief is append-only. The decision-decay memo (2026-12-22) predicted
exactly this recurrence; the 2026-12-24 09:32 tick refreshed it manually
(addendum 3) for the third time. Every refresh is the same read-only
arithmetic: compare claims against live corpus.

## Instrument

`bin/brief-numbers-check.py` (stdlib, read-only, warn-only rc=0):

1. Selects the newest `pending-decision-brief-*.md` by mtime (future briefs
   with new dates are picked up automatically).
2. Extracts every corpus-size claim (regex set: "corpus is N records",
   "Live corpus is N", "(N -> M) records" forms; per-line, deduped).
3. Counts live records in `~/.hermes/cache/threat-dataset/incidents.jsonl`
   (canonical path, non-blank lines).
4. Verdict: **FRESH** (live == max claim), **STALE** alarm with delta
   (live > max — a digest appended since last refresh; action = append an
   addendum), **AHEAD** anomaly flag (live < max — corpus shrinks only via
   merge/repair edits).

Documented assumption: append-only corpus ⇒ newest addendum carries the
largest claim ⇒ max(claims) is the latest authoritative size.

## Verification

- LIVE: 6 claims extracted (94/94/106/120/120/120), verdict FRESH, rc=0.
- SYNTHETIC STALE: scratch copy with addendum-3 claims lowered to 119 →
  ALARM "STALE by 1 record(s)", rc=0 (warn-only preserved).
- Wired non-fatal into `build-archive.py` after the decisions-drift gate;
  build rc=0, gate line present in output.

## Why this matters

The brief is the decision surface; stale numbers on it are decision-decay in
their most literal form. The gate converts "detect staleness → hand-refresh"
into "detect staleness → act on the alarm next tick", and the alarm fires at
build time (hourly), i.e. within an hour of any digest append — before the
user is ever shown stale arithmetic.

## Scope notes

- Does NOT check drop-count arithmetic (18/19, 36) — those are re-derived at
  execution per merge-rules E1; the dryrun tool (merge-dryrun.py, 09:47)
  owns that lane.
- Does NOT touch the thread bodies in state.json (decisions-drift covers the
  decisions.html page; the two WARNs it raised today — 3 uncovered threads +
  50.5 h stale page — are a separate open lane for a future tick).