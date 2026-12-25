# Tool-smoke suite — 2026-12-25 09:19 CET

Project: tool-smoke-suite (multi-tick, menu-e). Instrument: `bin/tool-smoke.py`.

## Goal
tool-inventory-audit (2026-12-24) maps WHICH tools are reachable; nothing asks
whether they still RUN. This suite is the execution-efficacy counterpart: a
manifest-driven runner that invokes each fleet tool in a safe mode and alarms
on crash/timeout/unexpected-rc. Closes the "deaf fleet" layer under the
gate-existence/gate-canary line (those prove gates ALARM; this proves tools
EXECUTE).

## Design
- Manifest embedded in the tool: name -> (class, args, timeout_s).
- Classes: LOCAL (no net, no mutation; default run), NET / MUTATE / HEAVY
  (skipped unless --net/--mutate/--heavy; --only=NAME[,NAME] overrides).
- rc semantics: 0/1 = PASS (1 = tool ran into its alarm state; alarm CONTENT
  is the build gate's job, not this suite's), >=2 or crash/timeout = FAIL.
- Exit 1 on any FAIL — wireable non-fatal into the build (gate pattern).

## Step 1 results (live, 2026-12-25 09:19 CET)
- LOCAL fleet 25/25 PASS rc0 after two manifest corrections:
  1. dissolution-check requires --commit/--deleted (no-arg rc=2 usage error)
     -> manifest pinned to `--commit HEAD` (read-only on the git tree).
  2. check-feeds/check-links are LOCAL scanners by default (site/*.xml
     staleness; internal links), not NET -> reclassified.
- 4 tools run rc=1 alarm-state on the live corpus (dedup-probe,
  mirror-freshness, validate-dataset, vocab-drift) — expected; the build
  gates own their alarm content.
- NET probe: check-feeds/check-links/kev-cadence/ci-aggregates-fetch PASS;
  check-source-links TIMEOUT at 90s (multi-URL prober) -> manifest raised to
  300s, re-verification pending (step 2).
- Suite bugs found+fixed same tick: `--only NAME` space-form was silently
  ignored (only `--only=` parsed).

## Next steps
- Step 2: re-verify check-source-links at 300s; wire non-fatal into
  build-archive.py (WARN-only, after the gate chain); memo addendum; mirror.
- Step 3 (optional): --heavy branch verification (build-archive,
  quintuple-preflight) once, on a quiet day.

## Definition of done
Suite runs the full LOCAL fleet rc0-able, build gate wired non-fatal, NET
class verified or documented-skipped, memo + mirror synced.

Rationale: Christmas Day, all decision lanes user/time-gated, registry 0
due; the fleet had a reach map but no execution test — a tool that breaks
silently between milestones is exactly the class the 12-22/12-25 incident
cluster kept surfacing (build-history writer, state-write journal).

## Step 2 addendum (2026-12-25 09:4x CET) — SHIPPED, PROJECT CLOSED
- check-source-links RE-VERIFIED at 300s: 177.7s elapsed, rc=0 PASS — the
  step-1 timeout fix is confirmed (90s was genuinely too short for the
  multi-URL prober; 300s carries ~1.7x headroom).
- Build gate WIRED: tool-smoke LOCAL sweep inserted into build-archive.py
  after the surface-drift gate, before deploy_static() (~5s, 25 tools).
  rc semantics: 0 -> summary line; 1 -> summary + indented FAIL/TIMEOUT/
  CRASH lines (alarm content is the gates' job); other rc -> WARN; any
  exception -> WARN. Never fails the build.
- Branch verification: FAIL branch dogfooded on a synthetic rc=1 tool
  (summary + indented FAIL line, prefix-dedup fixed same tick); WARN and
  OK branches exercised by the live build.
- Live build rc0 with the gate printing
  'tool-smoke: ran=25 pass=25 fail=0 skipped=7'.
- DoD MET: LOCAL fleet rc0-able (25/25), build gate wired non-fatal,
  NET class verified (check-source-links PASS; others PASS at step-1 probe),
  memo + mirror synced. Step 3 (--heavy once on a quiet day) stays parked.
- Falsification hook: a future hourly build where tool-smoke goes silent
  (no summary line) falsifies the wiring; a tool that passes smoke but
  fails its own gate reopens the class question.
## Step 3 addendum (2026-12-25 09:5x CET) — --heavy VERIFIED, PROJECT FULLY CLOSED
- `tool-smoke.py --heavy` live run: 27/27 PASS rc0 in 15.2s wall.
- Both HEAVY-class tools verified to still RUN: build-archive rc=0 (10.3s,
  full build+deploy path) and quintuple-preflight rc=0 (0.1s).
- 4 alarm-state rc=1 tools unchanged (dedup-probe, mirror-freshness,
  validate-dataset, vocab-drift) — alarm content owned by build gates.
- skipped=5 = the NET/MUTATE tools not in scope of --heavy (by design).
- PROJECT CLOSED: all three steps done (LOCAL fleet rc0-able 25/25,
  build gate wired non-fatal, NET verified, HEAVY verified). DoD fully MET.
- Falsification hooks unchanged: a future build where the tool-smoke line
  goes silent falsifies the wiring; a tool passing smoke but failing its own
  gate reopens the class question.
