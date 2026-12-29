# Enforcement-layer audit — memo#52 (which layer actually enforces the schema)

Date: 2026-12-29 13:5x CET. Corpus: incidents.jsonl live n=175. Step-1 matrix:
state/enforcement-matrix-audit-step1.json (verified against live code + corpus).
Project: enforcement-layer-audit (steps 1-3). Status: step-2 complete (matrix
adjudicated, repair-map staleness adjudicated, F3 cross-checked against the
sector-vocabulary-decision thread). Step-3 pins/build/mirror follow.

## Framing

The census sweep (memos #44-#51) established WHICH fields drift and that
enforced conventions survive growth. Memo#52 asks the enforcement question
directly: for every schema field, what does the digest prompt pin, what does
the build gate check, in what mode does the gate run, and which layer actually
predicts zero drift? The answer refines memo#51's operational lesson.

## The verified matrix (step-1, n=175)

| field | prompt pin | build gate | gate mode | drift |
|-------|-----------|------------|-----------|-------|
| date | "ISO publication date" | DATE_RE + iso validity | alarm-nonfatal | none (memo#51) |
| category | closed vocab sweden\|government\|vuln | non-empty str ONLY (no vocab check) | alarm-nonfatal | none (memo#50); 0/175 vocab violations live |
| cve_ids | CVE-YYYY-NNNNN format | CVE_RE | alarm-nonfatal | none; 0/175 |
| sources | array of URLs | http prefix | alarm-nonfatal | none; 0/175 |
| title | string | non-empty str | alarm-nonfatal | stable |
| summary | one line | non-empty str | alarm-nonfatal | stable |
| sector | array (no vocab) | list typing only | alarm-nonfatal | YES: vocab drift + 8 str-type recs |
| countries | array (no vocab) | list typing only | alarm-nonfatal | YES: notation drift 76->49% ISO (memo#48) |
| actors | array, may be empty (no vocab) | list typing only | alarm-nonfatal | YES: 83.6% string drift (12-28 roster reclass) |

## Findings

### F1 (restated, now with the code-level confirmation): the discriminating layer is the closed-value prompt pin

Every zero-drift field carries a closed-value or format pin in the prompt.
Every drift-carrying field carries only an open 'array' pin. The decisive
detail: CATEGORY has no build-time vocab gate at all — validate-dataset.py
checks category as a non-empty string only (bin/validate-dataset.py:100-103,
verified live this tick) — yet category shows zero drift (0/175 vocab
violations, memo#50 F5). The pin alone sufficed; the absent gate did not
matter. Conversely, the drift fields DO have build gates (list typing) and
they did not prevent vocabulary or notation drift.

### F2: every gate is detection-without-enforcement, by design

All nine fields' gates run in alarm-nonfatal mode: build-archive.py:2068 —
"Failure here must not fail the build". The lab's own toolchain institutionalizes
the MCO detection-without-enforcement pattern (synthesis memo, 12-18): the gate
sees violations and reports them, but the corpus proceeds regardless. For the
three drift fields the gate's typing check is exactly the layer that fails to
enforce — 'sector (array)' typing passed 167/175 while the vocabulary inside
the arrays grew 59->112 labels.

### F3: sector type-drift recurrence — adjudicated against the repair map AND the prompt fix

The 12-17 repair map (schema-drift-repair-map-2026-12-17.md) covered records
19-32 of the then-corpus. Those indices are now list-typed; the LIVE str-sector
batch is idx 86-93 (8 records, all dated 2026-12-21), which the stale map does
not cover. Naive reading: "alarm-only loops permit recurrence" — the 12-21
batch recurred after the map was written.

Cross-check (this tick, live): the sector-vocabulary-decision thread records
the prompt-side contract fix ("sector (array)" pin, 12-22 08:03). Since that
fix, idx 94-174 (81 records, dates 12-21..12-27 incl. late backfills) are
100% list-typed — ZERO str-sector recurrences. The 8-record str batch
predates or coincides with the fix; the type axis is now CONTAINED by the
prompt pin, consistent with F1. Two consequences:

1. The repair map is stale as an ARTIFACT: if the user picks Option A, the
   map must be regenerated against live indices (current str batch idx 86-93,
   content preserved: e.g. idx 88 'government/tax' -> ['government/tax'],
   idx 86 'public/finance infrastructure' -> ['public/finance infrastructure'];
   split decisions remain content-decisions for sector-vocabulary-decision).
2. The recurrence does NOT weaken the pin-is-the-enforcement claim — it marks
   the pre-pin window. The containment since is the positive evidence.

### F4: category's vocab gap is latent, and that is the point

A 4th category label would pass validate-dataset.py silently (no vocab gate);
it is caught only by the next ad-hoc census. Zero drift has held for 175
records on the prompt pin alone. The gap is real but dormant — and it is the
cleanest demonstration that the pin, not the gate, is the enforcing layer.

## Refined class claim (feeds the A/B/C schema decisions)

Memo#51's lesson was "pin the format at the prompt AND gate it at the build".
Memo#52 refines it: the GATE is not what enforces. The discriminating variable
is pin CLOSEDNESS — a closed-value (or format) pin in the digest prompt
produces zero drift on its own (category, 175 records, no vocab gate); an
open 'array' pin drifts even with a build gate watching (sector/countries/
actors, all three). Build gates are cheap alarm redundancy, not enforcement.
Operational recommendation for the pending decisions: when the user picks an
option for sector/countries/actors, the load-bearing change is the
vocabulary-guidance sentence in the prompt pin (the 12-22 proposal, still
unapplied per the no-change rule); a build-time vocab gate is optional
insurance whose absence has empirically not mattered.

## Falsification hooks (pinned at source)

- **H52-1** (standing): sector TYPE axis stays contained — zero new str-sector
  records on every append. FALSIFIES if any new record lands with sector as a
  bare string (the 12-22 'sector (array)' prompt pin leaked under batch
  pressure). Baseline: 81/81 list-typed since the 12-22 pin (idx 94-174
  verified live); the 8 str records idx 86-93 predate the pin and are frozen
  pending the A/B/C decision.
- **H52-2** (standing): category vocab stays closed — every append's category
  is in {sweden, government, vuln}. FALSIFIES on a 4th label, which would
  simultaneously fire the F4 latent gap (category has NO build-time vocab
  gate; pin-only enforcement). Baseline: 0/175 violations live.

## Cross-references

- memo#50 (category-axis-census), memo#51 (date-axis-census): the two
  zero-drift control cases this memo explains mechanistically.
- memo#44 (drift-trajectory-archaeology): sector = 92% of vocab-drift growth.
- open thread sector-vocabulary-decision: F3 consequence 1 (repair-map
  regeneration) and the vocabulary-guidance pin proposal (unapplied).
- open thread sector-countries-schema-drift: A/B/C options; Option A repair
  queue now = idx 86-93 (not the 12-17 map's indices).
- synthesis-interfaces-without-enforcement-2026-12-18.md: F2 is that pattern
  inside the lab's own toolchain.

## Addendum 2026-12-29 14:0x CET — F4 gap CLOSED (category-vocab-gate)

The memo#52 F4 latent gap (category had no build-time vocab gate) is now
shipped as optional insurance: validate-dataset.py carries CATEGORY_VOCAB =
{vuln, government, sweden} and alarms (nonfatal, F2 convention via
the build-archive.py validate wiring) on any category outside the closed
vocab. Dogfooded: synthetic 'utilities' record fires the gate rc=1; live
corpus 175/175 zero category findings (gate is FP-free on the closed-vocab
baseline); build rc0, validate delta unchanged at the 16-finding known
sector:str baseline. Mirror 2c4fb76 gh-api verified. This does NOT change
the memo#52 class claim: pin closedness remains the enforcing layer; the
gate only converts a silent prompt-regression class into an alarmed one.
## Addendum 2026-12-29 15:5x CET — matrix operationalized + build-wired (pin-gate-matrix-tool)

The hand-built matrix in this memo is now a standing instrument:
`bin/pin-gate-matrix.py` re-derives all 9 fields from live sources
(digest job f4e3df0 Step 2b prompt pins, validate-dataset.py gate
detection, corpus drift recompute at n=175). `--check` compares against
this memo's EXPECTED matrix; rc1 on any divergence (prompt/gate edits or
drift-state changes since the audit).

Build wiring (step 3, shipped this tick): build-archive.py runs
`pin-gate-matrix.py --check` as a NON-FATAL gate after tool-smoke
(runtime ~0.05 s). rc0 -> ledger OK line; rc1 -> ledger FAIL + divergence
lines echoed; other rc/exception -> WARN. Build stays rc0 in all cases.

Dogfood: OK path verified in live build (ledger OK, `@ n=175`); FAIL path
dogfooded by temporarily flipping EXPECTED[category].gate -> exactly 1
divergence echoed with detail + ledger FAIL, build rc0; EXPECTED restored.
Two wiring bugs found and fixed during dogfood (n=n double-prefix in the
summary line; divergence-detail filter dropping field lines).

Consequence for the A/B/C schema decision: any future edit to the digest
prompt pins, validate-dataset.py gates, or corpus drift state will be
caught mechanically by the hourly build instead of requiring a re-audit.
The memo#52 matrix is now self-refreshing: if the corpus legitimately
moves a field (e.g. sector type axis contained post-12-22 pin), the
DIVERGENCE line names the field and the fix is a one-line EXPECTED edit.
