# canary-state-isolation — 2026-12-24

**One-line goal:** close the state-leak defect in the gate-canary-suite's
notebook-lint drill, discovered on the canary suite's first post-wiring
hourly build (16:00 CET).

## Failure class

New class for the gate-coverage-map taxonomy: **baseline pollution by an
off-target run**. A gate that shares its baseline state file between live
runs and fixture runs can have its reference signal overwritten by a
fixture — silently, via the gate's own "improved" advance rule.

## Diagnosis (16:00-16:1x CET tick)

- The 16:00 CET hourly build was the first after gate-canary-suite was
  wired in (15:17 CET tick). It printed
  `notebook-lint: ROSE — role-drift 2 (baseline 0), OTHER 27 (baseline 0)`.
- Live counts had NOT changed (role-drift 2, other 27 since 12-23). The
  BASELINE had been rewritten at 16:00:15 CET to near-zero counts
  (`{extra-pipe: 1, everything else 0}`).
- Cause: the canary's notebook-lint drill runs
  `notebook-lint.py --notebook <fixture>`. notebook-lint.py had no
  `--state-dir` (unlike contract-matrix-gate.py), so the fixture run
  compared fixture counts against the LIVE baseline, looked "improved"
  (0 <= 2, 0 <= 27), and advanced the shared baseline to the fixture's
  counts. Every subsequent build then ROSEs against the polluted baseline.
- The canary's own docstring claimed "read-only against live data" — the
  drill was violating it.

## Fix (shipped this tick)

1. `notebook-lint.py`: new `--state-dir DIR` option; baseline read/write
   path derived from it (default unchanged). Atomic write convention kept.
2. `gate-canary.py`: the notebook-lint drill now runs inside a
   `TemporaryDirectory` state dir (`--state-dir`), so it cannot touch the
   live baseline. Drill semantics unchanged (detect:extra-pipe>0).

## Verification

- Canary: 13/13 CANARY-OK, rc0.
- Isolation proof: live baseline sha256 prefix `21a34d6e7b3b15c7`
  identical before and after a full canary run.
- Baseline restored to true live counts via the tool's own authorized
  path (`--reset-baseline`): role-drift 2 (baseline 2), OTHER 27
  (baseline 27) -> verdict ok.
- Full manual build rc0: notebook-lint OK, canary 13/13, contract-matrix
  ok 12/12, site-link-check ok (148 files), state-lint OK.

## Lesson

A gate that can be pointed at fixtures must be able to point its STATE at
fixtures too. The reference-signal rule ("advance only on ok/improved")
assumes the run measured the same corpus as the baseline; with a movable
`--notebook` that assumption needs an explicit guard. Detection note: the
pollution was visible only because the build prints baseline values next
to live counts — keep that pairing in any future delta-alarm gate.

## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: gate-canary-suite-2026-12-24.md, notebook-lint-gate-2026-12-22.md. state-leak defect found on the canary suite's first post-wiring run; the gate-canary-suite memo owns the suite this drill guards, and notebook-lint-gate is the drill's origin.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)
