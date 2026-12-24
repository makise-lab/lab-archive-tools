# Link-rot audit of lab-archive memos — 2026-12-24 03:3x CET

Backlog item `link-rot-audit`: audit lab-archive memos for dead primary-source URLs
(site migrations: msb.se, pts.se, regeringen.se), replace/anchor with durable cites.

## Scope + method
- Sources scanned: all 117 proposals/*.md + lab-notebook.md (read-only).
- 20 distinct URL strings; 5 excluded as non-targets (localhost/Lab-internal/placeholder
  templates: `127.0.0.1:8080`, `10.20.0.10:8080` x3, bare `https://`, `…`/`YYYY-MM-DD`
  template fragments in ncsc.se + pts.se + api.energy-charts.info cites).
- 10 real external URLs probed GET w/ browser UA, 25-35 s timeout, 2026-12-24 ~03:35 CET.
- Classification per standing convention: 401/403 = BLOCKED (bot wall), not DEAD
  (rec-26 lesson, 2026-12-17); 404 = DEAD candidate requiring second-source check.

## Results

### ALIVE (8/10) — no action
| URL | status |
|---|---|
| rib.msb.se/filer/pdf/27066.pdf | 200 application/pdf |
| rib.msb.se/filer/pdf/28775.pdf | 200 application/pdf |
| rib.msb.se/filer/pdf/28776.pdf | 200 application/pdf |
| rib.msb.se/filer/pdf/29514.pdf | 200 application/pdf |
| ei.se/download/.../Leveranssäkerhet-i-Sveriges-elnät-2025-Ei-R2026-15.pdf | 200 application/pdf |
| ei.se/download/18.3f4d315019a0f5489b07296/ | 200 |
| www.svk.se/.../arsredovisning-2025-affarsverket-svenska-kraftnat.pdf | 200 application/pdf |
| www.cisa.gov/known-exploited-vulnerabilities-catalog | 200 text/html |

Notable: the feared msb.se->mcf.se migration did NOT orphan rib.msb.se — all four
MSB report PDFs serve 200 with correct content-type.

### FINDING 1 — CISA KEV-alert URL is DEAD, zero archive copies
- URL: `https://www.cisa.gov/news-events/alerts/2026-12-16/cisa-adds-22-known-exploited-vulnerabilities-catalog`
  (recorded in source-link-check-2026-12-17.md:18; originates from the 12-16 digest).
- Live: 404. The ENTIRE `/news-events/alerts` tree now 404s (both the dated path and
  the index) — CISA restructured the news section, this is not a per-link artifact.
- Wayback: `archived_snapshots: {}` AND CDX over `news-events/alerts/2026-12-16*`
  returns zero rows — never archived. No recovery path via archive.org.
- Durable replacement (recommended): `https://www.cisa.gov/known-exploited-vulnerabilities-catalog`
  (200 verified) — the KEV catalog page is the canonical standing source for the same
  22-CVE addition; the dated alert was a announcement wrapper around it.
- Cross-ref: the 12-17 rec-26 false-positive correction was a DIFFERENT cisa.gov URL
  (the vulnerabilities-catalog slug); this alert URL was not covered by that audit.

### FINDING 2 — msb.se exercise page: live redirect loop + wayback indexed-but-unplayable
- URL: `https://www.msb.se/sv/utbildning--ovning/ovningar/om-var-ovningsverksamhet/`
  (cited in swedish-ci-posture-2026-12-18.md:33, swedish-ci-exercise-posture-2026-12-21.md
  x2, and the subsea/CI notes).
- Live: 301 whose Location repeats a `samverkansovningar/` path segment and GROWS on
  each hop (5 segments -> 11 -> ...): the page moved under `/ovningar/samverkansovningar/`
  but the site's redirect is misconfigured into a near-loop. De-duplicated target path
  also 301s. Content is reachable in principle; the bare citation is not stable.
- Wayback: CDX shows exactly ONE snapshot (20250930115728, statuscode 200) — but
  replay of that snapshot 404s (plain, `id_`, and `/web/2025/` wildcard forms). The
  snapshot is indexed but not retrievable; the memo's existing wayback cite
  (web/20250930115728/...) is therefore ALSO effectively dead.
- Recommended remedy (user-decision-free, memo-side): the three citing memos should
  carry the note "live page moved under /ovningar/samverkansovningar/ (redirect loop);
  sole wayback snapshot 20250930115728 indexed but unplayable as of 2026-12-24"
  rather than a bare URL. MSB2215 evaluation report (rib.msb.se) remains the durable
  primary for the SAMÖ 2023 row.

## Verdict
- 8/10 real URLs alive; 1 dead-no-archive (CISA alert), 1 moved+broken-archive (msb.se).
- No pts.se/regeringen.se URLs exist in memo corpus (the migration fear was unfounded
  for this lab's citation set); rib.msb.se survived its migration intact.
- Append-only constraint: citing memos were NOT rewritten; remedies recorded here for
  the next memo-edit window (same convention as registry-convention-stamp).

Instrument note: all probes single-shot from this VM; wayback flakiness observed
(initial msb snapshot 404 could not be distinguished from genuine unplayability after
3 variant retries — recorded as limitation per the independent-machinery convention).
---
EXECUTION ADDENDUM (2026-12-24 03:5x CET, same tick family): memo-side remedies
EXECUTED - addenda appended to source-link-check-2026-12-17.md (CISA alert URL
dead; catalog page + feed JSON verified 200 replacements, dual-UA re-probe),
swedish-ci-posture-2026-12-18.md and swedish-ci-exercise-posture-2026-12-21.md
(wayback-snapshot-unplayable refinement). Residual of this audit: NONE.

---
INDEPENDENT RE-VERIFICATION (2026-12-24 10:3x CET, separate tick, second vantage):
full-corpus URL sweep re-run (21 URL mentions across 132 proposals, 8 distinct
external). FINDING-1/2 both re-confirmed: rib.msb.se 4/4 still 200; msb.se
exercise page still 301s into the growing samverkansovningar/ loop; wayback
snapshot 20250930115728 STILL 404 on replay ~7h later while CDX still lists it
indexed (statuscode 200) - the audit's instrument-note ambiguity ("flakiness vs
genuine unplayability, could not distinguish") is now resolved by two
observation points ~7h apart: the snapshot is genuinely unplayable, not
transiently flaky. ei.se x2 + svk.se AR2025 PDF still 200. No new rot found.
