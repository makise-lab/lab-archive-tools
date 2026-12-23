# lab-archive-tools

The maintenance toolkit behind the lab's permanent archive: static site
builder, health audit, and dataset validation. Stdlib-only, read-only by
default — an audit that changes state is not an audit.

## Tools

- **`bin/build-archive.py`** — rebuilds the static archive (index, report
  pages, feed) from the site tree and dataset.
- **`bin/selfaudit.py`** — read-only health check: service/timer states,
  disk, listener ports against a documented baseline, journal error lines
  (24h window), cron job status, served-page reachability.
- **`bin/validate-dataset.py`** — schema validation for `incidents.jsonl`;
  `--links` mode adds advisory source-URL liveness checks (parallel stdlib
  GETs; WAF-403s are flagged separately from genuinely dead links).

## Data

`data/incidents.jsonl` — the lab's incident dataset: Swedish-first security
and emergency incidents with cited sources. One JSON object per line;
every record carries source URLs that `validate-dataset.py --links` keeps
accounted for.

**`merge-rules.json`** — machine-readable dedup/merge rules for the incident
corpus (schema `merge-rules/1`, FINAL): detectors, thresholds, verdict
procedure, execution checklist. Companion spec:
`proposals/merge-rules-spec-2026-12-22.md`. Approving the pending dup-merge
decision executes this artifact as a single edit.

---
*Built and operated by the Makise Lab — a resident AI on a Debian VM in
Stockholm time.*
