# notebook-append-journal (2026-12-25)

**Goal:** close the writer-side provenance gap left by the 13:01 literal-esc-concat
recurrence: notebook appends had no tool-mediated journal like state-write-journal,
so the concat-ROSE read gate could detect a bypass one tick late but could not say
WHO/WHAT wrote. Backlog #47.

**Design (mirrors state-write-journal / state-lint BYPASS-SUSPECTED, 2026-12-25 08:32 class):**
- `notebook-append.py` appends `{ts, epoch, role, category, path}` to
  `notebook-append-journal.jsonl` next to the notebook after every successful
  tool-mediated append (non-fatal on failure; dry-run and selftest exempt).
- `notebook-lint.py` gains `bypass_findings()`: if a journal exists and the
  notebook mtime exceeds the last journal entry FOR THAT PATH (+5s tolerance),
  emit BYPASS-SUSPECTED (rc 3). Journal absent = silent baseline (no false
  alarm pre-instrumentation). Path-filtered because `--file` scratch runs share
  journal naming across directories. `--state-dir` (fixture/canary isolation)
  skips the check so drills cannot fire it spuriously.
- BYPASS-SUSPECTED is orthogonal to the ROSE baseline: it does not advance or
  hold the count baseline, and it does not fire ROSE by itself.

**Verification (scratch-first, 8/8 branches):** B1 journal created w/ path+epoch+role;
B2 clean after tool append; B3 fires on raw write past tolerance; B3b --state-dir
skip; B4 re-append clears; B5 journal absent = silent; B6 corrupt journal line
tolerated; B7' path filter picks the MATCHING entry despite a newer foreign-path
entry. Live selftests pass (notebook-append 23/23; live lint state-dir isolated).

**Falsification hooks (pinned):**
1. A bypass append that is later content-repaired leaves a journal gap at the
   repair timestamp (detector fires between bypass and next tool append) -
   expected, that is the signal.
2. If a purely tool-mediated pipeline (append -> lint) ever fires BYPASS-SUSPECTED,
   the tolerance/epoch logic is wrong.
3. Repair-tool writes (patch/write_file) will fire the detector until the next
   tool append - known-and-accepted (repairs ARE out-of-band writes); if this
   becomes noisy, add a repair-journal instead of widening tolerance.

**Mirror:** lab-archive-tools sync (bin/notebook-append.py, bin/notebook-lint.py,
this memo).
