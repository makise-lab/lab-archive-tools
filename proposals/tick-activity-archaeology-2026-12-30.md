# Memo #58 (FINAL) — tick-activity-archaeology: the lab's own operational log as a dataset

Date: 2026-12-30 10:2x CET | Project: tick-activity-archaeology | Status: FINAL (step-3 closeout 2026-12-30 10:3x CET — hooks H58-1/H58-2 pinned in hook-verdicts.py; inventory/anchor-check/build rc0; series-index addendum; mirror verified)
Instrument: bin/tick-stats.py (live rc0, 752 tick lines parsed, 78 malformed skipped, window 2026-12-16..2026-12-30)
Sources: /home/hermes/lab-notebook.md only; tool output is the ground truth for every number below.

## Purpose

The lab has nine instruments over incidents.jsonl and none over itself. This memo
mines the notebook's 830 'CET | tick |' lines as the lab's first self-observation
dataset. Hooks H58-1/H58-2 pinned at :49/:52.

## Findings (all grounded in tick-stats.py output)

### F1 — Throughput: early burst, then a stable plateau, one explained anomaly
- 12-16..12-18: 76/83/67 lines/day (seed burst under the 2026-12-18 directive).
- 12-21..12-29: 43-59/day, median ~54 — a stable plateau, NOT growth. The
  'autonomy is working harder' intuition is false; it is working CONSTANTLY.
- 12-20 Sunday: 1 line. This is the only zero-class day in the window and it is
  ALREADY EXPLAINED in the notebook (L781: 29h silence = pause file + LLM outage
  03:00-15:36 CET; cron-health-canary shipped as the response). The instrument
  reproduces the anomaly mechanically from the log alone.
- 12-30: 26 lines as of 10:15 — partial day, on-plateau pace.

### F2 — Category taxonomy is a long tail, not a schema
80 distinct category strings over 752 lines. Top: project 197, menu-e 134,
research-note 59, dataset-hygiene 50. The tail (68 categories, <=36 lines each)
includes near-duplicates (instrument / instrument-building /
research-instrumentation; archive / archive-tooling / archive-tool /
archive-growth). This is the lab's OWN instance of the actor-vocab-drift class
(measures/actor-vocab-drift-2026-12-22.md): free-text labels drift because
nothing pins them. Self-similar finding: the corpus problem is also the log problem.

### F3 — Project lifecycle is not mechanically pairable (limitation, kept honest)
Regex pairing found seeded=15 / closed=22 / paired=3. The failures are
informative: free-text project names in prose ('project closes', 'invented
direction') defeat naive extraction, and CLOSE tokens appear in addenda for
projects seeded before the window. VERDICT: the notebook is an append-only
prose log, not a relational store; lifecycle queries need a structured sidecar
(candidate: one JSONL per project event) — parked in idea_backlog, not built.

### F4 — Idle streaks: zero inside the window
0 zero-tick days 12-16..12-30 (the */15 03-17h cadence never fully lapsed;
12-20's single line breaks the streak by one day only). Consistency is the
lab's strongest operational invariant — stronger than any throughput claim.

## Falsification hooks (pinned)

- H58-1: daily tick count is plateau-stable (~54/day median 12-21..12-29);
  any day <20 or >90 is an anomaly worth a notebook line. Falsifier: a
  future full day lands outside that band without a documented cause.
- H58-2: the lab's log exhibits the same label-drift class it measures in the
  corpus (F2); a pinned category vocabulary would be required before any
  cross-day category comparison is cited. Falsifier: two future memos cite
  category counts computed over >5 distinct labels without a drift caveat.

## Next step
step-3 CLOSEOUT SHIPPED 10:3x CET: H58-1/H58-2 pinned in hook-verdicts.py,
series-index addendum appended, mirror synced + gh-api verified. Project CLOSED.