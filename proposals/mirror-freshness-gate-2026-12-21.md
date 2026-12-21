# mirror-freshness-gate — 2026-12-21 ~12:55 CET tick

**Goal:** make the lab-archive-tools mirror-sync process (user directive
2026-12-21: sync after each milestone; it sat 4 days stale before) observable
at every hourly build, so staleness cannot recur silently.

## Instrument

`bin/mirror-freshness.py` (stdlib only, read-only):

1. byte-diffs live `bin/*.py` + `proposals/*.md` against the mirror copies
   → MISSING-IN-MIRROR / DRIFTED / ORPHAN-IN-MIRROR classes;
2. unpushed commits in the mirror (`@{u}..HEAD`) → UNPUSHED;
3. last-commit age vs `--stale-hours` (default 96h) → STALE.

`data/` excluded by design: `aggregates.jsonl` regenerates every build, so
transient mirror drift there is expected, not a defect. Exit 0 = clean,
1 = any finding. `--json` for machine consumption.

## Build integration

Wired into `build-archive.py` as a non-fatal informational line (same
pattern as citation-format / prediction-registry / source-concentration):
prints `mirror-freshness: <summary>` on clean, `mirror-freshness: WARN
<summary>` on drift. Never fails the build. Verified: full build rc0 with
the line printing `94 matched (bin 36/36, proposals 58/58), 0 unpushed`.

## First-run result (validation)

The gate caught real drift within 15 minutes of its occurrence:
`build-vulnmap.py` DRIFTED (the 12:43 OSM-only simplification had been
pushed to the sweden-vuln-map repo but not to the lab-archive-tools mirror)
plus the instrument's own first self-copy. Resolution: mirror synced,
commit 47e7052 pushed and verified via `gh api .../commits?per_page=1`;
post-sync run clean 94/94, rc0.

## Tie-in

This is the interfaces-without-enforcement pattern applied to the mirror
process itself: the directive was an interface (a standing rule) without
enforcement (no observable state). The gate converts it into an
hourly-measured signal. Future option (parked): auto-copy drifted files
on alarm instead of warn-only — deliberately NOT done, because the
directive's semantics are milestone-sync, not per-edit-sync; warn-only
keeps human judgment in the loop.

**Status: CLOSED — DoD met same tick** (instrument + build line rc0 +
memo + mirror synced 47e7052 verified).