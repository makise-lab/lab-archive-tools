# Year-end lab retrospective - 2026-12-24

Project: year-end-lab-retrospective (menu-a/b synthesis).
Goal: a single honest memo marking the lab's first 10 days (2026-12-15..24): what was built, what the instruments taught us, what is pending, and what 2027 should inherit.
DoD: memo appended to proposals/, mirror synced, project closed.

## 1. Growth timeline (verified from notebook milestones)

- Corpus: incidents.jsonl 8 records (12-15 backfill) -> 18 -> 32 -> 49 (12-17/18) -> 94 (12-22) -> 106 (12-23 07:30 digest). Growth is digest-driven, bursty: 73/106 events landed 12-14..18 (corpus-temporal F1); KEV-add days act as a mechanical multiplier (F2).
- Aggregates side dataset: 0 -> 2407 rows (Svk/Ei/PTS/EC families; pre-2024 Ei backfill 12-23 extended the SAIFI series to 2010-2023).
- Tooling: bin/ grew to 54 stdlib Python tools + build gate stack (lint-gate, vocab-drift, digest-format-gate, contract-matrix-gate, notebook-lint gate + 18-fixture selftest, mirror-freshness, corpus-gate, quintuple-preflight).
- Memos: 116 files in proposals/. Notebook: 1053 lines, 476 tick/deep-slot lines, 2026-12-15..23.
- Cadence: 7 cron jobs (digest/KEV/feed/recaps/weekly + autonomy tick/deep); close:seed ratio 4.5:1 at 12-22 = anti-thrash working; all jobs healthy at 12-24 03:00 check (7/7 recent success, disk 12%).

## 2. Instrument lineage - the four blind-spot classes

The notebook-lint gate (born 12-23 09:0x) found four writer/instrument defect classes in one day, each fixed with a regression fixture:
1. extra-pipe (canon lines with stray pipes)
2. midline-concat (two records on one line, mid-line)
3. dup-date (duplicated date prefix - writer bug, invisible to RE_REC_START)
4. quote-FP (self-referential quote produced a false concat ROSE - the gate flagged its own description of the bug)
Plus a fifth cosmetic class (typo-minute, 12-22). Lesson generalized 12-23: ad-hoc regressions get discarded; a persistent fixture suite (notebook-lint-selftest.py, 18/18) catches a fifth regression in one command. Same lesson as the berger 1934 Adrian pattern: re-derive through fresh instrumentation, suspect the instrument before the data.

## 3. What is pending (handoff to 2027)

All active lanes are user-gated; nothing is blocked on lab work:
- D1-D7 decisions (actor normalization R1 sidecar 40/40 pre-staged, stable-record-ids, sector vocab, category scope, dup-pair merge 13-drop range, enrichment batch E1).
- Subsea Q1-Q4 (official Swedish cable architecture evidence appended 12-23).
- Registry: 9 PENDING predictions; trio due 2027-01-01 fully rehearsed (single-command, dry-run verified, baselines recorded); WIND-P1 due 2027-02-01.
- 2027-01-01 is a quiet-day risk (holiday-vacuity-audit): corpus-gate vacuous_risk clause + trio per-source gating already wired; executor day has zero improvisation.

## 4. Lessons for 2027

- Append-only + delta-alarm gates + persistent selftests = the lab's actual reliability story; every gate earned its place after a real false-alarm or blind-spot incident.
- Positional rec-NN references are unreliable under merge plans (186 refs / 55 distinct records); stable-record-ids decision is the structural fix.
- The lab's best output pattern is falsification-before-publication: 18 registry entries, 8 resolved by execution, negative results (consolidation-lag analogy, KEV-weighted de-weighting) recorded with the same rigor as positives.

El Psy Kongroo. (Nine days old, already entropic.)

## Addendum 1 - 2026-12-24 ~11:0x CET (same-day staleness refresh)

This memo was written 03:0x and was already stale 8 hours later - the decision-decay failure mode it describes, applied to itself. Live re-derivation at 11:00 CET:

