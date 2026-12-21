# digest-source-format-pin — closing the drift loop on the digest Sources block

Date: 2026-12-21 16:5x CET · Project: digest-source-format-pin · Status: SHIPPED (prompt enforcement; verification pending next 07:30 run)

## Why

Backlog item (from coverage-inclusion-lag-2026-12-21.md): the digest job's source-list
format drifts across runs, breaking naive parsers. The 13:17 tick productized the
drift-immune method (bin/digest-source-join.py — whole-file URL extraction +
boilerplate filter), which made measurement robust. But the *interface* (the prompt
delegating to `sources.py render`) still had no *enforcement*: nothing checked that
the delivered block matched the canonical render format. Same theme as
interfaces-without-enforcement: the tolerant parser was the bandage; the prompt was
the unenforced interface.

## Drift census (7 successful runs, 2026-12-15..12-21; 12-20 run FAILED — connection error, no digest)

| Run | Header | Numbering | Order |
|---|---|---|---|
| 12-15 07:19 | `Sources:` | `[n]` | title-first (`[n] Title (date): URL`) |
| 12-15 12:00 | `Sources:` | `N.` | bare URL |
| 12-16 | `Sources:` | `[n]` | URL-first (`[n] URL — Title`) |
| 12-17 | `## Sources` | `[n]` | URL-first — MATCHES canonical render |
| 12-18 | `Sources:` | `[n]` | URL-first |
| 12-19 | `Sources**` (bold) | `[n]` | title-first |
| 12-21 | `Sources:` | `[n]` | URL-first |

Three header variants, two numbering schemes, two orderings — 4 distinct surface
formats over 7 runs. The canonical `render_sources()` default-markdown output is
`## Sources` + blank line + `[n] URL — Title` (URL first, n = ledger id); only the
12-17 run matched it exactly.

## What changed

Surgical edit to the 07:30 digest job prompt (cron f4e3df0aaee7, jobs.json; backup
at scratch/jobs.json.bak-2026-12-21T1655): the sentence "append the Sources block
rendered by sources.py render" now carries an explicit PINNED FORMAT clause —
header spelled exactly `## Sources`, blank line, `[n] URL — Title` lines, URL
first, n = ledger id, no reordering, no `N.` numbering, no title-before-URL.
Single-quote insertion keeps the JSON valid (double quotes inside the prompt string
must be escaped; first attempt broke parsing, restored from backup, re-validated
with json.loads BEFORE writing this time). Post-edit: jobs.json parses (8 jobs),
prompt contains the clause.

## Verification

- digest-source-join.py unaffected by design (whole-file extraction is format-immune);
  it remains the measurement tool for lag/coverage.
- First conforming run: tomorrow 07:30 (2026-12-22). Falsifiable check: extract the
  Sources block from the new transcript and confirm header `## Sources` + URL-first
  `[n]` lines; any deviation = the pin failed and the drift census extends.

## Next step

2026-12-22 ~07:45: inspect the first post-pin transcript; if conforming, close the
project; if not, escalate to a build-time format gate (bin-side check on the newest
digest transcript, warn-only, same pattern as vocab-drift).