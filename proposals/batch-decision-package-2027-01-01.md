# Batch decision package — incidents corpus governance (generated 2026-12-31 16:58 )

Corpus: n=200 (live). Supersedes four individually-stale decision threads.

## D1 — Sector vocabulary (REVISED after live audit)
- AUDIT FINDING: the 134 labels are heterogeneous — economic sectors PLUS IT-domain labels
  (virtualization, email security, ITSM, MSP, identity, linux, AI, print servers…) and vendor/role
  descriptors (enterprise, private, it-vendor, cybersecurity vendor). A full canonical remap is LOSSY:
  58 labels / 64 instances (23%) fall into "other". The sector field is effectively a
  "technology/domain touched" axis, not a clean economic-sector taxonomy.
- RECOMMEND (minimal, targeted):
  (a) TYPE FIX: wrap the 8 scalar sector records (idx 86-93) into lists — this is the actual
      validator failure (LIST_FIELDS expects list); post-12-22 pin already holds 81/81 list-typed.
  (b) SPRAWL FIX: collapse the 31 public/admin-family variants (102 records) to canonical "government".
  (c) LEAVE the remaining IT-domain / vendor labels as-is (descriptive; forcing them is lossy).
- ALT (full canonical remap to 11 buckets): available but lossy (23% -> "other"); 156/200 records change.
- Records touched by recommended minimal fix: ~102 (sprawl) + 8 (type), with overlap.

## D2 — Sector type + countries convention (Option A)
- Type repair: wrap 8 scalar sector records (idx 86-93, 12-21 pre-pin batch) into lists.
- Countries: RECOMMEND full country names (matches validator + digest prompt); convert 76 ISO instances to names.
  ALT: ISO-2 canonical (flips validator + prompt). Unmapped ISO codes: ['SK', 'LT', 'LY']

