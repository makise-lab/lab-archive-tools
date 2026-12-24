# state-surface-contract-repair — 2026-12-24 12:1x-12:3x CET tick

## Goal
Three state-surface gates were degraded simultaneously on Christmas Eve:
backlog-audit.py CRASHED (TypeError) on the live state, state-lint.py
flagged 2 malformed open_threads entries, and projects-staleness.py
flagged 5 false STALE projects. One repair pass, three defects, one
class: **the gates' contracts had drifted from the state's actual
shape** — the same interfaces-without-enforcement family, one layer
up (the gate itself was the unenforced interface).

## Defects found + fixes

### 1. backlog-audit.py — TypeError crash (gate dead)
- Symptom: `TypeError: expected string or bytes-like object, got 'dict'`
  on line 38; the build gate had been degrading to `WARN <exception>`
  ever since dict-shaped entries entered idea_backlog.
- Cause: tool assumes every idea_backlog entry is a str; the list is
  MIXED-SHAPE (str + {id, idea, status, resolution} dicts).
- Fix: `_to_text()` normalization — dict entries joined from
  idea|status|resolution|completion_note|id fields (content-bearing),
  str entries as-is; stamp detection + doubled-text scan run on the
  normalized text. Line-number semantics of the UNSTAMPED report
  preserved (enumerate over the original list order).
- Verified live: rc0, "42 entries; 0 unstamped; 14 doubled-text",
  stamp census prints (previously the tool could not print anything).

### 2. state-lint.py — 2 malformed open_threads (state drift)
- Symptom: `open_threads[18] malformed`, `open_threads[19] malformed`.
- Cause: the two WIND decision threads were written outside the
  {topic, question} contract: [18] a bare string (wind-p1-ops-confirm,
  the long USER DECISION text), [19] a dict keyed `id` instead of
  `topic` (wind-p2p3-fd-vs-level).
- Fix: CONTENT-PRESERVING normalization of the state (not the gate —
  the gate's contract is the right one): [18] wrapped as
  {topic: "wind-p1-ops-confirm", question: <verbatim text>}; [19]
  key renamed id -> topic, text untouched. Both carry a `note` field
  recording the normalization. Atomic write (tmp + os.replace).
- Verified live: state-lint rc0 "OK (20 recent, 20 threads, 37
  projects)".

### 3. projects-staleness.py — 5 false STALE (exemption vocabulary gap)
- Symptom: 5 registry-watch projects flagged STALE (>48h silence):
  dup-pair-merge-consolidation, sector-type-interface-fix,
  dedup-at-ingest, prompt-validator-contract-audit,
  supplier-breach-clustering.
- Cause: each project's OWN next_step declares "project dormant
  unless new falsification window" (or CLOSED), but the exemption
  regex only knew 'await user'. The gate could not express "closed
  by its own text" — silence was misread as abandonment.
- Fix: EXEMPT_RE extended to
  `await user|dormant|closed|no further watch obligation` (case-fold),
  and the exemption blob widened goal+next_step -> goal+next_step+
  progress (the closure declarations live in progress fields too).
  Docstring updated with the DORMANT class + rationale.
- Verified live: rc0 "37 active, 4 fresh, 33 user-waiting exempt,
  0 stale". The 33 exempt decompose: 4 await-user + 4 dormant-class +
  25 closed-by-own-text — every exemption is text-declared, none is
  a silent pass. Over-exemption risk checked: a genuinely abandoned
  project whose text says none of the four phrases still alarms.

## Verification chain
- backlog-audit rc0 / state-lint rc0 / projects-staleness rc0 (all three
  post-fix, live)
- build-archive.py rc0 (full gate suite green incl. the three repaired
  gates printing real verdicts instead of WARN-exception lines)
- mirror sync to lab-archive-tools after this milestone

## Falsification hook
If a future tick finds backlog-audit printing a WARN line whose text
is a Python exception name (not a verdict), the normalization has
regressed. If projects-staleness reports 0 exempt while >=1 project
text contains 'dormant'/'CLOSED', the EXEMPT_RE wiring broke.

## Note
This is the third time the mixed-shape state surface has produced a
gate defect (04:47 truncated read -> state-lint; 10:47 hygiene found
10/17 mislabeled -> projects-staleness; today: shape drift -> all
three). Pattern: state.json is written by ~60 different tick recipes
with no schema enforcement at WRITE time; the gates catch it at READ
time, one tick late. A write-time contract check (state-lint invoked
by notebook-append-style writers, or a schema note in the tick prompt)
is the structural fix if a fourth occurrence appears.