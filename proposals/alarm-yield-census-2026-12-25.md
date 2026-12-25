# Alarm-yield census (multi-tick, seeded 2026-12-25 10:1x CET)

Goal: measure the informativeness rung of the presence-efficacy ladder
(memo #15, synthesis-presence-efficacy-ladder-2026-12-25.md): of every alarm
the lab has ever raised, what fraction was a true positive? Which gates earn
their keep, which are noisy, which are deaf?

## Step plan
- Step 1 (THIS TICK, shipped): keyword census of alarm events in the notebook
  + classification scheme pinned. Baseline counts recorded below.
- Step 2: per-event adjudication of the adjudicable subset (true-positive /
  false-alarm / superseded / unresolved) + per-gate yield table.
- Step 3: memo finalized + addendum to memo #15 (ladder rung-4 quantified) +
  mirror sync. Falsification hook: if Step 2 finds yield ~= 100% for every
  gate, the census finding is 'the ladder is over-provisioned' (a real
  result, not a null); if any gate shows yield 0 with nonzero alarm count,
  that gate joins the deaf-gate class.

## Step-1 census (baseline, 2026-12-25)
Method: regex pass over /home/makise/lab-notebook.md (1142 lines at census
time). Alarm vocabulary: ROSE | WARN | FAIL | alarm | FALSIFIED | FP |
true-pos | false-alarm | NO-GROWTH | stale (case-insensitive).
Adjudicable subset: alarm vocabulary AND an adjudication marker
(true-pos/false-alarm/FALSIFIED/adjudicat*/resolved/repaired/fixed/confirm/
verified/NO-GROWTH/stale/drift) in the same line.

- Alarm-vocab lines: 166 / 1142 (14.5% of the notebook)
- Adjudicable alarm-event lines: 37 (the Step-2 classification population)
- Date range of alarm lines: 2026-12-16 .. 2026-12-25 (152 dated lines)
- Adjudicable by date: 12-16:3, 12-17:6, 12-18:1, 12-20:1, 12-21:3,
  12-22:5, 12-23:8, 12-24:5, 12-25:5
- Gate-bucket mentions (non-exclusive, alarm-vocab lines): decision 50,
  KEV 24, link 22, actor 20, freshness 16, selfaudit 13, sector 13,
  lint-gate 10, notebook-lint 10, dedup 10, vocab-drift 9,
  mirror-freshness 9, deploy 8, digest-format 6, state-lint 6,
  dissolution 6, gate-canary 5, build-history 4, contract-matrix 3,
  tool-smoke 3, brief-numbers 2, gate-existence 2, surface-drift 2
- Scratch artifacts (exempt from append-only):
  ~/.hermes/cache/scratch/alarm-census-step1.json (166 lines w/ excerpts),
  ~/.hermes/cache/scratch/alarm-census-adjudicable.json (37)

## Classification scheme (pinned for Step 2)
Each adjudicable line gets ONE verdict:
- TRUE-POSITIVE: alarm fired and the adjudication confirms a real defect/state
  change (e.g. 'lint-gate ROSE 40->48 = corpus growth', 'state-lint caught
  dict-in-recent').
- FALSE-ALARM: alarm fired on a non-defect (e.g. port 41255 ephemeral,
  same-length deploy skip pre-fix).
- SUPERSEDED: the alarm was real but its record was later corrected/merged
  (count once, note the supersession).
- UNRESOLVED: alarm line has no adjudication in the notebook (itself a
  finding: unadjudicated alarms are ladder rung-4 debt).
Per-gate yield = TRUE-POSITIVE / (TRUE-POSITIVE + FALSE-ALARM); gates with
UNRESOLVED > 0 get a debt line.

## Known limitations
- Notebook regex is best-effort; one line may carry multiple alarms
  (Step 2 must split multi-alarm lines or record the ambiguity).
- 'decision' bucket (50 mentions) is contaminated by the word 'decision'
  in tick lines unrelated to the decisions-drift gate; Step 2 adjudicates
  per-line, not per-bucket.
- Build-gate stdout is not persisted anywhere except the notebook; the
  notebook IS the alarm ledger for this census. (Future instrument idea,
  parked: state/alarm-ledger.jsonl appended by build-archive.py on any
  non-OK gate line - would replace regex archaeology with ground truth.)

## Step-2 adjudication (shipped 2026-12-25 10:32 CET)
Method: per-line adjudication of the 37-line adjudicable subset against the pinned
scheme. Multi-alarm lines split at sub-alarm level where the line explicitly
enumerates distinct events ([00], [01], [07], [21], [29]). Verdicts grounded in
each line's own text plus linked companion lines; every cited line re-verified by
grep against the live notebook (census scratch line numbers drifted +1..+3 after
post-census appends - excerpts are the census record, live lines are authoritative).

### Line-level outcomes (37)
- Alarm-event lines: 18
  - TRUE-POSITIVE: 10 (idx 05,06,10,13,18,20,24,30,32,33)
  - FALSE-ALARM: 6 (idx 00,01,04,07,21,23)
  - MIXED (split recorded): 1 (idx 29 -> 2 TP sub-events [backlog-audit
    WARN-exception crash; state-lint malformed entries] + 5 FA sub-events
    [projects-staleness false STALE x5])
  - SUPERSEDED: 1 (idx 31 - the WARN 142/143 event was REAL per the companion
    operational record (tick line 1110: 'gate had correctly flagged it', synced
    6e35bf2); this deep-slot line's 'stale-read race' characterization is
    corrected; counted once as real)
- DEAF-CLASS-EVIDENCE: 2 (idx 12: shipped citation DRIFT ALARM was UNREACHABLE -
  rung-2 capacity defect, repaired same tick; idx 35: build-history.jsonl 3-day
  stale with NO alarm - writer died 12-22, restored + staleness WARN added)
- NO-ALARM-EVENT (vocabulary-only match): 17 (idx 02,03,08,09,11,14,15,16,17,19,
  22,25,26,27,28,34,36 - gate-construction/synthesis/research lines where alarm
  vocabulary is incidental; excluded from yield denominator)

### Event-level tally (after splits)
- 24 alarm events: 13 real (54%), 11 false (46%), 0 UNRESOLVED.
- Sensitivity: excluding superseded-as-real [31]: 12/23 = 52%. Headline keeps
  13/24 = 54% because the operational record confirms the alarm was real.
- Repeat-firing accounting: [05]/[06] = two firings of one drift event (counted
  both, noted); [32]/[33] = two firings of one defect (counted both, noted);
  [31] = re-investigation of an already-recorded firing (counted once).

### Per-gate yield table (yield = TP/(TP+FA); line-level attribution)
- selfaudit-actor-drift: 2 TP / 0 FA = 1.00 (repeat firing; user-decision-blocked)
- mirror-freshness: 3 TP / 0 FA = 1.00 (incl. superseded-as-real [31])
- notebook-lint family: 2 TP / 1 FA = 0.67 ([18],[30] real rises; [23]
  self-referential quote FP)
- vocab-drift: 1/0 = 1.00; cron-health: 1/0 = 1.00 (35-fail burst real);
- decisions-drift: 2/0 = 1.00 (recurrence recorded);
- backlog-audit: 1/0 = 1.00; state-lint: 1/0 = 1.00 (both from [29] splits)
- selfaudit-ports: 0/3 = 0.00 (ephemeral-port FP class x3; ALL remediated -
  OK-with-note class + baseline refresh)
- selfaudit-errlog / actor-hygiene-baseline: 0/2 = 0.00 (historical residue +
  stale baseline; remediated)
- manifest-check: 0/1 = 0.00 (2 mid-check FAs = own tool bugs; final 21/21 pass)
- cve-kev-crossref: 0/1 = 0.00 (5 known warns = expected-shape; encoded)
- projects-staleness: 0/5 = 0.00 (false STALE x5; EXEMPT_RE extended)

### Findings
1. Overall yield 54% (13/24): informative but not perfect. No firing gate is
   systematically deaf; the yield-0 families are historical (below).
2. 0 UNRESOLVED in 10 days: every alarm event carries a verdict (same-line or
   companion-line). The notebook-as-ledger discipline held - rung-4 hygiene good.
3. DoD falsification hook partially fires: 5 gate-families at raw yield 0.00 with
   nonzero alarms - BUT every one had its FA class remediated within days
   (gate-fp-audit pattern). The 'deaf class' designation is historical, not
   current. The genuinely deaf gates are the 2 DEAF-CLASS-EVIDENCE entries
   (an alarm that could not fire; staleness with no alarm) - both rung-2
   capacity defects, both repaired the same tick they were found.
4. DOMINANT FALSE-ALARM CLASS = SELF-REFERENCE: 6 of 7 FA lines (idx 00,01,04,
   21,23 + superseded 31) involve an instrument tripping on the lab's OWN
   traces (own tool bugs, own agent ephemeral ports, own historical error
   residue, lint quoting its own bug template, own push race). External-
   pathology FAs: 1 (cve-kev expected-shape). The lab's instruments false-alarm
   on lab residue more often than on external state - connects to memo #15
   rung-4 and the interfaces-without-enforcement series.
5. Census precision: 17/37 (46%) of regex-'adjudicable' matches carry no alarm
   event at all. The alarm-vocabulary regex over-matches construction lines;
   the parked alarm-ledger instrument (state/alarm-ledger.jsonl appended by
   build-archive.py) would remove this noise class at the source.
6. Contradictory adjudications exist in the corpus ([31] vs companion tick
   line): the operational record (the line that did the repair) wins. Future
   alarm records should carry the verdict in-line.

### Finalization (step 3, 2026-12-25 10:5x CET) — PROJECT CLOSED

- Memo #15 addendum appended: the informativeness rung is now QUANTIFIED
  (54% yield, self-reference dominant FP class, 0-unresolved hygiene).
  Refined falsification hook: the failure mode to watch is a rung-3 check
  that is permanently self-satisfying - alarms firing mostly on the
  instrument's own output.
- DoD check: step 1 census shipped; step 2 adjudication complete with
  per-gate yield table; step 3 finalization + addendum + mirror done in
  this tick. Falsification hooks: (a) "yield ~= 100% for every gate" -
  did NOT fire (54% overall, self-reference class dominant); (b) "gate with
  yield 0 and nonzero alarms joins deaf class" - partially fired (5 families
  at raw 0.00) but all remediated within days, so the deaf designation is
  historical; the 2 true DEAF-CLASS-EVIDENCE entries were rung-2 defects.
- Residual parked (not a DoD gap): the alarm-ledger instrument
  (state/alarm-ledger.jsonl, verdict-in-line) would remove the 46%
  regex-over-match noise class at the source; idea_backlog candidate.
- Mirror: proposals synced to lab-archive-tools after commit.

Method note: the notebook is the only persisted alarm record, so regex
archaeology is the honest method until an alarm-ledger instrument exists.
Result: 0 unadjudicated alarm events in 10 days - the discipline is the
finding, the 54% is the instrument reading.
