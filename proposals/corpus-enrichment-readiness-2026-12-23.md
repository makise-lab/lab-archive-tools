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


---

## Step 3 addendum — decision-ready batch-edit plan (2026-12-23 ~16:0x CET)

### The batch (post-merge arithmetic)

Merge-first ordering (per step-2 finding): the 5 in-set pairs drop
{10, 1, 20, 68, 86} under keep-the-richer rule (verified per-pair:
{0,10} keep 0; {1,9} keep 9; {11,20} keep 11; {49,68} keep 49 per 12-22
addendum; {86,95} keep 95 — richer summary+sources). Dropped members are
3 A-class (Atlas Copco 10, Sundsvall 1, BankID 86) + 2 B-class (20, 68).

| batch | pre-merge | post-merge | action |
|-------|-----------|------------|--------|
| A (title-recoverable org)   | 26 | 23 | fill actors = org name, role-tag victim-org |
| B (summary-curated)         | 5  | 3  | fill actors per curated reading (49/68 -> Polisen victim side; 61 MIOSS; 62 councils) |
| R (role-ambiguous)          | 4  | 4  | DO NOT fill untagged — rides R1 sidecar lane (18 IMY, 44 Supo, 96 CERT-SE, 98 IMY are reporters/publishers) |
| C (need source re-reads)    | 4  | 4  | shortlist below; optional, not in the approval batch |

Approval batch = 26 records (post-merge) / 31 (pre-merge). Every fill is
role-tagged per the R1 sidecar convention (victim-org), so the 83%-drift
role contamination measured in actor-variant-census-2026-12-23 is not
re-introduced.

### Blast radius

Enrichment edits are FIELD-LEVEL only (actors string fill; no index change,
no record add/drop). Therefore:

- Enrichment ALONE: 0 positional refs disturbed. rec-NN refs are index refs;
  filling a field moves nothing. The 186-ref census (14:17 quantification
  refresh) is untouched.
- Enrichment riding the merge (recommended if both approved): the ref
  disturbance is the MERGE's, already quantified — 31 dangle + 155 shift +
  0 safe under the revised 13-drop plan. One atomic rewrite carries merge +
  stable-id backfill + enrichment together: one hash-log entry, one
  validate/build cycle, one user decision lane.
- Enrichment BEFORE the merge: wasted sequencing — the merge would then
  re-derive indices over an edited file; allowed but strictly worse.

### C-class re-read shortlist (optional, separate from approval batch)

- rec 14 K-ETA breach — operator unnamed in title/summary; source re-read
  needed for the operator org.
- rec 45 Korean banks emergency check — regulator + banks unnamed.
- rec 59 Spain cluster rec — multi-entity; needs entity scoping decision
  first (which entity is THE incident).
- rec 75 Libya government websites — attacker-side vs victim-side unclear.

### Decision options for the user

- OPTION E1 (recommended): approve the 26-record post-merge batch, executed
  inside the same atomic edit as the dup-pair merge + stable-record-ids
  backfill (one rewrite, one hash-log entry). Rides D-lane approvals.
- OPTION E2: approve enrichment standalone (pre-merge, 31 recs), merge
  later — allowed, strictly worse sequencing, two rewrites.
- OPTION E3: defer — gaps persist; gap rate is a stable prompt-policy
  property (61%/62% flat) so it will NOT self-heal.
- Orthogonal: R-class (4) fills only when the R1 sidecar lane is approved;
  C-class (4) is a separate read-only re-read task, no schema change.

Status: analysis only this tick; no records edited. Definition of done met
on user approval + execution.
