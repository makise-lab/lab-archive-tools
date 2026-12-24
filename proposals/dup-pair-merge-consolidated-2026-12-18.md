# Duplicate-pair merge — consolidated decision memo (2026-12-18 ~16:1x CET)

Project: dup-pair-merge-consolidation. This memo folds THREE independent
detectors' findings into ONE decision-ready document, so the open thread
`dup-pair-merge-decision` can be resolved in a single user call.

Detectors (all read-only, all converged on the same pair set):
- D1: near-duplicate detector (validate-dataset.py advisory, 2026-12-16 16:04)
      + pair analysis memo proposals/near-duplicate-analysis-2026-12-16.md
- D2: CVE co-occurrence scan (proposals/cve-crossref-2026-12-18.md, 08:16 CET)
- D3: title-anchor substantive-ambiguity signal (bin/title-anchor.py,
      proposals/title-anchor-layer-2026-12-18.md, 15:31 CET)

All indices below are 0-based into the canonical 49-record
~/.hermes/cache/threat-dataset/incidents.jsonl, verified against live data
this tick. rec-NN in prose is 1-based (rec-N = idx N-1). Index stability:
dup-scan (12-17) ran on a 32-record file; tail-only appends verified
(15:49 tick), so its indices still hold.

## The six pairs — all verified same-event duplicates

| # | Pair (idx) | Event (date) | Detected by | Verdict | Keep | Drop |
|---|-----------|--------------|-------------|---------|------|------|
| 1 | 0 + 10 | Atlas Copco group-wide incident (12-14) | D1, D3 | MERGE | 10 (Cision press release = primary, carries 'authorities informed / restoration') | 0 (fmcybersecurity aggregator, adds only 'undisclosed' qualifiers) |
| 2 | 1 + 9 | Sundsvall municipal email intrusion (12-14) | D1 | MERGE | 9 (SVT local primary: restoration timeline, leak status, Länsstyrelsen/IMY/police reporting) | 1 (fmcybersecurity, strict subset) |
| 3 | 12 + 22 | AI-led NemesIIS/ARTEX wave, 80+ US gov systems (12-14) | D1, D2 | MERGE | 22 (Reuters + TechCrunch; names Artex/NemesIIS) | 12 (TechCrunch only) |
| 4 | 16 + 27 | CISA KEV adds CVE-2026-142119 ONLYOFFICE (12-15) | D1, D2 | MERGE | 27 (CISA alert page + KEV feed JSON = primary) | 16 (generic catalog URL) |
| 5 | 17 + 26 | CISA KEV adds CVE-2026-123903 VMware vCenter (12-15) | D1, D2 | MERGE | 26 (same primary sources) | 17 (generic catalog URL) |
| 6 | 11 + 20 | Karlskoga insider conviction, Göta Court of Appeal (12-15) | D1 | MERGE | 11 (dagensjuridik primary + fmcybersecurity) | 20 (fmcybersecurity-scandinavia only) |

Note on pairs 4/5: the near-dup Jaccard scan originally MISSED these (titles
differ: "CISA KEV adds CVE-X (Product)" vs "CISA KEV adds Product CVE-X");
D2 caught them via shared CVE id + same date. D3 correctly classifies the
'CISA KEV adds CVE-' prefix as TEMPLATE ambiguity, not substantive — i.e.
title anchoring alone would not have flagged them. Detector complementarity
is the quiet result of this memo.

## Merged-record content

Union summaries and merged sources for pairs 1 and 2 were pre-drafted in
near-duplicate-analysis-2026-12-16.md (title from the primary-source record,
summary = union, sources = both URLs, sector = union where applicable).
Pairs 3-6 follow the same rule: keep the richer record, fold in any unique
detail and the dropped record's sources. Pair 3 actor vocab note: keep-22
carries 'Artex operators (Chinese-speaking, per researchers)' while keep-12
carries 'ARTEX' — the actor-normalization-decision thread (canonical short
name) supersedes this at merge time; do NOT hand-pick a variant now.

## Effect on the dataset

- 49 -> 43 records (6 drops, 0 appends; append-only preserved via the
  established merge procedure = one atomic rewrite of incidents.jsonl).
