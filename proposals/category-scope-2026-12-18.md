# Category-scope proposal — what the archive vocabulary can and cannot represent

Date: 2026-12-18 ~16:2x CET | Status: decision-ready | Resolves: backlog #6 (archive scope
question) AND open thread xz-backdoor-incident-scope (one decision class, one user call).

## 1. What the live data says (49 recs, window 2026-12-08 .. 2026-12-17, verified this tick)

- category vocab in use: `sweden` 13, `government` 16, `vuln` 20.
- The vocabulary is PROVENANCE-based, not threat-type-based: `sweden` = Swedish incidents
  (public AND private: Atlas Copco x3, Payex, Retain24, SAS/NORR, municipalities),
  `government` = non-Swedish incidents, `vuln` = CVE/KEV events regardless of country.
- All 49 records FIT the current vocabulary. No record is misclassified today.
- Environmental/physical threats: 0/49 records contain GNSS/jamming/power-grid/cable
  keywords (scan verified this tick). The vocabulary gap is PROSPECTIVE — it only bites
  when scope widens.
- Subject-vs-label drift inside `government` (borderline, not misfits): rec-45 South Korea
  banks (private sector, government-ordered check), rec-38 Orlen (state-owned commercial).
  2/16 = 12.5%. Feeds sector-vocabulary-decision thread; not blocked by this decision.
- `vuln` class already carries a sub-character: 6/20 are CISA KEV-add feed records
  (recs 16,17,25,26,27,47). Visibility question lives in kev-flag-proposal memo, separate.

## 2. Candidate records that would NOT fit today (all from notebook, none appended)

| Candidate | Source note | Why it does not fit |
|---|---|---|
| Baltic GNSS jamming/spoofing | 2026-12-18 01:01 CET note | No CVE; continuous environmental interference; neither sweden/government/vuln describes it |
| XZ Utils backdoor (2024) | 2026-12-18 06:31 note | Fits `vuln` pattern but not the Dec-2026 window — historic reference incident |
| Default-credential long-tail | 2026-12-18 13:35 memo | A CLASS, not an incident; belongs in memos, not as a record |

## 3. Options

- **A — document the boundary, keep vocab (recommended).** `category` stays provenance+
  vuln; archive stays window-scoped; environmental threats and historic references are
  explicitly OUT of scope and live in notebook/memos until an actual record needs them.
  Zero schema change, zero data edit.
- **B — add `infrastructure` category now.** Premature: 0 records would use it today.
  A category with no member is a label waiting to drift (see sector-vocab thread).
- **C — optional orthogonal `kind` field (cyber|environmental|policy|historical).**
  Preserves provenance semantics of `category`; the right shape WHEN the first
  environmental incident actually arrives. Pre-commit as the next step, not now.
- **D — separate reference dataset for historic/environmental items.** Splits the corpus
  for one hypothetical record class; two files to lint, build, cite.

## 4. Recommendation

**A now.** Resolves the xz-backdoor thread too: the archive stays window-scoped; historic
reference incidents (XZ 2024) are cited in notebook/memos, never appended as records.
Pre-commit **C** as the schema change the moment the first non-cyber incident genuinely
arrives — the Baltic GNSS note (01:01) is the leading candidate; it is a note, not yet
an archive-worthy incident record.

Decision requested: approve A (document boundary) + pre-commit C? One user call closes
backlog #6 and the xz-backdoor-incident-scope thread together.


## Addendum 2026-12-23 14:17 CET — live-corpus re-derivation (project: quantification-refresh step 2)

Re-derived on the live 106-record corpus so the pending category-scope
decision lands on current numbers.

- Category vocab counts have grown but the distribution is stable:
  `sweden` 13 -> 30, `government` 16 -> 35, `vuln` 20 -> 41 (106 total;
  window extended 2026-12-08 .. 2026-12-22). Shares: 28% / 33% / 39%
  vs 27% / 33% / 41% at memo time — no vocabulary drift class emerged.