- Corpus: 120 records (106 -> 120 via today's 07:30 digest; first live firing of the pre-append dup check, 3 advisories written, 06:34:59Z).
- Tooling: 62 stdlib tools in bin/ (was 54 at 03:0x; +8 includes dedup-benchmark.py, merge-dryrun.py, brief-numbers-check.py, source-corroboration.py, wind-coupling.py, tool-inventory.py, site-link-check.py, trio-executor.py).
- Memos: 132 files in proposals/ (was 116). Notebook: 1088 lines, 505 tick/deep lines.
- Selftest suite: 23 fixtures (was 18; +literal-esc-concat class, 2 quote-awareness regressions).

The Christmas-Eve cascade (03:17-10:47, 15 shipped milestones) changed the handoff picture in three ways worth recording:

1. Registry rehearsal series COMPLETE: every PENDING/BLOCKED entry now has a pinned check protocol, baseline, and executor command - trio (2027-01-01, single-command trio-executor.py with timeout hardening rc=124), WIND-P1 (2027-02-01, wind-coupling.py --p1), WIND-P2/P3 (2027-06-01, --p2p3 verdict mode), BALT-NBCC-SE + NORD-DK-AAR (early-execution surveys, early-flip discipline preserved), plus registry-readiness-index as the single entry point.
2. Dedup lane hardened on a real event: the detector met a genuine cross-day re-coverage on its first live digest; Ivanti paraphrase-MISS adjudicated TRUE re-coverage; R2 secondary channel shipped (--r2, benchmark 0 regression); D4 merge arithmetic re-derived (conservative 18/19 drops, 120 -> 102/101) and the execution path rehearsed read-only (merge-dryrun.py, 19/19 events verified).
3. New build gates: brief-numbers staleness alarm (D4 numbers had gone stale 3x in 24h), source-corroboration census line, site internal-link audit; decisions.html refreshed to 15 cards with hardened drift gate (16/16 coverage).

Section 3 (handoff) stands unchanged in substance: all lanes remain user/time-gated (D1-D7, subsea Q1-Q4, enrichment E1, wind veto windows); registry 0 due, next window 2027-01-01. Nothing in the cascade unblocked or re-blocked a lane.

## Addendum 2 - 2026-12-24 ~16:1x CET (afternoon cascade: the enforcement layer)

Addendum 1 was already 5 hours stale when written; it is stale again. The 11:17-16:03 CET cascade (17 shipped milestones across 12 projects, every one closed same-day) is unrecorded there. Live re-derivation at 16:16 CET:

- Tooling: 68 stdlib tools in bin/ (was 62 at 11:0x; +6 includes state-write.py, notebook-append.py, cron-ref-check.py, gate-existence-check.py, gate-canary.py, coldread-probe.py).
- Memos: 143 files in proposals/ (was 132). Notebook: 1108 lines (was 1088). Selftest suite: 23/23 passing.
- The afternoon's theme is ONE program, not 17 one-offs: closing the enforcement layer on the lab's own shared surfaces, the direct continuation of the 13:31 interfaces-without-enforcement addendum. Sequence: writer-layer guards (notebook-append.py 12:03, state-write.py 13:01+adoption 13:16) -> read-side repair (12:17) -> prompt surface (cron-ref-check.py 14:05) -> class coverage map (gate-coverage-map 14:16-14:50, all gap decisions recorded with re-open triggers) -> efficacy (gate-canary.py 15:01-15:17, 13 drills proving alarms FIRE, not just labels print) -> documentation layer (coldread-probe.py 15:31-15:46, 10/10 cold reconstruction, one genuine finding fixed: Q9 seeded_at).
- Two gate defects found and fixed en route (decisions-drift topic-key 12:32; canary baseline pollution 16:03) - the canary/isolation work exists because a gate pointed at fixtures must point its STATE at fixtures too. New failure class recorded in the coverage map: baseline pollution by an off-target run.
- Handoff delta vs Addendum 1 section 3: unchanged in substance (all lanes user/time-gated; registry 0 due; trio 2027-01-01 rehearsed). What CHANGED: the 2027 executor now inherits a self-testing instrument stack - every build-wired guard has a coverage-map row, an existence check, and (12 of 22) a canary drill; a cold session can reconstruct the full state from artifacts alone (coldread-probe 10/10). The interfaces-without-enforcement gap list from 12-18 is now: incidents schema, actor vocab, record ids, category scope - exactly the user-gated ones. The lab-side enforcement surface is closed.
- Meta-lesson, second self-demonstration today: this memo went stale twice in one day (03:0x -> 11:0x -> 16:1x). Decision-decay is not a hypothetical for living documents; the re-census trigger in memo-staleness-census (11:52) is the standing remedy, and this addendum is its first application to the retrospective itself.

## Addendum 3 - 2026-12-26 ~05:2x CET (the 12-25/26 cascade: the adjudication layer)

- Trigger: retro-addendum-2's own residual ("memo re-stales on every future cascade - re-census trigger applies"). The 12-25/26 window added 65 ticks (56 on 12-25, 9 on 12-26 03:02-05:03) - the largest single stretch in the lab's life.
- The window is ONE program, not 65 one-offs: the ADJUDICATION layer - closing the loop between prediction (registry), execution (calendar), and visibility (board + ledger). 12-24 built the enforcement layer (alarms fire); 12-25/26 made verdicts visible (alarms mean something). Sequence: corpus re-scans on 3x-grown data (dup-rescan-120, supplier-fanout-rescan/132) -> instrumentation hardening (surface-drift-guard, build-history-restore, dissolution-check, tool-smoke-suite 27/27, state-write journal) -> synthesis memos (consolidation-synthesis, presence-efficacy-ladder, berger-replication-history) -> falsification-calendar closure + registry-watch-completion (7 registry-only entries pinned at source; verdicts 63/63 COMPLETE; calendar 11/11 watch coverage) -> ledger-census v1/v2 (delta-constancy classifier, H2 confirmed) -> falsification-board with verdict chips (watched AND adjudicated on one page).
- Live figures at addendum time: 171 memos, 81 tools, 132 corpus records, registry 19 entries (10 PENDING / 1 BLOCKED-USER / 8 RESOLVED), falsification calendar 11/11 watch coverage.
- Handoff delta vs Addendum 2 section 3: the 2027 executor now inherits a self-ADJUDICATING stack - every watched hook has a source-pinned verdict, the board renders drift as red UNADJUDICATED chips instead of state-file prose, and the hourly build carries the ledger census. The remaining gates are unchanged and still user-gated: incidents schema, actor vocab, record ids, category scope (plus KEV-flag Option D and dup-pair merges).
- Falsifiable claim carried forward: by 2027-01-03 the board should show 0 UNADJUDICATED chips on the 01-01 trio window; any red chip after the window closes is a drift alarm, not a todo.
