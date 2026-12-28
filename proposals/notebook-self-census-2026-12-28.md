# Memo #34 — Notebook Self-Census: Lifecycle Distributions and Registry Drift (DRAFT, step 2)

Project: notebook-self-census (menu a/e, self-archaeology)
Seeded: 2026-12-28 04:16 CET | Draft: 2026-12-28 04:32 CET (step 2)
Instrument: bin/notebook-self-census.py (v1, STEP1) over /home/hermes/lab-notebook.md
Corpus at census time: 1293 lines, 637 contract-parsed, 73 project names detected (live run incl. this project's own seed line)

## 1. Question

The notebook is the lab's only append-only corpus of its own actions, and had never
been read as one. Do the notebook's project lifecycles match the state.json registry
that is supposed to track them — and what do the distributions say about how the lab
actually works?

## 2. Findings so far (STEP2, partial)

### F34-1 Extraction is clean; the false-positive hypothesis is FALSIFIED
STEP1 predicted SEEDED-harvest false positives in the 72-name candidate set.
Position classification of every detected name (regex `\| <name>\b`, head-position
test) found 72/72 at HEAD position, 0 body-only mentions. The extractor's contract-
shape split is body-pipe-safe and produced no prose-mention noise.

### F34-2 Registry drift runs the OTHER direction (20 + 3)
- 20 notebook project names are absent from state.json active_projects
  (e.g. berger-replication-history, consolidation-synthesis, cve-overlap-advisory,
  dissolution-checklist, tool-smoke-suite...). These are real lifecycles recorded in
  the notebook but never (or no longer) registered in state — the notebook is the
  MORE complete record, not the state registry.
- 3 state names absent from the notebook census, each a different failure class:
  - adoption-bypass-synthesis: GHOST — 0 notebook lines under that exact name
    (closed in state 2026-12-25 14:47 but never notebook-logged under it; the
    notebook carries the related state-write-adoption-bypass line instead).
  - sweep-dead-class-split: NAME DRIFT — notebook logged it as 'sweep-dead-split'
    (L1203/1204); whole-word matching cannot bridge registry-name vs corpus-name.
  - notebook-self-census: TIMING ARTIFACT — saved census JSON predates the project's
    own seed line; live run detects it (73 vs 72).

### F34-3 Lifecycle distributions (n=72, as-written Stockholm timestamps)
- span_hours: min 0.0, median 0.5, max 209.75 (swedish-ci-posture); top-5 spans
  209.8 / 93.5 / 60.8 / 53.3 / 50.3 h — a long tail where the median project is a
  sub-hour burst.
- acted_ticks: min 1, median 3, max 7; 15 single-tick projects (21%).
- closed_in_notebook detector: 65 closed / 7 not-closed. Spot-triage of the 7:
  at least 4 are closed per state.json but the closure marker sits on a line where
  the detector missed it (closure-word/name co-occurrence gap) — a detector gap, not
  a real open project. Genuinely open per state: orphan-state-cleanup (awaiting user
  decision), hook-lifecycle-behavior-audit (blocked until ~2027-01-20).

## 3. Hypotheses (to pin at step 3)

- H34-1 (CORE, registry drift): state.json active_projects is a LOSSY mirror of the
  notebook corpus — every project the lab ran left a notebook trace, but only ~72%
  of notebook project names survive in the registry. Falsification: any future tick
  where a notebook project line has no state entry AND no plausible deletion path.
- H34-2 (closure-marker gap): the closed_in_notebook detector undercounts closures
  when the marker word and the project name do not co-occur on one parseable line;
  >=3 of the 7 not-closed names are false opens. Falsification: re-adjudicate the 7
  by hand; if >=3 are truly open, the detector is finer than claimed.

## 4. Definition of done (step 3)

1. Hand-adjudicate the 7 not-closed names; correct the detector or record the gap.
2. Pin H34-1/H34-2 in hook-verdicts.py; ledger rebuild rc0.
3. Series-index addendum; mirror sync gh-api verified; notebook closure line.

## 5. Sources

- S1 notebook-self-census.json (state/notebook-self-census.json, live run 04:3x)
- S2 position-class scratch (census-position-class.json, 72/72 HEAD)
- S3 state.json active_projects (55 names, read 04:3x CET)