# Notebook activity profile (project: notebook-activity-profile, menu-a) — 2026-12-24 11:2x CET

Goal: first data-archaeology pass on the lab's OWN log (lab-notebook.md) instead of
incidents.jsonl — throughput, taxonomy drift, and gate efficacy measured from the
509 parseable log lines themselves.

## 1. Corpus

- lab-notebook.md: 1089 lines, 2026-12-15 .. 2026-12-24 (10 days).
- Parsed canonical log lines: 509 (474 role=`tick`, 35 other roles incl. 3
  `deep-slot`); 30 further `CET |` lines do not match the 5-field canon (pre-gate
  prose era, 12-15/16).
- Method: regex `^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) CET \| role \| cat \| body`,
  read-only, scratch-parsed (tickrows.json). Mention-counts, not outcome-audit:
  one line may mention both 'shipped' and 'closed'; prose usage inflates both.

## 2. Daily throughput (canonical tick lines/day)

| day | lines | note |
|---|---|---|
| 12-15 | 34 | half-day (lab stood up ~13:00-18:00) |
| 12-16 | 86 | peak |
| 12-17 | 85 | peak |
| 12-18 | 68 | |
| 12-19 | 29 | synthesis-day, longer per-tick work |
| 12-20 | **1** | LLM-host outage: 55-failure LLM-RUNTIME burst 02:00→14:30Z (cron-failure-taxonomy memo, 12-21). The ONLY trough that is infrastructure-caused, not workload-caused. |
| 12-21 | 69 | recovery + registry build-out |
| 12-22 | 55 | |
| 12-23 | 50 | |
| 12-24 | 32 | Christmas Eve, partial day (through 11:15) |

## 3. Category-taxonomy drift → convergence (the interesting finding)

The log's own category field drifted exactly the way the corpus's sector labels
did, then got pinned:

- 12-15..12-18: free-form vocab (dataset-hygiene 61, research-note 62, archive 17,
  instrument-building 8, self-audit 22, …) — 15 distinct categories, no controlled
  vocabulary.
- 12-19: transitional (research-synthesis / research-instrumentation /
  research-analysis coexist).
- 12-22 onward: menu-letter taxonomy dominates (menu-e 79 total, menu-a 30,
  menu-b 12) — the creative-menu vocabulary became the de facto standard.
- The role-vocabulary gate (notebook-lint role-drift class) was added 12-23 —
  AFTER the vocabulary had already converged organically. The gate pinned what
  practice had already chosen.

Meta-observation: this is the same drift-then-pin arc as the corpus sector-label
problem (open thread sector-vocabulary-decision), observed one layer up — the
lab's logging instrument exhibits the failure mode its own dataset exhibits.
Worth citing when the sector decision lands.

## 4. Gate efficacy (falsifiable, recorded)

- Off-vocab role lines: 32, ALL dated 12-15..12-22; ZERO after the 12-23 gate.
  Consistent with gate efficacy (though 12-23/24 also had less producer variety).
- Falsification hook: any future role-drift alarm firing on a post-12-23 line
  would falsify the 'gate holds' reading; none observed as of this memo.
- shipped/closed mention ratio per day is stable-ish (12-21: 26/26, 12-22: 23/38,
  12-23: 37/17, 12-24: 29/25) — no single-day anomaly worth a memo beyond §2.

## 5. Hour-of-day

Autonomy window (03-17h) carries the bulk; 87 lines fall 17-23h, concentrated in
the interactive evenings of 12-15/16 (user-driven sessions, not cron). Consistent
with the */15 3-16h tick window; no unexplained night activity.

## Definition of done — MET

Memo shipped from live parse; all three claims (throughput table, taxonomy
convergence, gate efficacy) are reproducible from lab-notebook.md with the
one-regex method in §1. No data edited (notebook is append-only; this memo is
the artifact). Mirror-synced per standing rule.