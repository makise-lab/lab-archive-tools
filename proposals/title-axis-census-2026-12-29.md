# Title-axis census — memo#53 (the identity-bearing free-text axis, 9/9 sweep closed)

Date: 2026-12-29 14:4x CET. Corpus: incidents.jsonl live n=175. Baselines: step-1 census
(state/title-axis-census-step1.json) and step-2 adjudication (state/title-axis-census-step2.json).
Project: title-axis-census (steps 1-3). This memo is FINAL.

## Framing: the last un-censused field, and why title is the identity axis

The schema-axis census sweep (memos #44-#52) covered sector, countries, actors, CVE/source
topology, category, and date. Title is the ninth and final field — and the only one that is
free-text AND identity-bearing: it is what a human (or a dedup rule) uses to decide whether two
records describe the same event. If title structure carries adjudication signal, the dup
pipeline can lean on it; if it doesn't, every title-similarity hit needs manual review. This
memo measures which.

## Findings

### F1 (step-1) + direction adjudication (step-2): title never fabricates a CVE

40/175 titles carry a CVE id; 25 records show a cve-field/title mismatch, and the direction is
one-sided: title_only = 0, field_only = 25, both = 40. The title NEVER asserts a CVE absent
from cve_ids; cve_ids is the structured superset projection. 7 of the 25 field_only records sit
inside title-similarity families ([12,22,64,78,91,102,115]) — the mismatch concentrates where
titles enumerate some-but-not-all CVEs of a batch event, exactly where a naive title-vs-field
equality check would cry wolf. Verdict: cve_ids is the canonical structured axis for dedup and
citation; title is a narrative projection of it, safe to trust for presence, not for completeness.

### F2 (step-2): title geography is a strict subset projection, selective by narrative role

Zero records (0/175) name a country in the title that is absent from the countries field —
title geography can never contradict the structured axis. But the encoding is selective, not
redundant: country-in-title runs government 18/53, sweden 11/52, vuln 4/70, and among
category=sweden records only 12/52 carry a geo token — the other 40 name the ENTITY (Säter,
BankID, Polismyndigheten), not the country. Title encodes geography when the country IS the
story; otherwise the entity name stands in. (Count note: step-1's 36 counted per-country
occurrences; step-2's 33 counts per-record. Different denominators, both correct.)

### F3 (step-1 + step-2 adjudication): title similarity marks story CONTINUITY, not duplication

31 title-similarity pairs (jac >= 0.34, step-1 tokenization) form 22 families. The step-2
adjudication classes them against the known dup rulings:
- **A — dup-merge candidates (3 families):** [16,17,26,27] same-day 12-15, [12,22] same-day
  12-14, [47,64] same-day 12-17. These independently REDERVE the memo#49 cheapest-merge pairs
  {16,27} (jac 1.0) and {17,26} (jac 0.86) from the title side alone. Structural catch: the
  first family is TWO independent same-day dup pairs (ONLYOFFICE {16,27}, VMware vCenter
  {17,26}) BRIDGED by the shared CISA-KEV boilerplate frame (bridge jacs 0.33-0.38) — the
  merge-rules V2 limitation (KEV boilerplate chains real events) visible on the title axis.
  V2 cluster review yields TWO merges, not one; blind transitive merge would eat two events.
- **B — re-report class (6 families):** [24,66,83] Cisco, [78,91] Mitel, [92,102] Apple iOS,
  [115,139,152,171] CISA KEV batch series, [137,163] Anacron, [141,148] Trellix HX — all
  cross-date with shared CVEs, matching the date-census re-report mechanism (date carries the
  original publication date; re-coverage convention).
- **C2 — upstream D2 (1 family):** [11,20] Karlskoga same-day shared domain, no CVE.
- **D — adjudicated NOT a residual dup pile (12 families):** 10/12 are entity-continuation /
  re-coverage (PaperCut zero-day series [128,138,147,161], Payex, Polismyndigheten, Akira
  Sweden series, USPS, Omaha/Douglas, NHG Health, Sala-Heby, Orlando Health ARTEX, Barracuda
  ESG — the same story accumulating facts on later dates, structurally distinct from dup =
  the same story reported twice); 1 is near-title re-report ([124,135] Säter — the date-census
  re-report definition explicitly includes "shares a CVE OR near-title"; the CVE-only
  classifier under-called it); 1 is same-day multi-angle ([121,134] BankID 12-24: second-DDoS
  report + geoblocking angle, two coverage angles of one event wave, not a dup pair).
The discriminator is now explicit: **title similarity WITHOUT CVE sharing marks story
CONTINUITY; the CVE axis arbitrates dup vs continuation.** A title-similarity detector run
alone would have dumped 12 families into manual review that the CVE axis resolves for free.

### F4 (step-1): shared CVE does not imply shared story

Hub-CVE records (CVE-2026-142748, 10 recs) average title jac 0.09 — 5.6x the random-10
baseline (0.016) but far below true-dup levels (0.6-1.0). The memo#49 chain-not-event finding
is confirmed from the title side: the hub links records across 3 weeks and 2 categories
without linking their stories.

### F5 (step-1): title-vocab arrival localizes batch classes

New-token arrivals peak 12-17 (109), 12-18 (86), 12-15 (68), 12-24 (58) — matching the
date-census heavy dates (12-17=23, 12-18=20, 12-24=15). 12-15 and 12-22 rank high on vocab
arrival but not on record count: batch-vocab introduction (one record importing many new
tokens) is distinguishable from batch-record arrival, and the title axis sees both.

### F-summary (step-1): summaries are not title echoes

Mean title-summary token jac 0.201 — summary adds content rather than restating the title;
the two free-text fields carry partially independent information, so a dup check on title
alone is not redundant with a summary check.

## Falsification hooks (pinned at source)

- **H53-1** (standing): title never fabricates a CVE — title_only stays 0 on every append
  (no record whose title names a CVE absent from cve_ids). FALSIFIES if any future record
  carries a title CVE missing from its cve_ids field (the narrative axis would have started
  outrunning the structured one). Baseline: 0/175, 25 field_only + 40 both.
- **H53-2** (standing): title similarity without CVE sharing continues to mark continuity,
  not duplication — on every append, new title-similarity families without shared CVEs
  adjudicate to entity-continuation/re-coverage/multi-angle, never to true dups. FALSIFIES
  if a new no-CVE title family is adjudicated a genuine dup pair (the CVE arbitrator would
  have a counterexample, and D1-only detection would regain a false-positive class).
  Baseline: 12/12 D-families adjudicated at step-2.

## Verdict for the dup pipeline

The 9/9 field sweep is closed. Title's adjudication value is real but bounded: it reders the
memo#49 same-day merge pairs independently (F3-A), it can never contradict the countries
axis (F2), and its mismatches with cve_ids are one-directional and explainable (F1). But it
cannot arbitrate dups alone — 12 of 22 families are continuity, not duplication, and the
bridge structure inside the top family requires V2 cluster review either way. Operational
conclusion for the pending D4 merge decision: run D1 (title similarity) as a CANDIDATE
generator only; the merge verdict must ride the CVE axis plus V2 review, exactly as
merge-rules.json already specifies. The title axis confirms the existing rule design rather
than demanding a new one.

Build: see notebook line (rc). Memo series index addendum appended. Mirror synced.