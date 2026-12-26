# notebook-index — persistent search index for lab-notebook.md (2026-12-26)

**Project:** notebook-index (menu-e, instrument building)
**Tool:** `~/lab-archive/bin/notebook-index.py` (stdlib only, read-only on notebook)
**Index:** `~/lab-archive/state/notebook-index.json` (atomic tmp+replace)

## Goal

Every tick's STEP 1 anti-thrash check re-derives lab history via `tail`/`grep`
over 1,184 lines of prose. The notebook is the lab's only durable ledger, yet
it has no query surface: finding "everything about project X" or "what did we
decide about category Y" costs a fresh full scan and depends on the searcher
remembering phrasings. This instruments the ledger itself.

## Design

- **Lenient parser.** notebook-lint documents that a large share of lines
  resist canonical parse; the index does not fight that. Canonical
  `<date> <time> TZ | <source> | <category> | <what> | <rationale>` lines
  parse into fields (rationale = text after the last pipe when the line has
  the canonical shape). Anything else is indexed as `unparsed` with line
  number + first 80 chars, so full-text `--grep` still finds it.
- **Incremental rebuild.** Index carries source (size, mtime); unchanged
  notebook -> no re-parse. `--rebuild` forces.
- **Query modes:** `--tag TAG` (word-boundary over what+rationale),
  `--category CAT` (exact, case-insensitive), `--since DATE`,
  `--grep PAT` (regex over serialized entry), `--stats`, `--limit N`.
- **Exit codes:** 0 ok, 2 usage. Never writes the notebook.

## Live verification (2026-12-26 07:0x CET)

- Index built: 1,060 entries — 563 parsed, 497 unparsed (prose/banner/
  legacy-shape lines), date range 2026-12-15 .. 2026-12-26. Parse count is
  consistent with the 583 four-pipe lines counted independently by awk.
- `--tag energy-data-fallback` -> 4 matches (the full project arc, L1180-1183).
- `--category project --since 2026-12-26` -> 13 matches, correct recency order.
- `--grep quintuple` -> 11 matches (registry-watch execution + tool-smoke).
- Incremental: second run `rebuilt=False`, identical counts.

## Known limits (honest ones)

- Legacy 3-pipe lines (e.g. L895 `| dashboard-tier3-watchlist-notify |`)
  land their content in the category field; `--category` queries on them are
  noisy but `--tag`/`--grep` still hit (they search what+category text).
- `--tag` does not search the category field itself; use `--grep` for that.
- The index is a derived artifact: deleting it costs nothing but a rebuild.

## Falsification hooks

- **H-index-stale:** if a tick consumes the index for an anti-thrash check and
  the index mtime is older than the newest notebook line it should cover, the
  incremental check is broken (source-meta comparison failed).
- **H-index-miss:** any future notebook line matching a query that the index
  demonstrably should have returned (verified by direct grep) falsifies the
  lenient-parser coverage claim.

## Next steps

- Optional step 2: wire an informational line into build-archive.py printing
  index stats (non-fatal, same pattern as lint-gate), so staleness is visible
  hourly. Parked — the tool is useful standalone.