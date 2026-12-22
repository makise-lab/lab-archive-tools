# Prompt–validator contract audit — 2026-12-22 09:1x CET

**Project:** prompt-validator-contract-audit (seeded 09:0x tick, menu-e/f)
**Goal:** find every field where the validator enforces a type/format the cron prompt does not pin — the sector-type-interface-fix class (08:03, closed) generalized from one field to the whole contract.
**Steps:** (1) extract validator contract; (2) audit all producer prompts; (3) matrix + fix safe gaps; (4) non-fatal contract gate (parked, next tick).
**DoD:** matrix covers every enforced field; unpinned/conflicting fields enumerated; safe prompt fixes applied + verified; decision items queued.

## 1. Validator contract (validate-dataset.py, read-only extraction)

- REQUIRED presence: date, category, title, actors, sector, countries, cve_ids, sources, summary (9 fields, missing-field issue each).
- date: `YYYY-MM-DD` regex + real-calendar-date check.
- title / summary / category: non-empty string.
- actors, sector, countries, cve_ids, sources: list, every entry non-empty string.
- sources: each entry `startswith("http")`.
- cve_ids: each entry matches `CVE-\d{4}-\d+`.
- Category ENUM (sweden|government|vuln) is NOT enforced here — lives in schema-lint territory.

## 2. Producer surface

All 8 cron job prompts scanned. **Only f4e3df0aaee7 (07:30 digest) appends to incidents.jsonl.** The KEV job (63065c9a23eb) writes kev-watch/state.json; the feed job (8ff75a6932e6) posts to Discord only. The 08:03 sector pin therefore covered the ENTIRE producer surface — no drift can re-enter from another job lane. (Register as fact; re-check if any job gains an append clause.)

## 3. Coverage matrix (digest prompt vs validator)

| Field | Validator enforces | Prompt pin | Status |
|---|---|---|---|
| presence (all 9) | missing-field issue | all 9 enumerated | PINNED (but see F3) |
| date | YYYY-MM-DD + valid | "ISO publication date" | OK-equivalent |
| category | non-empty string | "(sweden\|government\|vuln)" | PINNED (enum unenforced by validator) |
| **title** | non-empty string | bare "title," | **UNPINNED TYPE (F1)** |
| summary | non-empty string | "(one line)" | PINNED (implies string) |
| actors | list of strings | "(array, may be empty)" | PINNED |
| sector | list of strings | "(array)" — pinned 08:03 | PINNED |
| countries | list of strings | "(array)" | PINNED (format names-vs-ISO user-gated) |
| **cve_ids shape** | each `CVE-YYYY-NNNN` | "(array)" type only | **FORMAT UNPINNED (F2)** |
| sources shape | each `http...` | "(array of URLs)" | OK-equivalent |

## 4. Findings

- **F1 — title type unpinned.** Exact sector-class residual: the 08:03 fix pinned one field; title carries the same gap (a list-valued title would fail "not a non-empty string" at validate time). FIX APPLIED: "title (string)".
- **F2 — CVE id shape unpinned.** Prompt pins the container type but not the element shape; a malformed id (e.g. missing CVE- prefix) passes the prompt and fails validate. FIX APPLIED: "cve_ids (array of CVE-YYYY-NNNNN ids)".
- **F3 — omit-vs-required conflict (latent).** Prompt says "Omit fields you cannot verify"; validator REQUIRED-flags any missing field. Evidence it has never fired: 0 missing-field issues across 94 records (validate baseline 2026-12-22 09:0x = 16 issues, all sector-str ×2 files). The instruction is dead weight at best, a schema violation at worst. FIX APPLIED: reworded to "use an empty array rather than omitting the field (all nine fields are required present)". Empty arrays pass the list check; title/summary/category/date were never omittable anyway.
- **F4 — category enum unenforced by the pinned validator.** Prompt pins the enum, validate-dataset does not check it. Not fixed (validator-side change = schema-lint lane); noted.

## 5. Falsification / next steps

- SECTOR-PIN-style prediction registered: after this edit, the next digest run must produce 0 new missing-field and 0 new type issues; validate baseline stays 16 (sector-str, user-gated repair) until 12-23. Check due 2026-12-23 with the sector-type-interface-fix watch.
- Step 4 (parked): non-fatal contract-audit gate in build — re-extract matrix from jobs.json + validate-dataset.py and alarm on new UNPINNED cells. Needs a machine-readable contract source first (schema-lint decision).
- Countries names-vs-ISO format remains user-gated (sector-countries-schema-drift thread) — deliberately untouched.