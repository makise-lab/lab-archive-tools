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

---

## Step 2 addendum — candidate table + spot-checks (2026-12-23 ~15:5x CET)

Method: automated leading-proper-noun extraction over the 39 non-vuln actors-gap
recs, then a manual curation pass against each record's own title+summary
(read-only, zero external fetches except the 5 spot-checks below).

### Candidate classification (39 recs)

| class | n | meaning |
|-------|---|---------|
| A | 26 | org recoverable from the title's leading proper name (Atlas Copco x3, Sundsvall x2, BankID x2, Karlskoga, Sjöbo, Oskarshamn, Nykvarn, Payex, Retain24, Orlen, AEAT, DWP, SPF Finance, Home Affairs Dept, ReEmployCT, Apohem, Caia Cosmetics, Holy Greens, US DOJ, US State Dept, DG Trésor, Omaha+Douglas County) |
| B | 5 | recoverable only after summary curation (rec 20 court-vs-municipality; 49/68 Polisen victim vs unnamed supplier; 61 MIOSS; 62 three named councils) |
| R | 4 | role-ambiguous: the named entity is the REPORTER/publisher, not a victim org (18 IMY, 44 Supo, 96 CERT-SE, 98 IMY). Filling these untagged re-creates the 83%-drift role contamination the actor-vocab census measured |
| C | 4 | genuinely need source re-reads: 14 (K-ETA operator unnamed), 45 (Korean regulator + banks unnamed), 59 (multi-entity cluster rec), 75 (Libyan telecom unnamed) |

Revision of the step-1 estimate: "19/39 title-recoverable" was conservative —
it counted title-leading names only. With summary-assisted curation the
recoverable set is 31/39 (A+B); 4 more are recoverable but need role tags
(R); only 4/39 truly require external re-reads.

### Spot-checks (5, read-only)

- rec 0 Atlas Copco — fmcybersecurity.com OK, org string present: PASS
- rec 38 Orlen — reuters.com 401 (bot-wall class, known); ALT source
  live.euronext.com OK, 'orlen' present: PASS via alt
- rec 62 Cambridgeshire councils — theregister.com OK, 'Cambridgeshire' present: PASS
- rec 88 SPF Finance — eurotoday.org OK, 'SPF Finance' present: PASS
- rec 90 ReEmployCT — portal.ct.gov OK, 'ReEmployCT' present: PASS

5/5 confirmed (one via alternate source). Extraction quality is sufficient for
a batch-edit proposal; no spot-check falsified a candidate.

### New finding — detector blind spot #2 (re-coverage, low lexical overlap)

Recs {86, 95} are the SAME BankID DDoS event (12-21, 14:19-14:55 window in
both summaries) reported from two facets: "national digital ID disruption"
vs "Swedish logins down 36 minutes". Title+summary Jaccard = 0.176 — far
below the 0.60 containment threshold, so NEITHER the same-date rule nor the
pairwise scan can see it. The 14:1x quantification-refresh rescan reported
"0 new dups among appended recs 94..105" — rec 95 is in that range, so the
claim held only for the detectors it ran. This is a THIRD re-coverage class
(distinct from {35,53}/{78,91} which sat at sim 0.70-0.75): same-event pairs
whose facets share almost no vocabulary. Detection would need an
event-anchor feature (date + time window + shared entity), not string
similarity. Handed to the dup-pair-merge thread (user-gated); no registry
flip (CONSOL-MERGE is event-driven and blocked on that thread anyway).

### Merge-order interaction

Five known/advisory pairs sit ENTIRELY inside the 39-rec gap set: {0,10},
{1,9}, {11,20}, {49,68}, {86,95}. If the dup-pair merge is approved and
executed FIRST, the enrichment batch shrinks 39 -> 34 and 5 candidate rows
disappear. Sequencing note for the step-3 memo: merge-then-enrich, same
atomic-edit lane as stable-record-ids (positional refs disturbed either way).

### Next step

step 3 (decision-ready memo): batch-edit plan for the 30 A+B candidates
(role-tagged per R1 sidecar convention), blast radius under the revised
13-drop merge plan, and the C-class re-read shortlist.
