# Corpus enrichment readiness — step 1 census (2026-12-23)

Project: corpus-enrichment-readiness (seeded 15:3x CET tick).
Goal: quantify and prioritize enrichment candidates for incidents.jsonl gaps
(missing actors / countries) so a single user OK unblocks a batch edit.
Step 1 = read-only live census. Corpus: 106 recs, window 2026-12-08..2026-12-22.

## Headline

88/106 records carry at least one gap (66 no-actors, 22 no-countries, 11 both),
BUT the gaps are not one problem — they split cleanly by category, and the
majority are STRUCTURAL, not extraction failures:

| category | n  | no-actors | no-countries | both |
|----------|----|-----------|--------------|------|
| vuln     | 41 | 27        | 22           | 11   |
| sweden   | 30 | 22        | 0            | 0    |
| government | 35 | 17      | 0            | 0    |

1. **no-countries is 100% vuln-class (22/22).** For global CVE advisories
   (KEV adds, NemesIIS worm scale, SAP NetWeaver) the country axis is arguably
   ill-defined, not missing. Only 1/22 country-gap recs names a country in
   title/summary. Enrichment here would invent data, not recover it.

2. **no-actors splits into two very different populations:**
   - vuln-class (27): empty actors may be semantically CORRECT — a CVE
     advisory has no attacker by default. Filling these would re-introduce the
     role contamination the actor-vocab census measured (24/38 strings are
     non-attackers; proposals/actor-variant-census-2026-12-23.md).
   - non-vuln (39: sweden 22 + government 17): victim-org incidents where an
     actor-like entity usually exists. 19/39 titles carry an org-like proper
     name → roughly half are recoverable from the record's OWN title alone;
     the rest need the `sources` URLs re-read (read-only, no schema change).

3. **Not ingestion immaturity.** Gap rate is flat across the window:
   pre-12-15 8/13 (61%) vs 12-15+ 58/93 (62%) no-actors. This is a stable
   property of the digest prompt's field policy, not an early-days artifact.

## Implication for the pending decisions

Enrichment is NOT a single batch edit. It decomposes into three class-specific
operations, and operation (b) below depends on the actor-roles lane (R1/R2/R3):

- (a) vuln-class countries: recommend NO enrichment; instead consider a
  convention note ("countries = affected-jurisdiction, omit when global") —
  rides category-scope-decision or sector-vocabulary-decision.
- (b) vuln-class actors: DO NOT fill blindly. Role-tag first (victim/vendor/
  discoverer/attacker), else the 83%-drift finding gets worse. Rides
  actor-normalization-census (R1 sidecar is the zero-rewrite vehicle).
- (c) non-vuln actors (39 recs): the only clean enrichment target. ~19
  recoverable from titles now; remainder needs source re-reads. This is the
  batch a single user OK could unblock.

## Next steps

- step 2: for the 39 non-vuln actors-gap recs, attempt title-based org
  extraction + spot-check 5 against their `sources` URLs (read-only); produce
  a candidate table (rec index, proposed actor, evidence, confidence).
- step 3: decision-ready memo — batch-edit plan + blast radius (positional-ref
  instability per stable-record-ids memo: 83% of rec-NN refs disturbed by a
  rewrite; enrichment edits should ride the same atomic-edit lane as the
  dup-pair merge if both are approved).

Definition of done: memo delivered + decision recorded in open_threads;
implementation only on user approval.