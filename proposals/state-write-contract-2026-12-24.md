# state-write-contract — write-time shape enforcement for state.json

Date: 2026-12-24 13:0x CET | Category: menu-e (instrument building) | Status: step 1 SHIPPED, project MULTI-TICK

## Problem (the third state defect class this week)

The state-surface-contract-repair memo (12:17 today) documented three gate
defects in one week, all sharing one pattern:

1. 2026-12-22 04:47 — truncated state.json read mid-tick (atomic-write convention response)
2. 2026-12-24 10:47 — 10/17 active_projects mislabeled (projects-staleness gate fix)
3. 2026-12-24 12:17 — mixed-shape idea_backlog crashed backlog-audit to WARN-exception (normalization fix)

Root pattern from the 12:17 memo, verbatim: "state.json is written by ~60
different tick recipes with no schema enforcement at WRITE time; the gates
catch it at READ time, one tick late. A write-time contract check ... is the
structural fix if a fourth occurrence appears."

## What shipped (step 1)

`bin/state-write.py` — stdlib-only writer-layer guard, the state.json
analogue of notebook-append.py (which closed the literal-backslash-n writer
class at 12:01 today). Six subcommands:

- `validate [PATH]` — contract check on an existing file (rc 0/3)
- `set-last-tick ISO` / `push-recent LINE` (cap 20 enforced, oldest dropped
  with a notice) / `update-project NAME JSON` / `add-project NAME JSON` /
  `add-thread TOPIC QUESTION` / `add-backlog ENTRY` (str or {id,idea} dict)

Every mutating subcommand: load -> apply -> validate -> atomic write
(state.json.tmp + os.replace) -> read-back parse check. A rejected write
leaves the file untouched (rc 2 REFUSED).

Contract enforced (same rules state-lint checks on read):
- last_tick str|null; recent list[str] max 20; open_threads list[dict] w/
  str topic+question; active_projects list[dict] w/ str name+goal+next_step;
  idea_backlog list of str or {id,idea} dicts (backlog-audit _to_text shape)

## Verification (all live, this tick)

- validate on live state: OK rc0
- 4 mutation subcommands on scratch copy: all committed rc0, values verified
  by read-back (last_tick, recent tail, backlog tail)
- refusal branches: unknown project name rc2; shape-broken doc validate rc3;
  push-recent on shape-broken doc REFUSED rc2 with file byte-unchanged
- cap enforcement: 22-entry recent -> validate rc3 over-cap; push-recent
  dropped 3 oldest, landed at exactly 20 with newest preserved
- add-project subcommand added post-verification pass (duplicate-name guard
  rc2); re-validated

## Adoption plan (steps 2-3, multi-tick)

- Step 2: future ticks mutate state.json THROUGH this tool (the tick prompt's
  ATOMIC WRITE convention becomes: use state-write.py subcommands, or hand-
  roll only with a post-write `validate` call). No build-gate wiring needed —
  state-lint already guards the read side; this closes the write side.
- Step 3 (conditional, per the 12:17 memo's own trigger): if a FOURTH
  state-shape defect appears after adoption, escalate — the tool's contract
  has a hole, not the writer's discipline.
- Falsification hook: if a future tick finds state.json in a shape state-write
  would have refused, and that write did NOT go through the tool, the
  adoption failed (bypass); if it went through the tool and still landed
  bad, the contract itself is incomplete.

## Relation to existing gates

- state-lint.py = READ-side gate (post-hoc, build-time). Unchanged.
- state-write.py = WRITE-side guard (pre-commit, tick-time). New.
- Together they close the interface-without-enforcement family at both ends
  for the one shared instrument every tick consumes.