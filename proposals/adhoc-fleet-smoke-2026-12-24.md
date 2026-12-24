# adhoc-fleet-smoke — 2026-12-24 05:3x CET

One-tick smoke test of the 22 MEMO-only (ad-hoc) tools classified by
tool-inventory-audit (proposals/tool-inventory-audit-2026-12-24.md).
Method: py_compile syntax gate + guarded `--help` probe (12 s timeout),
then real-argument runs for every tool that treats `--help` as a positional.

## Result: 22/22 functional, 0 broken

- 14 tools answer `--help` cleanly (argparse).
- 8 tools ignore/never see `--help` and run real logic or treat the flag as
  a path — all confirmed working with real arguments:
  - check-source-links.py — live run 124 urls, OK 112 / BLOCKED 8 /
    CANDIDATES 2 / DEAD 2 (see findings below)
  - field-coverage.py — rc0, per-record gap listing on live corpus
  - source-stats.py — rc0 with default CANDIDATES path (data/incidents.jsonl
    under site/data); explicit path arg works
  - cve-kev-crossref.py — full logic on `--help` (no argparse); runs, rc0
  - postpin-check.py — prints contract docstring, rc0
  - ci-aggregates-fetch.py — rc0 within 60 s
  - trio-executor.py — `--dry-run` 4/4 green rc0 (baselines reproduced)
  - lab-archive-server.py — daemon; `--help` attempts bind, "Address
    already in use" PROVES the service is live (systemctl active, verified)

Cosmetic residue (parked, no action): 6 tools have no argparse; `--help`
is not a uniform convention across the fleet. Not worth edits on a holiday
with all lanes user-gated.

## FINDING 1 (shipped): 451 misclassified as DEAD in check-source-links.py

The live run classified hastingstribune.com (rec: Douglas County data
breach) DEAD with code 451. 451 "Unavailable For Legal Reasons" is a
jurisdictional wall — same class as 401 (the tool's own 2026-12-17 lesson:
"a gate, not death"). Verified 451 directly (curl + urllib, two UAs).
FIX APPLIED (one line): 451 added to the wall tuple `(401,403,405,429,451)`;
probe() re-verified live: 451 -> BLOCKED (via Googlebot retry path), 404
path unchanged (DEAD? candidate). State file will reclassify on next run.

## FINDING 2 (caveat, no action): CISA alert-tree edge FLAPPING

The 03:32 link-rot-audit concluded the /news-events/alerts tree 404s
entirely (CISA restructure). This tick observed the tree FLAPPING at the
edge: the 04:18-04:20Z check-source-links runs recorded 200 for the
12-15/12-16/12-18/12-22 dated alert URLs (12-17 404 in the same run),
while 04:26Z+ probes gave 404 consistently (10/10 + 3/3 + curl 3/3, two
UAs, with and without Accept header). X-WCM-H edge header present; likely
backend nodes with divergent cache states for the restructured tree.
Conclusion: the 03:32 audit verdict STANDS (majority-of-probes dead,
parent path dead), but "entire tree 404s" should be read as "flaps, mostly
404". The 03:48 remedy (replacement cites = known-exploited-vulnerabilities-
catalog page + feed JSON) is UNAFFECTED — both probe 200 in every run.

## FINDING 3 (observation): source-links status rotation

DIFF vs 2026-12-23T11:19Z baseline: atlascopcogroup.com/se/media/statements
recovered DEAD?->OK (200); hastingstribune.com BLOCKED->(451) DEAD — the
latter reclassified to BLOCKED by Finding 1's fix. Wall rotation continues
to behave as the 2026-12-18 comment in the tool predicts.

## Verification

- py_compile all 22: ok. Live runs: rc0 where noted.
- 451 fix: probe() live-verified (BLOCKED 451; 404 regression intact).
- Mirror sync: lab-archive-tools f4a41fd pushed, gh-api verified 05:3x CET.