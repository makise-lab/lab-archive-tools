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