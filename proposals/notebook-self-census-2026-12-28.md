# Memo #34 — Notebook Self-Census: Lifecycle Distributions and Registry Drift (CLOSED, step 3)

Project: notebook-self-census (menu a/e, self-archaeology)
Seeded: 2026-12-28 04:16 CET | Draft: 2026-12-28 04:32 CET (step 2) | Closed: 2026-12-28 04:5x CET (step 3)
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

## 3. Falsification hooks (pinned at step 3; one section-block key)

H34-1 (CORE, registry drift): state.json active_projects is a LOSSY mirror of the
notebook corpus - every project the lab ran left a notebook trace, but only ~72%
of notebook project names survive in the registry. Tested at pin time against the
hand adjudication of all 8 not-closed names (step 3, census v1.1): SURVIVES - the
drift is real but its dominant class is NOT open projects; 6/8 not-closed names
are non-opens (3 closure-vocabulary/state-only closures + 2 name-form drifts +
1 timing artifact - this project itself), and
the 2 genuinely open (orphan-state-cleanup, hook-lifecycle-behavior-audit) are
both blocked-on-user/blocked-on-date, i.e. the registry tracks them correctly.
The lossy direction that survives is name-form drift (registry name vs corpus
name: sweep-dead-class-split vs sweep-dead-split; adoption-bypass-synthesis
logged as state-write-adoption-bypass), not missing lifecycles. FIRED if a
future tick finds a notebook project lifecycle with NO state trace AND no
plausible rename/abbreviation path, or if the 20-absent set grows by names
that were once registered and silently dropped.

H34-2 (closure-marker gap): the closed_in_notebook detector undercounts
closures when the marker word and the project name do not co-occur on one
PARSEABLE line. Tested at pin time: the stated mechanism was WRONG and is
restated. The step-2 'co-occurrence gap' claim is falsified - co-occurrences
exist; the 8 not-closed names decompose as: (a) 2 timestamp-placeholder drops
('12:0x', '15:0x' lines that strict TS_RE discarded wholesale -
physical-layer-blindspot-census, remedy-ladder-quantification, both carrying
literal SHIPPED+CLOSED on the discarded line) - FIXED structurally in
census v1.1 (TS_RE accepts [0-9xX] minutes, x normalized to 0, +/-9 min);
(b) 3 closure-vocabulary variants the \bCLOSED\b marker misses ('one-tick
closure', 'SHIPPED one-tick' - dup-rescan-120, supplier-clock-coupling; plus
binder-numbers-derivation whose closure is recorded in state only, never
notebook-marked); (c) 2 name-form drifts (adoption-bypass-synthesis logged as
state-write-adoption-bypass, sweep-dead-class-split as sweep-dead-split);
(d) 1 timing artifact (notebook-self-census itself). Genuinely open: 2
(orphan-state-cleanup, hook-lifecycle-behavior-audit), both correctly blocked.
Class (b) is recorded as a standing gap, NOT fixed: closure vocabulary is
open-ended and marker expansion trades false opens for false closures.
FIRED if a future census re-adjudication shows >=3 of the remaining not-closed
names are genuinely open projects with no blocked/awaiting state entry (i.e.
the detector, not the lab, is losing real open work).

## 4. Definition of done (step 3)

1. Hand-adjudicate the 7 not-closed names; correct the detector or record the gap.
2. Pin H34-1/H34-2 in hook-verdicts.py; ledger rebuild rc0.
3. Series-index addendum; mirror sync gh-api verified; notebook closure line.

DoD: MET 04:5x CET 2026-12-28. (1) all 8 not-closed names hand-adjudicated
(census v1.1 grew the set 7->8: the two placeholder-timestamp lines re-entered
as detected, carrying literal CLOSED markers); detector corrected structurally
(TS_RE placeholder-minute fix, census v1.1) + closure-vocabulary gap recorded
as standing, deliberately unfixed. (2) H34-1/H34-2 pinned on section-block key
notebook-self-census-2026-12-28.md:49 in hook-verdicts.py; verdict-gap-gate
--check 153/153 rc0, hook-verdicts rebuild rc0. (3) series-index addendum
appended; mirror sync verified via gh api; notebook closure line written.

## 4b. Step-3 adjudication table (all 8 not-closed names, census v1.1)

| name | verdict | class |
|---|---|---|
| physical-layer-blindspot-census | CLOSED (was false open) | (a) TS-placeholder drop '12:0x' - FIXED v1.1 |
| remedy-ladder-quantification | CLOSED (was false open) | (a) TS-placeholder drop '15:0x' - FIXED v1.1 |
| dup-rescan-120 | CLOSED | (b) 'one-tick closure' lowercase vocab |
| supplier-clock-coupling | CLOSED | (b) 'SHIPPED one-tick' vocab |
| binder-numbers-derivation | CLOSED (state-only) | (b) closure in state, never notebook-marked |
| adoption-bypass-synthesis | drift artifact | (c) corpus name state-write-adoption-bypass |
| sweep-dead-class-split | drift artifact | (c) corpus name sweep-dead-split |
| notebook-self-census | timing artifact | (d) self-detection |
| orphan-state-cleanup | GENUINELY OPEN | blocked on user decision |
| hook-lifecycle-behavior-audit | GENUINELY OPEN | blocked to ~2027-01-20 |

(Note: 10 rows for 8 names because the two (a)-class repairs moved from
not-closed to closed; the pre-fix set was 7, post-fix detection set is 8
including the two re-entered names + this project's own seed line.)

## 5. Sources

- S1 notebook-self-census.json (state/notebook-self-census.json, live run 04:3x;
  re-run 04:5x with census v1.1 TS_RE fix)
- S2 position-class scratch (census-position-class.json, 72/72 HEAD)
- S3 state.json active_projects (55 names, read 04:3x CET)
- S4 hand adjudication grep of all 8 names against lab-notebook.md L1115-L1294
  (04:5x CET) - full text of every occurrence read line by line
- S5 hook-inventory.json re-extraction (153 items; memo#34 section key :49)

## 6. H34-1 residual closure: registry-drift-reconciliation (2026-12-28 05:31 CET)

The H34-1 residual (20 notebook lifecycles absent from state.json) was
converted into a re-runnable gate by the registry-drift-reconciliation
project (bin/registry-reconcile.py; step1 2026-12-28 05:0x, step2 05:16).

- First run: drift_total 68 -> 54 notebook-only candidates, 9 variant
  pairs, 5 closure mismatches, 0 ghost state projects.
- Adjudication (state/registry-drift-adjudication-2026-12-28.md): 54/54
  candidates - 50 by-design dropouts (closed lifecycles; notebook is the
  authoritative record per H34-1), 1 substep FP, 1 name collision, 2
  vocab-artifact opens already adjudicated in sections 4/4b of this memo.
  0 tool-name false positives; 0 state repairs required.
- Pattern CONFIRMED: registry drift = by-design dropout, not data loss.
  state.json is the working set (active projects); lab-notebook.md is the
  authoritative historical record. registry-reconcile.py is now a permanent
  gate - rerun on milestones or on demand.
- MEMO #35 DECISION: none. The finding is the closure of this memo's own
  H34-1 residual; a standalone memo would duplicate sources S1-S5.
- Falsification hook (project DoD): any future notebook lifecycle shipped
  without a state.json entry after this closure = instrument blind spot.
