# Category-axis census — memo#50 (control case for the schema-drift thread)

Date: 2026-12-29 12:4x CET. Corpus: incidents.jsonl live n=175. Baselines: 12-16 historical snapshot
(mirror git blob 5717732, n=18) and step-1 census (state/category-axis-census-step1.json).
Project: category-axis-census (steps 1-3). This memo is FINAL.

## Framing: why this field did not drift

Every other schema axis has been censused and all drift: sector (59->112 distinct labels, 4 conflated
axes), countries (ISO share 76%->49%, 9 countries with dual spellings), actors (83.6% of strings carry
drift artifacts, role contamination dominant). The category field is the CONTROL CASE: 3 labels
{vuln 70, government 53, sweden 52}, scalar form, 100% coverage, ZERO drift across 19 dates and 157
records of growth. The contrast is diagnostic: drift tracks fields whose labels are free-text
descriptions of open-world content (what sector? which country? who acted?); category is a closed
choice set the digest prompt effectively fixes. Vocabulary saturation is a property of the PROMPT,
not the corpus.

## Findings

### F1 (step-1, restated): category=sweden is 1:1 derivable from countries — by convention, not construction
All 52 category=sweden records carry SE/Sweden in countries, and all 52 SE-carrying records are
category=sweden (perfect both directions, re-verified at n=175 in step-2: 0 exceptions either way).
The derivability is maintained by the digest convention, not enforced by any tool — a future prompt
change could break it silently.

### F2 (step-2, NEW): the scope rule is event-centeredness, not mention
One boundary case exists: idx 67 (NemesIIS wave, 12-18) mentions Sweden in content ("CERT-SE
assesses the three flaws as common in Swedish systems", cert.se source) but is category=vuln with
empty countries. This is CORRECT under the observed convention: the event is global (Trend Micro,
US DOJ, UK councils) and Sweden enters only as an assessor's observation. The convention is
"label sweden for Sweden-CENTERED events", not "label sweden for Sweden-mentioning events". The
1:1 derivability of F1 holds because the convention scopes countries to the event's own footprint.

### F3 (step-2): category does not partition the CVE fan-out structure — the mega-cluster is MIXED
The 30-record CVE mega-chain (memo#49, hub CVE-2026-142748) contains 26 vuln + 4 government records
({12,22,43,62} — the same records flagged in step-1 F4). Category is NOT event-invariant across the
upstream class: government-sector records inherit vuln-class CVEs through the NemesIIS/ARTEX wave.
The 6 other clusters (n=2..7) are category-homogeneous. Implication for the dup-pair-merge thread:
category can never be a grouping key; containment/CVE-overlap remains the only arbitrator, exactly
as D4 concluded.

### F4 (step-2): all 9 vuln-without-CVE records are correctly labeled
Adjudicated individually: PaperCut x4 {128,138,147,161} (undisclosed zero-days — no CVE exists by
construction; 4/4 are known re-coverage family members), Ivanti x2 {104,118} (AI-driven ITSM attack,
no CVE assigned), Vercel 105 (malicious skills, not a CVE), Orlando Health 151 (ARTEX attack),
Coinbase 164 (fund-drain exploit, unpatched platform). category=vuln denotes vulnerability CLASS,
not CVE presence; the field is honest, and 4/9 members sit in a known dup family — category alone
cannot arbitrate dups (step-1 F3 confirmed at adjudication level).

### F5 (step-2, historical): zero-drift verified against the only available snapshot
The 12-16 mirror-repo snapshot (n=18) carries the identical closed vocabulary {vuln 8, sweden 6,
government 4}, all scalar str. The 3-label set has been closed since the first archived corpus
state. Caveat: state/vocab-drift-history.jsonl (403 rows) never tracked the category field (0
mentions) — the zero-drift claim rests on direct censuses, not the drift tooling; the drift gate has
been blind to this axis by construction.

## Falsification hooks (pinned at source)

- **H50-1** (standing): the category vocabulary stays closed at exactly {vuln, government, sweden},
  scalar form. FALSIFIES if any future digest batch introduces a 4th label, a list-form category,
  or an empty category. Baseline: n=175 zero exceptions + 12-16 snapshot identical.
- **H50-2** (standing): the category=sweden <-> SE-in-countries 1:1 holds in both directions on every
  append, with the F2 event-centeredness scope rule (mention-only records stay unlabeled). FALSIFIES
  on any directional break; a future batch labeling a mention-only record sweden REFINES the scope
  rule rather than falsifying F1.

## Verdict for the schema-drift threads

The category axis contributes NOTHING to the sector-vocabulary-decision (no conflation, no drift to
normalize) but strengthens the actor-normalization thread's composition argument by contrast: closed
choice sets survive growth, open description sets do not. The control-case framing is the memo's
main deliverable — drift is a prompt property, and the only schema axis with a closed prompt-fixed
vocabulary is the only one that never moved.

Build: see notebook line (rc). Memo series index addendum appended. Mirror synced.