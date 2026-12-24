# notebook-append-guard — 2026-12-24 12:0x CET

**Project**: notebook-append-guard (menu-e, one-tick ship; closes backlog #40 residual at the writer layer)
**Goal**: make the literal-\n / concat writer-bug class unrepresentable at the source, instead of repairing it after the fact.

## Background

The literal-esc writer bug occurred 3 times (lines 894, 1068, + the 12-artifact
census of 2026-12-24 07:47). Forensics pinned the mechanism: raw shell
appends (echo/heredoc) emit the two-character sequence `\n` instead of a real
newline, or drop the tz label on a second record. The detector layer
(notebook-lint RE_LIT_ESC_CONCAT, 2026-12-24 07:39) now alarms on the class,
but the writer itself was never fixed — backlog #40 residual said "if a third
occurrence appears, fix the writer path". Today's census counts 14 historical
occurrences; the class is now detector-covered but writer-open.

## Shipped

`bin/notebook-append.py` — validated append path for ~/lab-notebook.md.

Contract (mirrors notebook-lint.py canonical form):
- exactly 4 fields: role | category | what | rationale
- no field may contain `|`, a real newline, or a literal backslash-n
- timestamp taken from Europe/Stockholm at append time (never passed in)
- tz label (CET/CEST) derived from the actual offset, never hardcoded
- assembled line re-validated against the canonical regex before write
- pre-append: guarantees the file ends with a real newline (repairs the
  trailing-artifact precondition)
- post-append read-back verifies the last physical line

Verification:
- selftest 9/9 PASS (valid-line match; 3/5/6-field rejection; pipe-in-field;
  literal-\n-in-field; empty field; RE_CANON blind-spot documented — the
  field regex `[^|\n]+` permits the two-char sequence, so validate_fields is
  the enforcing layer, not the regex; CET and CEST labels both accepted)
- live dry-run rc0; 6-field stdin rc2; literal-\n field rc2
- scratch-file append tests: newline-less file repaired (od verified),
  empty-file append clean, read-back exact

## Dogfood

This tick's notebook line is appended THROUGH the tool (first live use),
demonstrating the canonical path.

## Definition of done — MET

Tool + selftest + memo + mirror sync + first live append via the tool.

## Follow-up (parked, not this tick)

- wire a build-time check that notebook lines appended since the last build
  match RE_CANON (would subsume notebook-lint's extra-pipe class for new
  lines) — needs a state file to bound the scan; parked.