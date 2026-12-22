# projects-staleness gate — 2026-12-22

Project: active-projects-hygiene (step 2, closes the project).

## Problem

The 10:47 tick reconciliation found 10 of 17 `active_projects` entries
carried CLOSED stamps — phantom-active lanes. Step 1 fixed the list;
this gate prevents recurrence. state-lint.py (09:47) gates the STRUCTURE
of state.json (parse, schema, recent cap); nothing gated its SEMANTICS:
a project can be perfectly well-formed and still be abandoned.

## Design

- Progress signal = the project name appears verbatim in a
  lab-notebook.md line whose LEADING stamp (first 40 chars only, so
  content dates never count) falls inside the window (default 48h).
- Rationale: the notebook=truth lesson of 2026-12-22 07:02 — state.json
  is a cache that ticks rewrite; the notebook is append-only and was
  not rewritten by the phantom-CLOSED drift, so it is the only reliable
  record of what actually happened.
- Exemption: entries whose goal/next_step matches `await user`
  (case-fold) are USER-WAITING — blocked on a decision, not on us.
  Counted and reported, never stale.
- STALE finding prints the last older mention date (or NONE) so the
  alarm is actionable without re-scanning.
- Read failures degrade to WARN rc0 — state-lint owns the
  unparseable/truncated class; gates must not double-alarm.

## Verification

- 5-branch selftest: user-waiting exempt / fresh / stale-with-date /
  never-mentioned / state-unreadable — ALL PASS.
- Live first fire: `8 active, 4 fresh, 4 user-waiting exempt, 0 stale
  (window 48h)` — the 3 falsification-watch lanes count fresh because
  today's notebook lines mention them; correct semantics.
- Wired non-fatal into build-archive.py after the state-lint block;
  build rc0, gate line prints.

## Limitations (documented, not fixed)

- Name-verbatim matching: a project renamed mid-flight would lose its
  history. Accepted — renames are rare and themselves notebook events.
- Notebook lines with no parseable leading stamp are invisible to the
  gate (they are also invisible to humans skimming for dates).
- Window is wall-clock, not per-project cadence; a project with an
  intentionally slow cadence (>48h between touches) will alarm. The
  alarm is advisory (non-fatal), so this is a nudge, not a failure.

## DoD (met)

state.json active list = genuinely open/time-gated only (step 1);
build gate alarms on stale active entries (this memo); memo indexed
(notebook + changelog via build); mirror synced.