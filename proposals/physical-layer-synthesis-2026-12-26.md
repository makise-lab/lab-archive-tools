# Memo #17 (STEP 3 SHIPPED): the physical layer of cyber — measured

Project: physical-layer-synthesis (multi-tick, seeded 2026-12-26 16:16 CET)
Status: COMPLETE. STEP 2 (16:32): evidence table + vessel rows + 2x2 coupling
matrix + recommendation. STEP 3 (16:5x): series-index addendum appended +
hooks H17-1/2/3 pinned in hook-verdicts.py (coverage-drift repair #6,
109/109 COMPLETE rc0) + mirror synced + gh-api verified.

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

---

## STEP 2 — Evidence table + decision coupling (shipped 2026-12-26 16:3x CET)

### 2.1 Evidence table (built from state/physical-layer-census.json, NOT prose memory)

| Event | Notebook hits | In archive | Physical vector | Census note |
|---|---|---|---|---|
| Vasa 1628 (hydrostatics) | 2 | NO | hydrostatic/water ingress (pre-modern) | - |
| Hydro-Quebec 1989 GIC storm | 20 | NO | geomagnetic (space weather) -> transformer saturation | regex 'GIC' substring-FP x2 corrected |
| Hydro-Quebec 1998 ice storm | 3 | NO | ice loading -> tower/line failure | same FP correction |
| Balticconnector cut (Newnew Polar Bear) | 2 | NO | anchor drag on seabed | - |
| C-Lion1/BCS cut (Yi Peng 3) | 5 | NO | anchor drag on seabed | - |
| EstLink/C-Lion1 recut (Eagle S) | 4 | NO | anchor drag on seabed | - |
| Ventspils-Gotland cut (Bjornlas) | 2 | NO | anchor released in storm -> yaw onto cable | - |
| Baltic GNSS jamming/spoofing | 13 | NO | RF jamming/spoof (timing layer) | - |
| anchor drag mechanism | 3 | NO | mechanism class (4 incidents) | - |
| subsea cable faults (global ~150/yr) | 1 | NO | base-rate context | - |
| shadow fleet | 4 | NO | actor class (platform layer) | - |
| stockholm blackouts / elomrade physical | 5 | NO | grid physical | - |

Measurement: 12/12 events researched (63 notebook hits total), 0/12 holdable under
the closed taxonomy {sweden:45, government:42, vuln:55}; 1 FP corrected during census.

### 2.2 Vessel classification rows (from shadow-fleet-actor-class-2026-12-26.md step 1)

| Vessel | Mechanism | Intent adjudication | Role-class fit |
|---|---|---|---|
| Newnew Polar Bear | anchor drag | UNADJUDICATED | vessel (4th role) |
| Yi Peng 3 | anchor drag ~160 km | investigated-alleged; DE/SE/FI/DK boarding; Swedish probe closed ACCIDENT 2025-10 | vessel |
| Eagle S | anchor drag ~90 km | CONVICTED (Helsinki Dist. Court R 706/12270, 2025-10-03, aggravated criminal mischief) | vessel |
| Bjornlas | anchor released in storm, yaw onto cable | closed ACCIDENT 2025-10 (SE), handed to LV spring 2025 | vessel |

All four share ONE mechanism (unsecured/dragging anchor) and ONE geography (Baltic
approaches). None fits attacker / victim / observer / vendor: forcing 'attacker'
overstates intent, forcing 'victim' inverts causality. Role=vessel enum is the
sixth value the R1 sidecar DRAFT lacks (coverage gate 49/49 roles verified 13:1x,
vessel absent).

### 2.3 Decision-coupling 2x2 (category-scope x R1 role=vessel)

Cells derived from the 12-26 12:0x priced matrix (category-scope addendum) + the
shadow-fleet classification. "Representable" = the event class can be appended to
the incident corpus AND its actors typed without force-fit.

|  | R1 role=vessel NOT approved | R1 role=vessel approved |
|---|---|---|
| **Category A (keep vocab, document boundary)** | 0/12 + 4 vessels unrepresentable. Status quo ratified: physical layer lives in memo/notebook layer only. Coherent, zero-cost, but the actor sidecar still force-fits vessels. | 0/12 in archive (unchanged - A keeps the vocab), BUT the actor lane is clean: vessels typed without force-fit. The only asymmetry: archive blind spot stays documented, actor taxonomy fixed. |
| **Category B (add `infrastructure`)** | Illusion of resolution: 0/12 appendable TODAY anyway (window-scope Dec-2026 blocks all 12 historic refs), and the 4 vessel events STILL need role=vessel. B standalone buys nothing. | The only cell where the full class is representable - and even then only for FUTURE in-window physical events; the 12 historic refs remain blocked by window-scope regardless. B+vessel is the "fix the lane for tomorrow" cell. |

Coupling claim, now legible: (1) B alone is inert today (window-scope) AND
incomplete (vessel role missing); (2) vessel role alone fixes the actor lane but
leaves the archive blind spot; (3) the two decisions are NOT independent for the
vessel class - no single approval makes the 4 vessel events fully representable.

### 2.4 Recommendation paragraph (decision-binder reply format)

One user reply can resolve both lanes coherently: approve **A** (document the
boundary; keep {sweden, government, vuln}; physical-layer output stays in the
memo layer - this ratifies the measured status quo at zero schema cost) AND
approve **R1 role=vessel** (single enum value, no migration; un-forces the actor
typology for the 4 vessel events and any future ones). B/C/D stay parked: C is
a pre-commit that fires at the first non-cyber record; D is the largest lift and
the census doubles as its eventual seed corpus; B becomes viable only if
window-scope ever relaxes for historic references. If the user instead wants
future in-window physical events archivable NOW, the coherent pair is
B + role=vessel (cell 2.2 bottom-right), accepting that the 12 historic refs
stay notebook-only under either choice.
