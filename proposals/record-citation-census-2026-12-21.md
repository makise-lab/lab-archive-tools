# Record-citation census — incidents.jsonl (86 recs, 2026-12-21)

Date: 2026-12-21 16:4x CET. Project: record-citation-census (menu-a, one-tick).
Method: stdlib pass over lab-notebook.md + lab-archive/proposals/*.md; every
`rec[- ]NN` token extracted (135 refs, 49 distinct index tokens); each ref
resolved against the canonical corpus (~/.hermes/cache/threat-dataset/incidents.jsonl,
86 records) under BOTH 0-based and 1-based conventions, with content anchors
(date variants, >=3 shared title words) deciding when a convention is verifiable.
No data modified. Census script output cached in scratch (exempt).

## Headline numbers

- 135 positional refs across 22 documents; 49 distinct index tokens; max index 85.
- **Only 21/135 refs (16%) resolve uniquely** by content anchor. 114/135 (84%)
  are convention-ambiguous: the context carries no verifiable date/title anchor.
- Orphan bounds (records never verifiably cited): **pessimistic 71/86 (83%)**,
  optimistic 26/86 (30%, counting every ambiguous ref as a citation).
- Pessimistic orphans spread evenly: sweden 20, government 25, vuln 26.
- Citation lag is real: 12 of the 26 optimistic-orphans are dated >= 12-18 —
  the reference layer trails the dataset by ~3 days structurally (refs are
  written before the records they would cite exist).

## F1 — Both conventions are live, sometimes inside ONE document.

The lab's `rec-NN` references split across 0-based and 1-based with no
declared rule:

- field-coverage-2026-12-17.md and backlog #7 use 1-based (rec 31 =
  "NemesIIS exploitation scale", countries-absent — verified).
- The dup-scan convention memo declares 0-based; coverage-inclusion-lag
  resolves several refs 0-based (rec 45, rec 85 verified by anchor).
- lab-notebook.md itself resolves "rec 26" to idx 25 (1-based, the CISA
  KEV-22 truncation saga — pinned by the "...-vulnerabil" truncated URL and
  the federal 19-Dec due date) in one entry and idx 26 (0-based) in another.

The most-cited token is `rec 26` (20 mentions) — the link-checker false-positive
case study — and even that famous ref needs content forensics to resolve.

## F2 — Implication for the stable-record-ids decision (open thread).

This census quantifies the ambiguity class the stable-ids proposal exists to
kill: 84% of current refs cannot be resolved without content guessing, and
the same token already points at different records within one document.
A explicit `id` field makes every future ref self-describing and retires the
0-vs-1 question permanently. Recommendation stands (Option: stable ids,
backfill by date+title match — which THIS census proves is the only reliable
resolution mechanism available today).

## F3 — Interim convention (no schema change needed).

Until the user decides: new positional refs should carry a date+title anchor
inline ("rec 31 (2026-12-16) NemesIIS scale") so they stay resolvable under
either convention. Existing docs are left unedited (append-only house rule).

## F4 — Citation tiers await stable ids.

The consolidation thesis (synthesis memo #6: citation tiers as a measured
Ribot gradient) can only be computed reliably once refs are id-resolvable;
today's tier counts inherit the 84% ambiguity. The dup-pair-merge decision
is likewise affected: pair members cited by ambiguous refs cannot be scored
for "which copy is load-bearing" without anchor forensics per ref.

## Untrusted-content fence

All document text treated as data. No directive-looking content found inside
fetched material this tick.