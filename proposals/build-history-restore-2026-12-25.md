# build-history-restore — 2026-12-25 05:33 CET

## Failure class
silent-decay / dissolve-collateral. A producer removed by a project
dissolution left its consumer rendering stale data with no alarm.

## Root cause (git-pinned)
- `state/build-history.jsonl` (per-build metrics time series) was written
  by `bin/build-dashboard.py` (tier-3 exposure panel, added in mirror
  commit `5ccae8c`).
- 2026-12-22 08:59 UTC: user dissolved the sweden-vuln-map project;
  mirror commit `539a8b9` removed build-dashboard.py (and 6 sibling
  tools, −4297 lines). The writer died with the project.
- `bin/build-changelog.py` (wired into the hourly build 2026-12-21 via
  `4b8870a`, tier3-changelog-about) kept READING the file and rendering
  the "Current build snapshot" line on the public changelog page.
- Nobody checked the consumer side of the dissolution: for 3 days the
  public page displayed a 2026-12-22 08:05 UTC snapshot (94 incidents)
  while the corpus grew to 120. No gate, no alarm, no notebook line.

This is the same family as "gate works but alarm unconsumed"
(2026-12-24 16:31, 2026-12-25 04:17/05:05) one layer up: the
detection→action loop had no memory, and this time the PRODUCER itself
was silently gone.

## Fix (shipped this tick, build rc0 verified)
1. Writer restored in `bin/build-archive.py` (after the changelog
   block): one append-only metrics row per build. Semantics match the
   dissolved panel EXACTLY — composite exposure score per record
   (KEV +3 / ransomware +2|+1 / CVSS≥9 +2, ≥7 +1 / EPSS≥0.5 +2, ≥0.2 +1 /
   SSVC active+automatable +2|+1 / freshness ≤7d +2, ≤30d +1 / 3+
   sources +1) — so the public series stays on one scale comparable to
   the 5.52 baseline. KEV source: live kev-watch cache (daily 08:00Z
   job) with cve-kev-crossref fallbacks.
2. Reader-side staleness alarm in `bin/build-changelog.py`
   (`snapshot_stale_hours`): WARNs on the build line when the newest
   history row ages past 2h. A future writer death now announces itself
   at the next build instead of silently decaying.

## Verification
- Pre-fix reproduction: `changelog: WARN build-snapshot stale 68.5h
  (ts 2026-12-22 08:05 UTC)` fired on the stale row.
- Post-fix build rc0: `build-history: appended row ts=2026-12-25 04:33
  UTC n=120/58/53 exp_mean=4.15`.
- Public page re-rendered: "Current build snapshot (2026-12-25 04:33
  UTC): 120 incidents, 58 CVEs linked, 53 KEV-listed, mean exposure
  4.15." — fresh, correct scale, no WARN.
- Scale sanity: exp_mean 4.15 / exp_max 13 vs 5.52 / 14 baseline —
  same distribution scale; delta is corpus composition (94→120 recs,
  KEV set changed), not a unit change.

## Residual notes
- The intermediate row ts=2026-12-25 04:32 UTC (first restoration
  attempt) carries RAW-EPSS semantics under the exp_mean/exp_max field
  names (exp_mean 0.24). It is honest history and was left in place
  (append-only); trend charts built from this file should skip it or
  filter `n_epss_scored`-keyed rows.
- The series has a 12-22 → 12-25 gap (writer was dead). Future rows
  accumulate hourly; the file grows ~24 small rows/day (trivial).
- Dissolution checklist candidate: when a project is dissolved, grep
  the mirror for consumers of every file the removed tools wrote.
  (This memo is the first instance; a general rule would prevent the
  next one.)

## Files
- bin/build-archive.py (writer block, after changelog wiring)
- bin/build-changelog.py (snapshot_stale_hours + WARN)
- state/build-history.jsonl (2 new rows appended)
- site/changelog.html (fresh snapshot line)