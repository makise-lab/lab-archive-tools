# wind-structure-check — structure-preserving regression gate for wind-coupling (2026-12-26)

## Origin
energy-data-fallback STEP4 (06:32 CET) wired the SCB fallback into
ci-aggregates-fetch.py; the mixed-source corpus shifted wind-coupling
correlations 0.02-0.07 in magnitude while preserving signs and
significance. The close-out memo directive was: "regression checks must
compare structure not literals". This tool makes that directive
executable ahead of the 2027-01-31 WIND-P1 executor.

## Design
- `bin/wind-structure-check.py` (stdlib-only) runs wind-coupling.py,
  parses all 4 zones x 4 lanes (16 cells), and compares each cell's
  SIGN and SIGNIFICANCE CLASS (n.s. / p<.05 / p<.01) against a pinned
  baseline `state/wind-coupling-structure-baseline.json`.
- Alarm class STRUCTURE-FLIP (rc=1): sign or significance-class change
  in any cell. Magnitude drift >0.10 with structure intact is INFO
  (rc=0) — the mixed-source corpus legitimately moves literals.
- `--re-pin` overwrites the baseline (atomic tmp+replace, timestamped
  note field). Re-pin is a deliberate act after a user-acknowledged
  structural change; the baseline carries its own provenance.

## Verification (2026-12-26 06:5x CET)
- First battery CAUGHT A REAL DEFECT pre-ship: the t-value sub-pattern
  required a sign (`t=[-+]`), but wind-coupling prints unsigned positive
  t-values (`t=1.87`) — 12/16 cells silently unparsed, baseline pinned
  with only SE4. Fixed to `t=[-+]?`; re-pin yielded 16/16 cells.
  (Class: silent partial-parse — the tool would have "passed" on a
  quarter of the matrix. Falsification lesson: always assert expected
  cell count after a parse-and-pin step.)
- Live OK branch: rc0, 16 cells, 0 info.
- Synthetic flip battery: forced SE1/level sign flip + SE3/fd
  significance flip -> both reported as STRUCTURE-FLIP, rc1.
- Baseline restore: rc0.

## Falsification hooks
- H-structure-blindness: if a future wind-coupling output change moves
  ONLY magnitudes (no sign/sig change), this tool must stay rc0 — a
  rc1 there would mean the structure definition leaked into literals.
- H-parse-completeness: any wind-coupling output-format change that
  drops cells below 16 must be caught by the pin step's cell count
  (the 06:5x defect shape), not pass silently.

## Residual
- The 2027 WIND-P1/P2/P3 executors should run this gate before
  interpreting correlation changes (recommendation; the WIND hooks in
  hook-verdicts.py are the natural place to record adoption).

## Addendum 2026-12-26 12:4x CET — ADOPTION STAMPED (backlog #56 CONSUMED)

The Residual recommendation is now executed: all three WIND registry
entries (WIND-P1, WIND-P2, WIND-P3) carry a 'GATE ADOPTED 2026-12-26'
stamp in their deadline_note in bin/prediction-registry.py (the curated
table is authoritative). Stamp content: executor MUST first run
'python3 bin/wind-structure-check.py'; STRUCTURE-FLIP alarm (rc1) blocks
verdict interpretation until adjudicated; magnitude-only drift is INFO.
WIND-P2's stamp additionally pins the mixed-source expectation (scb-fallback
rows shift magnitudes 0.02-0.07 without structure change; compare STRUCTURE
not literals, per the 06:32 energy-fallback STEP4 finding) and cross-refs
the H-fallback-drift hook (>15pp disagreement triggers source-stratified
analysis). Registry re-parse rc0 (19 entries), registry-recheck unchanged
(0 due). Append-only: prior deadline_note text preserved verbatim.
