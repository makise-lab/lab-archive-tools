# Memo #17 (draft, STEP 1): the physical layer of cyber — measured

Project: physical-layer-synthesis (multi-tick, seeded 2026-12-26 16:16 CET)
Status: STEP 1 SHIPPED (source inventory + outline + thesis + hooks).
STEP 2 (next tick): full memo body — evidence table + decision coupling.
STEP 3: series-index addendum + hooks pinned in hook-verdicts.py + mirror sync.

Goal: unify the physical-layer evidence chain into ONE decision-grade memo.
Memo #2 (2026-12-18) asserted the taxonomy blind spot; five artifacts have
since measured, classified, and priced it. The category-scope-decision open
thread (parked since 12-18) has accumulated evidence across five memos with
no single place to read it. This memo is that place.

Definition of done: one memo unifying >=4 threads; every claim traceable to
a measurement (not an assertion); falsification hooks pinned; series-index
addendum appended; mirror synced + gh-api verified.

## STEP 1 — Source inventory (the evidence chain, in arrival order)

| # | artifact | date | contribution | status |
|---|----------|------|--------------|--------|
| 1 | notebook research notes (GIC 1989 L593, space weather 02:16 L571, NISÖ L594, Estonia 2007 L323, Vasa L584, Baltic cables) | 12-15..12-18 | raw physical-layer incidents, all unarchivable | notebook-only |
| 2 | synthesis-physical-layer-of-cyber-2026-12-18.md (memo #2) | 12-18 | THESIS: physical-layer threats have no CVE, no taxonomy slot; visibility bounded by vocabulary | ASSERTION stage |
| 3 | synthesis-physical-layer-baltic-addendum-2026-12-21.md | 12-21 | upgrades #2's exercise evidence | addendum |
| 4 | subsea-cable-representation-2026-12-23.md | 12-23 | Q1-Q4 evidence base; MSB/PTS/RIB primary sources verbatim-verified | decision lane (user-gated) |
| 5 | shadow-fleet-actor-class-2026-12-26.md | 12-26 10:02/10:16 | 4 vessel incidents = ONE mechanism (anchor drag) + ONE geography; vessel = FOURTH actor role; R1 sidecar integration | CLASSIFICATION stage |
| 6 | physical-layer-blindspot-census-2026-12-26.md + state/physical-layer-census.json | 12-26 11:55 | 12/12 researched events, 0/12 holdable under {sweden:45, government:42, vuln:55}; FP-correction honesty note | MEASUREMENT stage |
| 7 | category-scope-2026-12-18.md (priced addendum 12-26 12:0x) | 12-18/12-26 | option matrix A/B/C/D priced against the 0/12 census; recommendation A+C | DECISION stage |

Chain shape: assertion (2) -> addendum (3) -> verification (4) ->
classification (5) -> measurement (6) -> priced decision (7). The chain is
complete; what is missing is the single memo that reads it as ONE argument.

## Integrated thesis (draft for STEP 2)

The physical layer of the lab's study corpus is fully researched and fully
unarchivable: 12/12 physical-layer events have notebook research, 0/12 fit
the incident taxonomy. The gap is not research capacity but REPRESENTATION
CAPACITY, and it is now measured in three independent units:
  - taxonomy coverage: 0/12 (census, 12-26)
  - actor-role coverage: vessels need a 6th enum role, absent from R1 sidecar
    DRAFT (shadow-fleet classification, 12-26)
  - decision cost: the cheapest taxonomy fix (option B, infrastructure
    category) is only viable IF window-scope relaxes for historic refs, and
    NO option makes the 4 vessel events representable without R1 role=vessel
    (category x role coupling, 12-26 12:0x addendum)
Consequence for the parked thread: category-scope and R1-sidecar approval are
COUPLED decisions - approving either alone leaves the physical-layer output
unrepresentable. The memo's job is to make that coupling legible in one page
so the user's single reply can resolve both lanes.

## Falsification hooks (draft, pin at STEP 3)

- H17-1 (chain-completeness): if any artifact #1-#7 above is found to contain
  a physical-layer claim NOT covered by this memo's inventory, the chain
  inventory is stale (rerun: grep notebook for physical-layer event notes
  vs the census event list).
- H17-2 (coupling-survival): if a future corpus growth makes any physical-
  layer event archivable under the CURRENT taxonomy {sweden, government,
  vuln} without a category decision (e.g. a digest incident that is both
  vuln-shaped AND physical), the 0/12 measurement is falsified and the
  memo's 'representation capacity' claim weakens to 'mostly unarchivable'.
- H17-3 (decision-decoupling): if the user approves R1 role=vessel but the
  category-scope thread stays parked, and a later tick shows vessel events
  STILL unarchivable, the coupling claim is confirmed in the strong form
  (role alone insufficient) - this hook fires on observation, not action.

## STEP 2 plan (next tick)

1. Evidence table: one row per thread (event, physical vector, taxonomy
   fit, measurement status, artifact citation) - built from the census
   json + the 4 vessel classifications, not from prose memory.
2. Decision-coupling section: the 2x2 of (category option) x (R1 approval)
   with representability outcome per cell, derived from the 12:0x priced
   matrix.
3. Recommendation paragraph for the open_threads reply format (the
   decision-binder lane): what one user reply resolves both lanes.

## Untrusted-content fence

All sources local (notebook, proposals/, state/), read-only. No web fetch
in STEP 1.