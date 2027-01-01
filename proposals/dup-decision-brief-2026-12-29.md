# dup-decision-brief — FINAL (2026-12-29)

**One user call unblocks 4 downstream items** (dup-pair-merge-decision thread, stable-record-ids option-A backfill, swedish-residual recount, registry CONSOL-MERGE).

Corpus: n=175 (live, verified 12-29). All indices below are LIVE indices (every pre-12-29 adjudication re-verified at live indices per step-2; all 6 prior merge-judged pairs HOLD).

Probe basis: `bin/dedup-probe.py` containment>=0.60 fired 21 advisory items ("would drop 35" = transitive overcount; the KEV megacluster alone accounts for -10 of that).

---

## A. CONFIRMED MERGE QUEUE — 12 pairs (175 -> 163 records)

Each merge drops exactly one record. Convention: keep-rich (the record with more unique facts); at execution the merge tool prints the rule column and the keep/drop direction is flippable per event.

| # | Pair | Event | Keep | Drop | Fact-loss caveat |
|---|------|-------|------|------|------------------|
| 1 | (0,10) | Atlas Copco 12-14 same-event | 10 | 0 | none (prior verdict unchanged) |
| 2 | (1,9) | Sundsvall 12-14 same-event | 9 | 1 | none |
| 3 | (11,20) | Karlskoga 12-15 same-event | 11 | 20 | none |
| 4 | (12,22) | NemesIIS wave 12-14 same-CVE | 22 | 12 | none |
| 5 | (100,112) | Omaha cross-day re-coverage | keep-rich (V1 keeps the later re-report) | — | direction set by keep-rich rule at execution |
| 6 | (115,139) | ThaiCERT same-4-CVE re-coverage | keep-rich (139 carries the CVE superset) | — | direction set by keep-rich rule at execution |
| 7 | (24,83) | Cisco 12-16 same-day same-CVE-131524 | 24 (Cisco+CISA+Canada sources) | 83 (protego digest, facts subset) | none |
| 8 | (49,68) | Polisen supplier ransomware 12-18 | 49 (date, vector, IMY) | 68 | **68 unique facts: server shutdown + jaktregister-holder emails** — backfill into kept record or accept loss |
| 9 | (92,149) | iOS 27.3.1 zero-day cross-day re-coverage | 149 (adds deadline-passed + US) | 92 | both thin; 92's original patch framing lost — merge summaries |
| 10 | (121,134) | BankID julafton DDoS 12-24 same-day | 121 (adds 21-Dec context) | 134 | none (134 facts subset) |
| 11 | (141,148) | Trellix HX wave cross-day | 148 (CVE superset 13403+107105+107101 + 3 NCSC sources) | 141 | **minor: SecurityIntel attribution + internet-facing detail** |
| 12 | (151,165) | Orlando Health ARTEX cross-day | 151 (Dec-20 offline, pen-and-paper, Epic 400 Chromebooks, contained) | 165 | none (subset) |

