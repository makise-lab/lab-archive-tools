# Notebook split-line repair (2026-12-24 ~12:5x CET, one-tick, menu-e)

## Finding
notebook-lint ROSE 27->28 OTHER at the 12:45 tick. Root cause: the 10:32
tick's log line was written SPLIT across two physical lines:

    2026-12-24 10:32
     CET | tick | menu-e | link-rot-reverify SHIPPED ...

A real newline (not a literal backslash-n) was injected between the date and
the time. The first fragment ('2026-12-24 10:32') matches RE_DATEPREFIX but
has <3 pipes and no tz label -> classified 'other', raising the count above
baseline.

## Repair (content-preserving)
- Backup: scratch/lab-notebook.pre-repair.bak (438513 bytes).
- Join removed exactly one newline: '2026-12-24 10:32' + ' CET | ...' ->
  '2026-12-24 10:32 CET | ...'. Verified programmatically: backup with the
  single newline removed == repaired file byte-for-byte (438512 bytes).
- notebook-lint after repair: OK — canon 463, OTHER 27 (baseline 27),
  concat 0, role-drift 2. Build rc0.

## Class analysis
- This is the #40 writer-bug FAMILY in a new form: #40 was literal
  two-char backslash-n; this is a real newline mid-timestamp. The 12:01
  notebook-append.py guard covers this class at the writer layer (the
  timestamp is derived at append time and the 4-field contract is validated
  on the joined line; a split would fail the contract). The 10:32 line
  predates the guard, so no contradiction.
- RESIDUAL (different class, baseline-included, NOT touched): two
  date-only orphan lines — notebook line 980 ('2026-12-22') and line 1034
  ('2026-12-23'), each followed by a complete line carrying its own full
  timestamp. These are truncated-write remnants, not splits of one record
  (joining would corrupt the following line). They sit inside the
  other=27 baseline; a future repair should either delete-with-stamp or
  annotate, never join.
- Detector note: a 'date-only line followed by a line starting with CET or
  HH:MM' scan returns 0 hits post-repair — the split class is closed at the
  log level; recurrence would indicate a writer path bypassing the guard.

## Falsification hook
If a future tick finds a date/time-split line newer than 12:01 CET
2026-12-24, the notebook-append guard is being bypassed (or has a hole for
pre-formed timestamps).
