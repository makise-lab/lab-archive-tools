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
