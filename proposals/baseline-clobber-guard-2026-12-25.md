# baseline-clobber-guard (2026-12-25 14:2x CET tick, backlog #49)

## Goal
Make the --state-dir pitfall structurally impossible: a fixture notebook
scanned without --state-dir must not compare against, or overwrite, the
LIVE baseline.

## Failure class (2 occurrences)
1. 2026-12-24: gate-canary notebook-lint drill wrote fixture counts into
   the shared baseline (fixed via --state-dir in gate-canary; ADOPTION fix).
2. 2026-12-25 12:31:43Z: an ad-hoc fixture run zeroed the live baseline ->
   tool-smoke FAIL at the 13:00 build (adjudicated 14:04 tick).
--state-dir adoption is voluntary (same adoption-bypass class as
state-write-journal); the enforcement must live at the write site.

## Guard (two layers, notebook-lint.py main())
- Write-site: `fixture_clobber = (nb != NOTEBOOK) and (no --state-dir) and
  (no --allow-fixture-baseline)` -> verdict 'guard': delta comparison AND
  baseline write both refused; WARN line `baseline-clobber-guard ... REFUSED`
  (ledger-classifiable via the build gate's label parser); rc stays 0
  (advisory, non-fatal convention).
- Read-side provenance: baseline files now carry a `notebook` stamp; a
  baseline stamped with a different path is not comparable (prev ignored ->
  first-run semantics; next write re-pins, self-healing). Missing stamp =
  legacy baseline, assumed live (backward compatible).
- Escape hatch: --allow-fixture-baseline (explicit operator intent; the
  stamp keeps subsequent live runs self-healing).

## Verification (scratch 19-branch battery, 17/19 + 2 test-script artifacts)
- guard fires on fixture w/o state-dir; live baseline byte-identical after
- isolated --state-dir write stamped; live run stamps live path
- legacy no-stamp baseline still comparable; override writes + self-heals
- fixture --reset-baseline refused; live --reset-baseline works
- alarm-relevant keys (other/concat/role-drift) exact vs pre-guard baseline
- selftest 23/23; tool-smoke notebook-lint rc0; live verdict OK

## Falsification hooks
- A future live-baseline ROSE with cause 'fixture contamination' falsifies
  the write-site layer (the stamp should have blocked comparison first).
- A caller broken by verdict 'guard' (expects a baseline write from a
  fixture scan) falsifies the non-fatal design choice.
- The stamp compare uses Path.resolve(); a symlinked notebook path that
  resolves differently across invocations would false-positive the
  provenance check (none observed in the live tree).

## DoD
MET one-tick: guard live, 2-layer, verified, selftest+smoke green, memo +
mirror synced. Backlog #49 consumed.