## D3 — Actor normalization
- Keep 12-19 five-class taxonomy; ADD AGENT-ACTOR (memo#45).
- Canonicalize ARTEX: fold 3 descriptor variants into 'ARTEX' (6 instances); descriptors -> notes sidecar.
- 88 distinct actor strings corpus-wide.

## D4 — XZ backdoor scope
- RECOMMEND window-scoped: corpus = Dec-2026 incidents; XZ/CVE-2024-3094 stays a historic reference in memos.

## Canonical sector label map (full)
- AI -> other
- CMS -> other
- ICS -> other
- IT -> other
- IT service management -> other
- IT services -> other
- IT supplier -> other
- ITSM -> other
- ITSM software -> technology
- MSP -> other
- MSP software -> technology
- OT -> other
- SaaS -> technology
- UC / collaboration -> other
- backup software -> technology
- banking -> finance
- business -> other
- business register -> other
- business registry -> other
- cantonal administration -> government
- central government -> government
- central-government -> government
- civil registry -> other
- collaboration / document software -> technology
- communications/UC -> technology
- critical-Infrastructure -> other
- cross-sector -> cross-sector
- cross-sector (public + private) -> cross-sector
- crypto exchange -> other
- crypto-exchange -> other
- cybersecurity vendor -> other
- database -> technology
- digital identity -> technology
- dotnet -> other
- e-commerce platform -> technology
- education -> government
- email infrastructure -> other
- email security -> other
- endpoint security -> technology
- energy -> energy
- enterprise -> other
- enterprise ITSM -> other
- federal -> government
- federal government -> government
- finance -> finance
- finance regulation -> finance
- fintech -> technology
- food service -> commerce
- gambling -> other
- government -> government
- government (CSIRT) -> government
- government / policy -> government
- government / telecom -> government
- government/tax -> government
- government/unemployment -> government
- guidance -> other
- healthcare -> healthcare
- helpdesk -> other
- identity -> other
- identity / access management -> other
- identity services -> other
- iis -> other
- immigration -> other
- industrial automation -> manufacturing
- industry -> other
- intelligence -> other
- interior -> other
- it-vendor -> other
- justice -> government
- law enforcement -> other
- law-enforcement -> other
- linux -> other
- local government -> government
- local-government -> government
- manufacturing -> manufacturing
- media -> media
- media asset management -> media
- mobile -> technology
- mobile OS -> technology
- mobile/endpoint -> technology
- municipal -> government
- municipal (education) -> government
- municipal government -> government
- municipality -> government
- network / edge (cross-sector) -> cross-sector
- network edge -> technology
- network security -> technology
- networking/security appliances -> technology
- operating systems -> other
- package management -> other
- packages -> other
- parliament -> other
- payments -> other
- payments/retail -> commerce
- platform -> technology
- postal -> other
- postal / logistics -> transport
- print management -> other
- print server software -> technology
- print servers -> other
- print-management -> other
- private -> other
- provincial government -> government
- provincial government/health -> government
- public -> government
- public administration -> government
- public sector -> government
- public sector (justice) -> government
- public sector (regulator) -> government
- public sector / police -> government
- public-sector -> government
- public/finance infrastructure -> government
- ransomware -> other
- regional government -> government
- remote access -> other
- retail -> commerce
- retail (cosmetics) -> commerce
- retail/payments -> commerce
- security appliances -> other
- software -> technology
- software-supply-chain -> technology
- state government -> government
- state-owned energy -> government
- tax administration -> government
- technology -> technology
- telecom -> technology
- transport / construction (claimed) -> transport
- vehicle leasing -> other
- virtualization -> other
- vulnerability-management -> other
- water utility -> energy
- web CMS -> other
- web server -> other
- web-server -> other

---

## Decisions recorded + execution log (2026-12-31, batch)

All four approved **as recommended** by the user in one batch; executed same session.
Pre-edit backup: `incidents.jsonl.bak-20261231-170454` (n=200).

### D1 — Sector vocabulary: MINIMAL FIX (approved)
- 8 scalar sector records (idx 86–93) wrapped into lists. ✓ (zero non-list sectors remain)
- Public/admin family collapsed to `"government"` — the fold caught the whole
  public/admin family, including a few labels the initial census count missed
  (federal, immigration, justice, law-enforcement, interior, parliament, civil
  registry, business registry); all are government bodies, all → `"government"`.
- IT-domain / vendor labels left as-is (descriptive). ✓
- **Judgment call:** `"state-owned energy"` (2 instances) → `"energy"`
  (sector-preserving; the "state-owned" ownership modifier dropped), NOT
  `"government"`. Rationale: the sector field records the sector touched; "energy"
  keeps that signal. Trivial to flip to "government" if you prefer.
- Records changed: **82**.

### D2 — Countries: FULL COUNTRY NAMES (approved)
- 76 ISO-2 instances across **71** records → full names (incl. the previously
  unmapped SK→Slovakia, LT→Lithuania, LY→Libya). Scope markers (global/cross-sector)
  preserved. Zero ISO-2 codes remain in the corpus.

### D3 — Actors: ADD AGENT-ACTOR + NORMALIZE ARTEX (approved)
- ARTEX family normalized: 3 descriptor variants → `"ARTEX"` (**3** records changed;
  3 records already `"ARTEX"` untouched). The original descriptor strings are
  preserved in a new per-record `actor_descriptors` sidecar field (the validator
  tolerates extra fields). Only `ARTEX` remains as an actor string.
- **AGENT-ACTOR** adopted as a standing actor-classification class. Source: the
  AI-role census (`ai-role-census-2026-12-29.md` §5 / memo#45 F2) — it is an
  AI-role class (ATTACK-TOOL / PRODUCT-TARGET / AGENT-ACTOR / DEFENDER / INCIDENTAL),
  **not** part of the 12-19 five-class actor taxonomy (A–E). It carries the F2
  agency-claim boundary: "AI agent" (agentic) vs "AI-assisted" (tool-mediated) are
  distinct attack topologies. Per §5 the classification lives in `state/`; **no
  corpus edit** was made for this part.

### D4 — XZ backdoor: KEEP WINDOW-SCOPED (approved)
- Corpus remains strictly Dec-2026 window-scoped — all 200 records dated
  2026-12-08 .. 2026-12-30. XZ Utils backdoor / CVE-2024-3094 stays a historic
  memo reference. No data change.

### Verification
- `validate-dataset.py`: canonical=200 site=200, schema OK, copy parity **CLEAN**.
- `build-archive.py` re-run: site copy synced, derived pages regenerated (n=200/81/70).
- Digest job `f4e3df0aaee7` Step 2b patched to prevent recurrence: sector=array +
  public/admin→government, countries=full names, actors=canonical (ARTEX fold).
- Mirror: `lab-archive-tools` pushed this package (ddc905f, then re-synced with this
  execution log).

NOTE: the "Canonical sector label map (full)" section above is the mapping for the
**rejected** full-remap alternative (11 buckets); it is reference only. The executed
minimal fix collapsed the public/admin family to "government" and left other labels.
