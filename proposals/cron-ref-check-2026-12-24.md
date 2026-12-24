# cron-ref-check: prompt-side path reference gate (2026-12-24 14:1x CET tick)

## Failure mode addressed
The 2026-12-17 hermes->makise rename broke `/home/hermes` paths mid-flight;
cron job prompts reference lab paths extensively (state.json, lab-notebook.md,
jobs.json, bin tools, proposals), but nothing ever checked whether those
prompt-side references still resolve. The read side (notebook lint, state
gates) and the data side (validate-dataset) are enforced; the PROMPT side was
an unenforced interface — same family as the 12-18 'interfaces without
enforcement' memo, one layer deeper (the instruction surface itself).

## Tool
`bin/cron-ref-check.py` (stdlib, read-only):
- extracts `/home/...` and `~/...` path references from all 7 job prompts in
  `~/.hermes/cron/jobs.json`
- allowlists volatile-by-design refs: `cache/scratch/` (ephemeral),
  `paused-until.txt` (exists only while paused), `<...>` template
  placeholders (e.g. `github-staging/<name>` in the publishing directive)
- exit 0 all resolve / exit 1 any missing; wired NON-FATAL into
  build-archive.py after source-corroboration (warn pattern)

## Verification (this tick)
- live: 26 distinct refs, 3 allowlisted, 23 checked -> 0 missing, rc0
- first-run finding: `<name>` placeholder initially flagged MISSING (the
  regex character class included `<`); fixed with an explicit placeholder
  skip — the false positive is documented here as the tool's first lesson
- synthetic STALE branch: temp jobs.json with a bogus path -> rc1 MISSING
  reported with job id; live file untouched
- build-archive.py rc0 printing the gate line

## Rationale
Christmas Eve, all lanes user/time-gated. This is the one instruction-surface
dimension with no gate: every other surface (data, log, state, brief,
notebook writer) now has enforcement; cron prompts were the last one. A
future rename or path move now alarms within the hour instead of silently
degrading job behavior.