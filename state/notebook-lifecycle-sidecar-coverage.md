# notebook-lifecycle-sidecar — step-1 coverage report
Date: 2026-12-30 11:0x CET | extractor v2 (hardened)

## Result: COVERAGE 6/6 rc0
All 6 known closed projects extracted as `closed` events from lab-notebook.md:
ledger-2mb-prebuild, title-axis-census, tick-activity-archaeology,
readout-cessation-synthesis, corpus-trend-instrument, hook-anchor-check.

## Gaps fixed vs 10:4x prototype (v1 -> v2)
1. step-N tokens leaking as project names (40x 'step1') -> NOISE filter
   (step/v/h/memo/rc/f prefixes) before PROJ_RE match; no-project events: 0.
2. combined 'SHIPPED+CLOSED' forms missed -> closed detection is now any
   \bclosed\b match in the what-field (covers PROJECT CLOSED, SHIPPED+CLOSED,
   'CLOSED (DoD MET)', 'CLOSED same tick', 'CLOSED:').
3. closeout phrasing variants -> same rule; plus LINE_RE hardened for
   approximate-minute stamps ('14:5x CET'), legacy '- ' prefixes, and UTC lines.

## Known residual limitations (documented, not blocking)
- 17 legacy-format tick lines unparsed (early 12-15/12-16 RFC-style dates,
  missing year/timezone); all post-12-16 standard-format lines parse.
- Same-tick seeded+closed projects emit `closed` only (no SEEDED token in
  the line) — e.g. hook-anchor-check; pairing must tolerate seed-missing.
- 427 total unparsed lines are mostly non-tick notebook content (headers,
  prose), out of scope for lifecycle events.

## Corpus stats (v2)
lines=1314 (non-blank) events=1215: seeded 224 / stepN 660 / closed 331.
Extractor at scratch/lifecycle_extract.py (promote to bin/ at step-2).
Next: step-2 pairing (seeded<->closed by project, duration stats) + query modes.

## Step-2 addendum (2026-12-30 11:2x CET)
Promoted to bin/notebook-lifecycle.py: --extract (sidecar state/notebook-lifecycle.jsonl),
--open, --closed-since DATE, --duration-stats, --coverage, --json.
Sidecar live: 1220 events (225 seeded / 332 closed / 663 stepN), 0 no-project.
Pairing: 84 projects paired; durations median 0d min 0 max 5.
Dogfood: 3 known pairs verified (ledger-2mb-prebuild 2d, title-axis-census 0d,
tick-activity-archaeology 0d — match notebook timestamps); error paths rc2
(missing sidecar, bad-JSON line, bad date arg); coverage 6/6 rc0 re-run green.
