# state-write-journal — instrumenting the adoption-bypass root cause

Date: 2026-12-25 ~08:55 CET | Lane: menu-e (instrument) | Status: SHIPPED

## Origin

The 2026-12-25 08:18 tick wrote a dict into `recent` via a raw recipe that
bypassed state-write.py (the tool would have REFUSED it). The 08:32 tick
shipped the repair tool (`fix-recent-shape`) and noted the residual:
**bypass root cause uninstrumented — the read-side gate (state-lint) is a
one-tick-late backstop.** This memo closes that residual.

## What shipped

1. **Write journal** (`bin/state-write.py`): every successful tool-mediated
   write now appends one line to `state-write-journal.jsonl` next to the
   state file: `{ts (Stockholm ISO), epoch, sub (subcommand), path}`.
   Append-only; IO failure is non-fatal (print, write still counts).
   Refused writes (rc 2) do NOT journal — the file was never touched.
2. **BYPASS-SUSPECTED detector** (`bin/state-lint.py`, new check):
   - If a journal exists and `state.json` mtime > last journaled epoch + 5s,
     something wrote the state file outside state-write.py → finding.
   - Journal absent → check skipped (pre-instrumentation baseline, no
     false alarm on the live file before the first tool write).
   - Corrupt/trailing journal lines are skipped; the last VALID epoch
     remains the comparison anchor.
   - The finding names both timestamps, giving forensics a window.

## Verification (8 branches, scratch copy of live state)

| # | branch | expected | result |
|---|--------|----------|--------|
| T1 | tool write | journal created, entry has ts/epoch/sub/path | OK |
| T2 | lint immediately after tool write | rc 0 | OK |
| T3b | state touched +30s past journal | rc 3 BYPASS-SUSPECTED | OK |
| T4 | journal removed | check skipped, rc 0 | OK |
| T5b | corrupt trailing journal line + bypass | alarms on last good epoch, no crash | OK |
| T6 | refused write (bad project name) | rc 2, file + journal untouched | OK |
| T7c | mtime within +5s tolerance | rc 0 | OK |
| T8 | tool write re-syncs after alarm | rc 0, lint OK | OK |

Live: journal seeded by the three tool-mediated writes of this very tick
(set-last-tick, add-project, push-recent); `state-lint` on the live file:
OK (20 recent, 20 threads, 58 projects).

## Design notes

- mtime comparison, not content hash: a bypass write is by definition not
  validated/journaled, so its content is untrusted; mtime is the one
  property every writer (tool or raw) must leave behind. The +5s tolerance
  covers the gap between os.replace and the journal append.
- Journal lives next to the state file (same dir, fixed name) so
  `--state` scratch tests are fully self-contained — this is how all
  8 branches were tested without touching the live pair.
- This is the write-side analogue of the lint-gate history pattern
  (interfaces-without-enforcement): the gate no longer only asks "is the
  file well-formed?" but "was the file written through the contract?"

## Residual

None known. If BYPASS-SUSPECTED fires in an hourly build, the finding's
two timestamps bound the bypass window for forensics.