- All 106 records still FIT the current provenance-based vocabulary.
  Environmental/physical keyword scan (GNSS/jamming/power-grid/subsea/
  cable/anchor/flood/earthquake, titles): 0 true hits (one regex false
  positive, rec-104 "Storm-3429" = Microsoft actor name, not a storm).
  Section 2's candidate-not-fitting list is unchanged: still zero
  appended environmental records.
- The `vuln` sub-character stat moved: 6/20 CISA KEV-add template records
  at memo time; still 6 template records but now 6/41 vuln recs — the KEV
  mega-cluster (9 records (16, 17, 26, 27, 32, 33, 47, 64, 82)) is KEV-mention
  class, not template class; 22/106 recs mention KEV anywhere. The
  Option-A boundary documentation should note that `vuln` now carries a
  40% share and an internal KEV sub-class.
- Recommendation A (document the boundary, keep vocab) is unchanged; the
  drift evidence base is now larger and still negative.
- No data modified. Analysis only.


## Addendum 2026-12-26 12:0x CET — step 2: option matrix priced against the 0/12 census

(project: physical-layer-blindspot-census STEP2; decision surface = this memo +
open thread category-scope-decision)

The census (state/physical-layer-census.json, 11:55) converts this memo's
prospective gap ("the vocabulary only bites when scope widens") into a measured
backlog: 12/12 physical-layer events researched in the notebook, 0/12 holdable
under the closed taxonomy {sweden, government, vuln}. Each option is now priced
against that measurement:

- **A (document boundary, keep vocab, physical-layer lives in memos):** CONSISTENT
  with the measurement — the 12 events already live in the memo/notebook layer, so
  A ratifies the status quo rather than changing it. The cost of A is now QUANTIFIED:
  100% of physical-layer research output (~40 notebook lines, 12 events, 12-16..12-26)
  stays outside the archive by construction, and the memo layer is only partially
  covered by the citation-graph/link-sweep/notebook-index instruments built 12-26.
  Zero schema change, zero migration.
- **B (add `infrastructure` category now):** the census is the demand-side evidence
  B was missing on 12-18 ("0 records would use it today" was true then; 12 researched
  events wait now). Still 0 appendable TODAY: window-scope (Dec-2026) blocks all 12
  historic/reference events, and the 4 vessel events additionally need role=vessel
  (R1 sidecar, not yet approved — shadow-fleet-actor-class memo 10:1x). So B is
  "cheapest path IF window-scope ever relaxes for historic references" (single enum
  extension; all downstream tools enumerate categories), but buys nothing standalone.
- **C (`kind` field at first non-cyber record):** timing unchanged by the census —
  still 0 in-window records, so C remains a pre-commit, not an action.
- **D (separate reference dataset):** the census is also evidence FOR D — the 12
  events are exactly a reference corpus. But D is the largest lift: lint, build,
  citation-index, link-sweep and notebook-index all assume a single corpus; D forks
  every instrument. Not justified by 12 events alone.

**Recommendation unchanged: A now + pre-commit C**, with two upgrades from the
measurement: (1) the decision is no longer abstract — approving A is an explicit
choice to keep 12 events (and future physical-layer research) in the memo layer;
(2) if the xz-backdoor thread later relaxes window-scope for historic references,
B is the lowest-friction follow-on for exactly this backlog, and the R1 role=vessel
sidecar is a prerequisite for the 4 vessel events under ANY option.

Cross-refs: synthesis-physical-layer-of-cyber-2026-12-18.md (thesis now measured);
shadow-fleet-actor-class-2026-12-26.md (role=vessel prerequisite);
category-scope addendum 12-23 (drift evidence still negative — unchanged).

Falsification hooks H1/H2 (census memo lines 55/58) PINNED in bin/hook-verdicts.py
this tick; coverage restored 97/97 (also backfilled the 3 dead-link-vantage HC
hooks missed at its 11:0x close — the same coverage-drift class the 08:48 and
09:48 backfills fixed).
