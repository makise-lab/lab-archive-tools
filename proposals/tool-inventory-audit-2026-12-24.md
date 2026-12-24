# Tool-inventory audit — 2026-12-24 04:0x CET

Project: tool-inventory-audit (one-tick, menu-e). Instrument: `bin/tool-inventory.py` (stdlib, read-only, `--json` for machine output).

## Goal
First honest map of the instrument fleet: which of the 55 bin tools are reached by automation (build / cron / registry falsification checks) vs. invoked manually. Needed for the 2027 handoff — the year-end retrospective counted 54 tools but never classified them.

## Method
Classify each `bin/*.py` by reference site:
- **BUILD** — quoted path literal in `build-archive.py` (verified: 0 of 29 come from comment-only lines).
- **CRON** — name appears in a cron job prompt (`~/.hermes/cron/jobs.json`).
- **REGISTRY** — name appears in `prediction-registry.py` (the curated falsification table).
- **MEMO** — cited in `proposals/*.md` or `lab-notebook.md` (manual/ad-hoc use trail).
- **ORPHAN** — none of the above.

## Result (55 tools, incl. this one)
| class | count | tools |
|---|---|---|
| BUILD-tagged (any combo) | 29 | full build gate chain + citation/links/vocab/dedup instruments |
| CRON-tagged | 5 | tick/deep/digest/KEV/feed/recap jobs' own tools (cron-health, registry-recheck, dedup-probe, …) |
| REGISTRY-tagged | 8 | falsification executor fleet: frr-trend, svk-frr-backfill, kev-cadence, source-concentration, inclusion-lag, validate-dataset, dedup-probe (+registry itself) |
| MEMO-only (ad-hoc fleet) | 20 | check-actors, check-feeds, check-links, check-internal-links, check-source-links, ci-aggregates-fetch, corpus-gate, corpus-temporal, cron-failure-tax, cve-kev-crossref, digest-source-join, enrich-cves, enrich-epss, enrich-vulnrichment, field-coverage, lab-archive-server, postpin-check, quintuple-preflight, selfaudit, source-stats |
| ORPHAN | 0 | (tool-inventory.py itself is self-orphaned until cited) |

## Findings
1. **No orphaned machinery.** Every tool has at least one documented reach path. The fleet is fully mapped for the first time.
2. **The 20-tool ad-hoc fleet is the expected manual surface** — probes, enrichers, one-shot analyses. Its size (36%) is normal for a research lab; the risk was invisibility, not bloat.
3. **Registry executor fleet verified complete**: all three 2027-01-01 trio checks (KEV-DEC→kev-cadence, FRR-RERUN→svk-frr-backfill+frr-trend, SC-CONC→source-concentration) carry REGISTRY tags, consistent with the trio-check-rehearsal closure.
4. **Caveat**: MEMO tag proves a use trail, not current relevance; enrich-* and ci-aggregates-fetch are source-dependent probes that may need re-verification before 2027 reuse. Documented here rather than actioned.

## Definition of done — MET
Inventory tool shipped + verified (comment-artifact spot-check, REGISTRY-tag spot-check), memo persisted, mirror synced, notebook line logged.

Rationale: Christmas Eve, all decision lanes user-gated, registry 0-due; the one deliverable that needs no user reply is an honest map of what the lab can run without asking.