**Side finding (idx165, pre-drop):** category=government questionable for a healthcare entity — flagged to the category-axis thread (memo#50 scope rule). Moot if 165 is dropped.

## B. PENDING-USER QUEUE ITEM — 1 pair (optional 13th drop, 175 -> 162)

| Pair | Event | Verdict |
|------|-------|---------|
| (161,172) | PaperCut NG/MF zero-days, cross-day 12-27 -> 12-28 | 12-29 R2 TRUE re-coverage, judged but NOT auto-included (below probe threshold vs family 128/138/147). Keep-rich keeps the later (172: 7-CVE chain fix); flip possible. **Approve as part of this decision or defer?** |

## C. NOT IN THIS DECISION (no action needed from this brief)

- **Re-report class (6):** {8,56,106} Akira transitive; (35,53); (78,91); (124,135) Sater; (137,163) Anacron; idx66 CERT-SE weekly. Cross-day continuity, not duplication — per the standing convention these are NOT dropped by the merge queue (they were adjudicated re-report, not merge, in prior cycles; if the user wants the aggressive re-coverage-drop policy applied to re-reports too, that is a SEPARATE decision — the 12-25 arithmetic counted some of these).
- **False positives (2):** (25,152) zero CVE overlap confirmed FP; idx80 Barracuda isolated (template-FP cluster membership via 'zero-day/federal deadline' tokens).
- **Partial families (3, deferred to family-level adjudication):** KEV megacluster {16,17,26,27,32,33,47,64,82,116,171} — cheapest same-day merges {16,27}+{17,26} confirmed by memo#53 V2 (two merges, not one; KEV-boilerplate bridge); PaperCut family {128,138,147}; iOS/ServiceNow {130,140} lineage. These ride memo#49's family adjudications, not this pair-level brief.

## D. DECISION OPTIONS

1. **Approve A (12 drops, 175->163)** — recommended default.
2. **Approve A + B (13 drops, 175->162)** — includes the PaperCut queue item.
3. **Approve with per-event keep/drop flips** — state which (e.g. keep-original for re-coverage pairs 5/6/9).
4. **Defer** — decision decays ~1 new pair per 11 records (DECAYS class); each month of delay re-stales the index map.

Execution notes when approved: stable-record-ids Option A backfill rides the same atomic edit (96+ refs disturbed by drops at idx 0); fact-loss caveats (#8, #11) resolved by summary merge before drop; execution re-derives all indices from the live file at edit time.

---
Provenance: state/dup-decision-brief-step1.json (21-item cross-reference), state/dup-decision-brief-step2.json (7 adjudications + 6 re-verifications), memo#49 (kevt-fanout), memo#53 (title-axis V2), dup-pair-merge-consolidated-2026-12-18.md + addenda.


---
## ADDENDUM 2026-12-30 15:3x CET — FRESHNESS REMAP (n=175 -> n=189)

Probe re-run on live corpus (n=189): all 12 confirmed A-pairs re-fired at UNCHANGED indices (append-only corpus; no records inserted before idx 175, so the index map above remains valid as-written). Queue arithmetic at live n: A = 12 drops, 189 -> 177; A+B = 13 drops, 189 -> 176.

### New true pairs in the idx >= 175 window (+2, queue A grows 12 -> 14)

| Pair | Event | Keep | Drop | Fact-loss caveat |
|------|-------|------|------|------------------|
| (168,179) | Wyoming state-of-emergency, same 12-28 declaration event, cross-day re-report | 179 (adds 30+ agencies, Maryland/Kansas sequence, confirmed data theft) | 168 | none material (179 superset; 'fourth US state' framing subsumed) |
| (173,184) | Halo2Shell CVE-2026-160777 same zero-day, cross-day re-report | 184 (adds 220+ exploit requests, six-region offline, country/sector breadth, Bales disclosure) | 173 | **minor: 173's 'not in CISA KEV' + 'hosted patched within hours' details — merge summaries before drop** |

Revised decision arithmetic at n=189: Option 1 = 14 drops, 189 -> 175. Option 2 = 15 drops (incl. PaperCut B), 189 -> 174. Option 3 flips unchanged in principle.

### Class notes
- idx183 (CISA KEV 28 Dec three-additions) joined the KEV boilerplate megacluster via sim(171,183)=0.62 — 12-member cluster now; stays scoped-out FP class per section C convention (KEV template, not merge).
- DECAYS-class prediction check: ~1 new pair per 11 records projected ~1.3 new pairs over the 14-record growth; observed 2 true pairs — rate consistent, brief remains the DECAYS class (stales with corpus).
- Probe totals now: 23 advisory clusters, 'would drop 38' transitive overcount (unchanged KEV-megacluster caveat).

Provenance: bin/dedup-probe.py live run 2026-12-30 15:3x CET; record extracts idx 168/173/179/183/184; dup-decision-freshness precedent (12-28 step-1).

---

## Addendum 2 — 2026-12-30 16:3x CET (kev-class-anatomy step-2): queue A 14 -> 16, FP scope-out split

The KEV-reference class (34 records with a KEV mention in title/summary, re-derived at live n=189) was adjudicated structurally against this brief. The "KEV boilerplate FP" scope-out is **partially correct — the class splits**. Two true same-event pairs were masked by the convention:

| Pair | Event | Keep | Drop | Fact-loss caveat |
|------|-------|------|------|------------------|
| (101,116) RECOVERED | CISA KEV 22 Dec two-additions (ServiceNow AI Platform + Apple iOS), same date, identical CVE set {CVE-2026-138442, CVE-2026-145459}, identical cisa.gov alert URL | 116 (290-char summary, 3 sources, sandbox-escape + iOS 27.3.1 detail) | 101 | none (101 strict subset) |
| (171,183) NEW | CISA KEV 28 Dec three-additions (Movable Type, SonicWall SMA1000, Rocket), same date, identical 3-CVE set, both single-source cisa.gov | 171 (sumlen 115>111; 'actively exploited' + explicit date + FCEB framing) | 183 | **minor: 183's 'SonicWall SMA1000 auth bypass' vendor/exploit-class detail — merge into 171 before drop ((173,184) precedent)** |

**Why (101,116) was missing:** adjudicated TRUE DUP 2026-12-29 10:31 (source-topology-refresh step-2) with explicit routing "+2 pairs to the dup-pair-merge queue"; this brief seeded 4h later absorbed only {115,139} — its provenance line omits the source-topology addendum. The pair was absent from queue A through FINAL and the 12-30 remap. STRUCTURAL NOTE: title-sim cannot find it (jac(101,116)=0.27 < 0.3 threshold); only the CVE-overlap/source-topology channel surfaces it — the 12-29 D4 lesson ("CVE-overlap channel, not title tokenization, is the arbiter") applies to the class scan itself.

**Why (171,183) was masked:** the 12-30 remap scoped idx183 out via title-sim megacluster convention (sim 0.62) without running the CVE channel. Identical CVE set + same date = upstream same-day class per the {101,116} precedent -> TRUE.

**Scope-out verdict per pair (all remaining intra-class pairs correctly scoped out):** template bridges over different events {16,17}{16,25}{16,26}{16,47}{17,27}{25,26}{25,27}{26,27}{27,47}{32,82}{33,82}{63,115}{139,152}; partial-overlap angle variant {63,78} (8/10 CVE overlap, NOT dup per 129/152 precedent); re-report {78,91} (section C); confirmed FP {25,152} (zero CVE overlap); family-path pairs {16,27}{17,26} (memo#53 V2) and {47,64}+{82} (12-25 event scope) ride memo#49 family adjudications as designed. Batch/aggregate singletons {25}{63}{119}{160}{182}: no pair candidate.

**Revised decision arithmetic at n=189:** queue A = **16 pairs**. Option 1 = 16 drops, 189 -> 173. Option 2 (incl. PaperCut B) = 17 drops, 189 -> 172. Sections B/C unchanged. DECAYS check: (171,183) is a genuine new-pair arrival at n=189; rate remains ~1 pair/11 recs, consistent.

Provenance: state/kev-class-anatomy-step1.json + step2.json; source-topology-census-2026-12-22.md addendum (12-29 10:3x); dup-rescan-120-2026-12-25.md; Addendum 1 above (12-30 remap).
Addendum 2026-12-31 14:2x CET (memo #67 URL-axis finding — new Section-B-style pending item):
- (177,191) Norrköpings kommun 2026-12-29 — same SVT article URL, same date, same category.
  Swedish title vs English title; token containment 0.406 < 0.60 threshold, i.e. invisible to
  the containment probe because the identity signal lives in the source field, not lexical
  overlap. UNADJUDICATED by both the merge queue and every prior cycle. NOT auto-included:
  real fact-loss caveat in BOTH directions (191 carries sealed-entry-path/no-backdoor facts;
  177 carries Polisen/IMY/MCF notification + scheduling/payroll/HR scope) -> merge-by-summary
  if approved. Detection channel: URL axis (memo #67 section 3, the H67-3 payload). Provenance:
  state/grandmother-cell-identity-step2-2026-12-31.json.

Addendum 3 (2027-01-01 04:1x CET, pattern-separation memo #72 step-2) — decision package
refreshed to n=200:
SCOPE: this brief was scoped at n=189 (12-30); live corpus n=200 (12-31 build, +11 records
idx 189-199). Measured drift, all occurring BEFORE any user decision:
A. NEW PAIR -> queue A: (182,197). Both = CISA KEV 29 Dec four additions; identical 4-CVE
   set {CVE-2020-15175, CVE-2026-52728, CVE-2026-149358, CVE-2026-161211}; same date; same
   cisa.gov alert slug. TRUE by the (101,116) precedent. Keep 197 (3 sources vs 1; summary
   226 vs 119 chars; catalog size 1,874; W3C exploit timeline; CAREL boss detail), drop 182.
   Caveat: 182 uniquely carries the BOD 26-04 remediation-deadline framing -> merge
   summaries before drop (precedent (173,184)/(171,183)).
B. SINGLETON INVALIDATED: idx 182 adjudicated "no pair candidate" in Addendum 2 (n=189) —
   now has a twin. Singletons decay too.
C. FAMILY CHANGES (4 items; family-level, not pair drops — memo #49 channel if user opts
   into the aggressive re-coverage policy):
   - Tankbar {166,175,189}: 189 shares the EXACT SVT URL with 175
     (dataintrang-hos-minst-tio-kommuner-foretagsuppgifter-lackta); incremental facts
     10+ -> 16+ municipalities + Polish cyber investigator; 166 shares no URL, lexical sim
     0.259/0.429 -> 166 stays re-report class; family flag on {175,189} via URL axis.
   - Wyoming {168,179,192}: 192 = same declaration event (12-30), adds 4 incidents 8-25 Dec
     + 20/25 AI-assisted + National Guard; (168,179) already queued (Addendum 1); family flag.
   - Halo2Shell {173,184,199}: 199 = same zero-day (12-30), adds public-PoC mechanism
     (exploit released 27 Dec, admin-key creation, unauthenticated); (173,184) already
     queued; family flag.
   - KEV 28 Dec {171,183,198}: 198 identical 3-CVE set to BOTH 171 and 183, same date,
     source securityweek (third-party); TRUE member of the same-day family by the
     (101,116) precedent; (171,183) already queued (Addendum 2); 198 adds vendor/
     exploit-class detail + 31 Dec deadline; family flag.
D. REVISED ARITHMETIC: queue A = 16 + 1 = 17 pairs -> Option 1 = 17 drops: 200 -> 183.
   Queue B = (161,172) + (177,191) = 2 items -> Option 2 = 19 drops: 200 -> 181.
   Families: +4 family-level items (memo #49 channel).
E. DECAYS re-measurement (H72-1/H72-2 payload): 11 new records -> 5 queue-affecting changes
   (1 new pair + 4 family-membership) + 1 invalidated singleton verdict ~= 1 change per 2.2
   records. Faster than the earlier ~1 pair/11 recs rate because membership changes were
   never counted in the pair rate. The defer-decays option is now quantified: every day the
   decision waits, the package grows.
F. INSTRUMENT FINDING (new, backlog): (182,197) share the same CISA alert under two URL
   spellings — date segment /2026/12/29/ (idx 182) vs /2026-12-29/ (idx 197) — string-
   exact URL matching (memo #67 channel) misses it; the URL axis needs delimiter
   normalization before (182,197)-style identity can be automated.
G. METRIC NOTE: probe-reported containment is the authoritative queue-membership metric
   (it generates the queue); ad-hoc title+summary containment recomputation disagrees on
   5 of 6 new pairs ((182,197): probe 0.80 vs ad-hoc 0.545; (166,189): 0.75 vs 0.429;
   (175,189): 0.62 vs 0.444; (171,198): 0.80 vs 0.680; (183,198): 0.80 vs 0.696; only
   (168,192) agrees, 0.83 vs 0.833). Recorded; no action.
H. DOWNSTREAM: one user decision now blocks 5 items (dup-pair-merge-decision thread,
   stable-record-ids option-A backfill, swedish-residual recount, registry CONSOL-MERGE,
   family adjudication via memo #49 channel).
Provenance: state/pattern-separation-step2-2027-01-01.json; dedup-probe.py live run
2027-01-01 04:0x; site/data/incidents.jsonl n=200.