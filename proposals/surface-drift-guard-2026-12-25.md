# surface-drift-guard — 2026-12-25

**Project tag:** surface-drift-guard (multi-tick, menu-e). **Status:** CLOSED this tick (steps 1+2).

## Goal
Guard the src/(canonical) vs site/(deployed) two-surface split of hand-written
pages: alarm when an edit lands on site/ only (silently reverted by the next
hourly `deploy_static()`), and when a hand-written-class page exists on the
deployed surface with no src/ counterpart.

## Origin (failure class, found 2026-12-25 05:0x)
The decisions-page-refresh-redo tick discovered that the 04:17 decisions refresh
landed on the DEPLOYED surface (site/) instead of the canonical src/, so the
05:00 build's `deploy_static()` silently reverted it. `deploy_static()`
(build-archive.py:1768) copies every src/*.html|*.txt into site/, overwriting
unless sizes match exactly — a site-only edit is therefore guaranteed loss on
the next build, with no signal. The 05:05 tick re-applied the edit correctly
(src/ + deploy + served-200 verify), but nothing PREVENTED recurrence.

## Step 1 — tool (SHIPPED)
`bin/surface-drift-check.py` (stdlib only). Classes:

| class | meaning | severity |
|---|---|---|
| DRIFT-SITE-NEWER | site copy differs AND is newer than src → site-only edit pending, next build reverts it | ALARM (rc 1) |
| ORPHAN-SITE-ONLY | top-level site page, not in src/, not build-derived | ALARM (rc 1) |
| STALE-SITE | src newer than site → normal, next build syncs | info |
| MISSING-DEPLOYED | src file not yet in site → next build deploys | info |
| OK | surfaces byte-identical | info |

Hand-written set = src/*.html|*.txt (currently about, camel, decisions,
robots.txt — verified against live src/). Derived allowlist verified against
build-archive.py generated-page writes: index, stats, countries, actors,
timeline, new, changelog, notes, sources (html) + feed/new/reports/sitemap
(xml) + robots.txt. Subtrees detail/, reports/, data/ excluded.

Verification: 5-class synthetic fixture (temp dirs) → 2 alarms rc1, clean
fixture rc0; live run 4/4 OK rc0.

## Step 2 — build wiring (SHIPPED)
Wired into `build-archive.py main()` BEFORE `deploy_static()` — placement is
the design: the gate must see the drift while the site-only edit still exists,
because deploy_static() destroys the evidence. Non-fatal WARN pattern (same
convention as gate-existence/gate-canary): alarm → `surface-drift: WARN ...`
line, build never fails.

Empirical branch verification (live builds):
- WARN branch: throwaway `site/zz-drift-test.html` → build printed WARN with
  ORPHAN-SITE-ONLY finding; file removed; build rc0.
- Clean branch: `surface-drift: 4 findings, 0 alarms`, build rc0.
- Double-prefix cosmetic fixed (tool's own summary line passed through as-is).

## DoD — MET
Tool detects both drift classes on synthetics with correct rc (step 1); live
run clean; build gate wired non-fatal and both branches empirically verified
(step 2); memo + mirror synced + notebook log.

## Falsification hooks
1. A future site-only edit that survives a build UNDETECTED falsifies the
   mtime+hash comparison (e.g. same-second writes) — reopen one tick.
2. If deploy_static() ever gains a delete/reconcile direction (site→src),
   ORPHAN-SITE-ONLY semantics change (orphans would be deleted, not merely
   unmanaged) — re-derive the class table.
3. A new build-derived page missing from DERIVED would raise a false
   ORPHAN-SITE-ONLY alarm; the allowlist must be re-verified when build
   gains/loses generated top-level pages.

## Related
- proposals/decisions-page-refresh-2026-12-24.md (the card refresh this guards)
- gate-coverage-map memo (failure-class→guard matrix; this adds row: site-only
  edit class → surface-drift-check)
- 2026-12-25 05:05 notebook line (origin incident)