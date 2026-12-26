# ledger-census-build-wiring (2026-12-26)

One-line goal: give state/alarm-ledger.jsonl a continuous reader so the
ledger instrument is measured, not just present.

## Context

- alarm-ledger-instrument (12-25): machine twin of gate alarms, appended
  hourly by build-archive.py.
- ledger-yield-census (12-26 03:16): first reader, manual only. The memo
  named the gap: "an instrument without a reader is an unmeasured instrument".
- ledger-census-v2 (12-26 03:31): --v2 delta-constancy classifier; H2
  confirmed; v2 counts are the authoritative class boundary.

## Change

1. bin/alarm-ledger-census.py: new --summary flag prints ONE line with
   v2 class counts (TRANSIENT/FROZEN/NOVEL) + corpus size; rc=0; all
   existing output modes unchanged (regression-checked).
2. bin/build-archive.py: ledger-census informational line after the
   citation-index line (citation-index pattern): subprocess --summary,
   30 s timeout, prints stdout, WARN on rc!=0 or exception. Non-fatal.

## Verification

- --summary live: "ledger-census: 21 builds, 747 rows, 83 non-OK |
  v2: TRANSIENT=15 FROZEN=65 NOVEL=3" rc=0; --v2 output unchanged.
- Manual build rc=0 prints the line: "ledger-census: 22 builds, 759
  rows, 86 non-OK | v2: TRANSIENT=15 FROZEN=68 NOVEL=3" (ledger grew
  during the build itself - expected, informational).

## Falsification hooks

- H1: a future build whose output lacks the ledger-census line (silence
  falsifies the wiring - same semantics as the tool-smoke wiring hook).
- H2: the --summary line's non-OK count diverging from a direct
  grep -c of non-OK ledger rows falsifies the summary counter.

## DoD

- Build prints the line every hour (verified once manually; hourly
  timer is the standing proof). DONE when next scheduled build log
  contains it.

## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: alarm-ledger-instrument-2026-12-25.md, alarm-ledger-census-2026-12-26.md. gives state/alarm-ledger.jsonl its continuous reader; alarm-ledger-instrument owns the ledger, alarm-ledger-census the counting convention this wiring reports.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)
