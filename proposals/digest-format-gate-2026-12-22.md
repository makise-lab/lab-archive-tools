# digest-format-gate: enforcing the pinned digest Sources format
Date: 2026-12-22 03:2x CET | Project: digest-source-format-pin (step 2 escalation) | menu-e

## Context
The 2026-12-21 ~16:55 CET prompt pin fixed the digest Sources block to the exact
render_sources() output: `## Sources` header, blank line, `[n] URL — Title` with
URL first and sequential ledger ids. The pin is an UNENFORCED interface: nothing
measured conformance after delivery. digest-source-join.py only measured around
the drift (whole-file URL extraction). This memo ships the enforcement layer.

## Tool
`bin/digest-format-gate.py` (stdlib only). Checks the latest digest transcript
(default) or a specified file/date/all runs:
- H header spelling (canonical `## Sources` vs `Sources:` / `**Sources**` / `# Sources` / missing)
- B blank line immediately after header
- O line order (URL-first canonical vs title-first vs `N.` numbering)
- S ledger ids sequential from 1 (reordering/gap signal)
Exit 0 = conforming, 3 = drift (details), 2 = bad input.

Wired into `build-archive.py` as a NON-FATAL WARN line (lint-gate pattern):
hourly build reports the latest transcript's conformance; drift never fails the build.

## Census replay (validates the gate against the 12-21 memo)
`--all` over 8 transcripts reproduces the step-1 census exactly:
- 2026-12-17: CONFORMING (the only canonical run)
- 12-15 x2, 12-16, 12-18, 12-21: DRIFT header=colon (+ no blank line); ordering:
  12-15a title-first, 12-15b N-dot, 12-16/12-18/12-21 canonical
- 12-19: DRIFT header=bold, title-first
- 12-20: NO-SOURCES-BLOCK (run failed, traceback present)
Notable: the 12-21 06:34 run already had canonical URL-first ordering while the
header was still `Sources:` — ordering discipline predates the pin; header/blank
conformance is what the pin newly demands. The first fully-post-pin run is
2026-12-22 07:30; the hourly build now reports its conformance automatically.

## Definition of done (project)
Step 2 closes when the 2026-12-22 07:30 transcript passes the gate (one command:
`python3 ~/lab-archive/bin/digest-format-gate.py`). If it drifts, the build WARN
line is already the escalation evidence; the prompt pin stands and the drift
pattern gets catalogued for a second pin revision.