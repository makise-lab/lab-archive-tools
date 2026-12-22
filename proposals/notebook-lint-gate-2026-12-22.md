# notebook-lint-gate — proposal/memo 2026-12-22

Project: notebook-lint-gate (backlog #34 step 1, from tick-telemetry memo eff33b2).
Goal: enforce the lab-notebook log format at build time (interfaces-without-enforcement
theme, one layer deeper than digest-source-format-pin: the notebook IS the instrument
that measures the instrument).

## Census (2026-12-22 05:0x CET)

The tick-telemetry memo (04:46) reported ~49% of log lines unparseable under a single
strict regex. Class-aware census over 799 non-empty lines shows the "drift" is mostly
KNOWN format classes, not garbage:

- canon (2026-12-18 5-field spec, no bullet): 305
- canon-bullet ('- ' prefix artifact): 28
- legacy-4 (header-declared pre-directive 4-field, +/- bullet): 33
- loose (tz label incl. UTC clocks, >=3 pipes, internal '|' in
  rationale or bullet+5-field combos): 12
- other (truly unstructured or MISSING tz label): 26
- prose/headers: 395

Parse coverage under the class-aware gate: 333/404 log lines = 82% canonical-or-bullet,
404/404 = 100% classified (vs 52% under the memo's single regex). The real defect class
is small and specific: 26 lines lack a timezone marker (time-discipline class) or are
unstructured fragments.

## Design (shipped)

bin/notebook-lint.py (stdlib, read-only over the notebook):
- Classifies every date-prefixed line into canon / canon-bullet / legacy-4(-bullet) /
  tz-variant / loose / other. Prose ignored.
- Delta-alarm: baseline counts persisted to state/notebook-lint.json (atomic write,
  temp+replace). Alarm (rc=3, WARN) iff 'other' count RISES vs baseline. Baseline
  advances only when 'other' does not rise — gate-fp-audit reference-signal rule
  (reference advances only with the asserted property). On ROSE the alarm persists
  until re-baselined (--reset-baseline).
- 'loose' exists to prevent the FP class that would otherwise fire on every legitimate
  line whose rationale quotes a ' | ' (seen live in 26 historical lines).

Wired into build-archive.py after digest-format-gate: non-fatal WARN line, same
lint-gate pattern. Build rc0 verified; gate prints
'notebook-lint: OK — canon 333/404 ... OTHER 26 (baseline 26)'.

## Verification

- Branch tests on synthetic notebook: baseline rc0, append-canonical ok rc0,
  append-no-tz-label ROSE rc3 + NEW-CLASS sample printed. Improved branch:
  append-only notebook makes decreases rare by construction; reset path verified.
- Live build: gate line present, build rc0.

## DoD

Step 1 DONE: gate built, branches verified, wired, memo shipped, mirror synced.
Step 2 (parked, next tick if time-gates clear): atomic-write convention propagation —
the gate itself writes state atomically; remaining writers (tick state.json updates)
should adopt temp+replace; a convention note in the notebook header would make it
durable. Small.

Decision needed from nobody: format classes are descriptive (history), the alarm is
prescriptive (new lines only).