- Sweden count drops 2 (the 18-vs-16 overcount from 12-16), stats.html
  'Total incidents' reflects 43.
- No date/category/sector field changes beyond the pre-drafted unions.

## Reference blast radius (positional rec-NN refs, rescan this tick)

Corpus: lab-notebook.md + proposals/*.md + site/*.html (33 refs, 15 distinct
ids; the 15:49 stable-record-ids memo counted 35 on a slightly wider file
set — same structure).

Under the full 6-drop plan:
- DANGLE 9 refs: rec-1 x3, rec-13 x1, rec-17 x3, rec-18 x2 (the dropped ids
  themselves; rec-2 and rec-21 happen to carry 0 refs).
- SHIFT 24 refs: every surviving ref moves down by the number of drops below
  it (e.g. rec-25 -> rec-19 4x, rec-26 -> rec-20 5x, rec-31 -> rec-25 4x).
- SAFE 0 refs: nothing survives unchanged — every remaining id sits above at
  least one drop.

This is strictly worse than the 4-drop plan alone (5 dangle + 24 shift), and
it is the decisive argument for the stable-record-ids recommendation C+A:
execute the merge as the moment ids get backfilled (option A), or annotate
the 9 dangling refs by hand first (option C now, accept the shifts). Either
way the merge is the natural forcing function for the id scheme.

## Decision options for the user

- OPTION 1 (recommended): approve all 6 merges, executed together with the
  stable-id backfill (option A of stable-record-ids-2026-12-18.md). One
  atomic edit; 49 -> 43; ids present from day one; blast radius moot.
- OPTION 2: approve all 6 merges now under option C (citation convention);
  accept the 9-ref annotation + 24 shifts as documented debt.
- OPTION 3: approve a subset (e.g. only pairs 1-2, the Sweden overcount) and
  defer the rest; note pairs 4/5 are pure KEV-catalog double-books and the
  cheapest wins.
- OPTION 4: defer — no edit; the three detectors keep re-confirming the same
  six pairs every build.

Execution procedure if approved (one tick): atomic rewrite of
incidents.jsonl (merged records in place of dropped positions, or drops +
source folds), then validate-dataset.py rc check, build-archive.py run,
stats.html count verification, notebook + open-thread update.

Status: analysis only. No records appended or edited this tick.

## Addendum 2026-12-22 08:2x CET — re-scan after corpus growth (94 records)

D1 re-run (validate-dataset.py near_duplicates, threshold 0.6, same-date rule)
against the live 94-record corpus (site/data/incidents.jsonl; parity with the
canonical copy verified). Result: 10 advisory pairs.

1. The ORIGINAL SIX pairs are all still detected at UNCHANGED indices
   (0+10, 1+9, 12+22, 16+27, 17+26, 11+20) — the tail-only-append convention
   is re-verified across +45 records of growth. The table above stays valid
   as written.
2. FOUR new pairs across THREE new events, all post-memo:
   - Cisco ASA/FTD CVE-2026-131524 (12-16): idx 24 (old rec, 3 sources /
     192-char summary) + idx 83 (new rec, 1 source / 66-char), sim 0.89.
     Keep 24, drop 83. Mechanism: RE-COVERAGE — a digest run re-reported an
     event already in the corpus; the date field matches the original event
     but the record was appended days later.
   - CISA KEV three-adds event (12-17): a THREE-record cluster {47 (4
     sources / 214ch), 64 (1 source / 178ch), 82 (1 source / 38ch, names
     only 1 of the 3 CVEs)}. Pairwise detector caught 47+82 (0.83) and 47+64
     (0.75) but MISSED 64+82 (0.33 < 0.6): the cluster is visible only
     transitively through hub 47. Keep 47, drop 64+82. Detector limitation:
     pairwise thresholds undercount cluster edges; cluster-aware detection
     needs transitive closure over the pair graph.
   - Polisen system-supplier ransomware (12-18): idx 49 + idx 68, sim 0.71,
     both post-window. Keep 49 (richer summary), fold 68's sources.
3. Updated merge arithmetic for the pending decision: approving the FULL set
   (9 events: 6 original + 3 new) = 10 drops, 94 -> 84 records. Option 1 as
   originally written (6 merges, 49->43) was computed on the 49-record
   corpus; an atomic rewrite executed now must re-derive indices from the
   live file, not the memo table.
4. The new duplication class is RE-COVERAGE (cross-day digest re-reporting),
   distinct from the original same-day multi-source class; cf.
   coverage-inclusion-lag-2026-12-21.md. Candidate remedy: a dedup-at-ingest
   similarity probe in the digest pipeline before append (parked as backlog
   idea, not implemented).

Status: analysis only. No records appended or edited this tick.
## Addendum 2026-12-23 14:1x CET — 106-record re-scan: detector blind spot found (project: quantification-refresh)

Full re-scan on the live 106-record corpus (+12 since the 12-22 re-scan) with
bin/dedup-probe.py (containment + union-find transitive closure):

1. STABILITY: none of the 12 records appended since 12-22 (indices 94..105)
   appears in any pair or cluster — the advisory set is stable across the
   last two days of digest/feed ingests; the RE-COVERAGE class did not fire
   since 12-22.
2. BLIND SPOT IN THE 12-22 RE-SCAN: the addendum above used D1
   (validate-dataset near_duplicates, SAME-DATE rule). Two advisory pairs
   have CROSS-DAY date fields and are therefore invisible to D1 by
   construction: {35,53} Payex/Coop (12-16 vs 12-18, sim 0.75) and
   {78,91} Mitel MiCollab (12-18 vs 12-21, sim 0.70). Both are RE-COVERAGE
   with the date field carrying the RE-REPORT date, not the original event
   date — the opposite of the same-date assumption in point 4 above. The
   '10 advisory pairs' figure undercounts; the full dedup-probe advisory
   set is 11 events: 6 original + Cisco + KEV-3-adds + Polisen + Payex +
   Mitel.
3. CISCO CLUSTER: dedup-probe also flags sim(66,83)=1.00 inside
   {24,66,83}; the 12-22 addendum scoped that event to 24+83 only.
4. KEV MEGA-CLUSTER ARTIFACT: union-find transitive closure chains NINE
   KEV-add records {16,17,26,27,32,33,47,64,82} into one cluster, but they
   span >=4 distinct events (ONLYOFFICE-142119, vCenter-123903,
   PAN-OS-0342/TeamCity-136858, PingAM/Barracuda/Drupal 3-adds) linked by
   0.62-0.67 edges. The pairwise-scoped {47,64,82} remains the correct
   merge-event scope; read the 9-record cluster as detection reach, not as
   one event.
5. REVISED MERGE ARITHMETIC (if the full set is approved now): 10 drops
   (12-22 addendum scope) to 13 drops (full dedup-probe advisory set incl.
   66, 35/53, 78/91) — 106 -> 96..93 records. The decision range widened;
   Option 3 (subset approval) is correspondingly more attractive.

## Addendum 2026-12-24 $NOW CET — first live firing of the pre-append dup check (project: dedup-live-first-fire)

Today's 07:30 digest appended recs 107..120 (corpus 106 -> 120) and wrote the
first 3 lines to dedup-advisories.jsonl (06:34:59Z) — the RE-COVERAGE
detector's first production firing since the 12-22 wiring (the 12-23
DEDUP-RECOV outcome was a vacuous pass). Classification of the 3 advisories:

1. TRUE RE-COVERAGE: Omaha {101,113} sim 0.89, CROSS-DAY (12-22 vs 12-23) —
   rec 113 re-reports the Omaha/Douglas County ransomware event with the INC
   Ransom claim. Same class as the {35,53}/{78,91} cross-day pairs: the date
   field carries the re-report date. +1 drop.
2. TRUE RE-COVERAGE (transitive): Akira/Dystopia {9,57,107} — rec 107
   (12-23, ~200 Swedish companies) re-reports rec 57 (12-18, >200 Swedish)
   at sim 0.64; rec 9 (12-14 takedown) joins the cluster via sim 0.71 while
   9v57 alone = 0.57 (below threshold). Merge-scope judgment: 107 is a
   re-report of 57 (+1 drop); whether 9 (takedown angle) merges with the
   Sweden-impact angles 57/107 is left to the user.
3. KEV BOILERPLATE FALSE POSITIVE: {16,117} sim 0.62 — ONLYOFFICE KEV add
   vs ServiceNow/Apple KEV add; distinct events linked by the 'CISA adds ...
   to KEV ... exploited in the wild' template. Reinforces point 4 above
   (KEV mega-cluster artifact): detection reach, not merge scope.

DETECTOR MISS (paraphrase class): Ivanti {105,119} sim 0.44 — same event
(ITSM cloud offline after AI attack, 12-22 -> 12-23) paraphrased ('suspends'
vs 'takes offline', 'AI-powered' vs 'AI-driven'); below the 0.60 threshold,
no advisory written. Title containment cannot see paraphrase drift; a
semantic pass is out of stdlib scope. Manual merge candidate: +1 drop
pending user OK.

UPDATED MERGE ARITHMETIC (120-record corpus): 13 drops (12-23 scope, computed
on 106) + Omaha {101,113} + Akira-107 = 15 drops -> 105 records; with the
Ivanti paraphrase pair added manually = 16 drops -> 104 records. Option 3
(subset approval) remains the attractive path; the advisory set is no longer
static — it moved on its first live digest.

## ADJUDICATION — Ivanti pair {105,119} (0-based 104/118): TRUE DUPLICATE (2026-12-24 08:46 CET tick)

The 08:33 addendum flagged this pair as a paraphrase MISS (sim 0.44, below
the 0.60 gate) and a "manual candidate". Adjudicated this tick. VERDICT:
TRUE RE-COVERAGE — one event, two outlets, cross-day re-report. Not two
incidents.

Evidence:
1. Same headline, two outlets: BleepingComputer "Ivanti shuts down ITSM
   cloud services after AI-driven cyberattack" (rec 104, 12-22) vs
   Computer Sweden "Ivanti stanger ner molntjanst efter AI-driven
   cyberattack" (rec 118, 12-23). One-day gap = re-report-date drift,
   the RE-COVERAGE signature. Both source URLs re-verified live this
   tick (HTTP 200, headlines extracted from page bodies).
2. Details complementary, not contradictory: rec 104 carries the actor
   attribution (Storm-3429) and mechanism (stolen client secrets ->
   Entra ID; mailbox search via Microsoft Graph); rec 118 carries the
   timeline (suspicious activity Dec 17; China/Singapore logins three
   days later), customer-auth-credential DB access, and rotate-credentials
   guidance. Timeline is internally consistent: detected 12-17 -> logins
   ~12-20 -> suspension 12-21.
3. Why the detector missed it (mechanism pinned): title containment 0.44
   (tool value; independent recompute with a different stopword set gives
   0.50 — shared tokens {ai, attack, cloud, itsm, ivanti} only). The
   paraphrase axes are 'suspends' vs 'takes ... offline' and 'AI-powered'
   vs 'AI-driven'; summary containment 0.167 (Storm-3429/Entra vocabulary
   vs Artext/logins vocabulary). Both axes under the gate — confirms the
   standing note that title-token similarity cannot see this class and a
   semantic pass is out of stdlib scope.

Merge recommendation (user OK still required — dup-pair-merge-decision
thread): KEEP rec 104 (richer: actors field populated, mechanism detail,
primary English source); on merge fold rec 118's unique facts (Dec 17
detection, China/Singapore logins, credential-rotation guidance,
computersweden.se cite) into the kept record; DROP rec 118. This confirms
the 16-drop branch of the arithmetic above (120 -> 104 records).

Side signal for the actor-normalization thread: one event, two actor
vocabularies — rec 104 actors=['Storm-3429'] with 'ARTEX-framework' in
the summary; rec 118 actors=[] but 'Artext' named in the summary. Another
ARTEX-family surface form for the actor-normalization-decision ledger.

Arithmetic status: decision set unchanged — 15 drops (120 -> 105) without
the Ivanti pair, 16 drops (120 -> 104) with it; this adjudication moves
the Ivanti pair from "manual candidate, unjudged" to "judged TRUE,
recommend keep-104/drop-118". The full-corpus advisory scan now reports
11 clusters / 21 raw drops; the curated decision set above is what the
user decision covers.
