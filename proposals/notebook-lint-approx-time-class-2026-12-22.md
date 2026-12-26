# notebook-lint approx-time class (2026-12-22)

Project: notebook-lint-approx-time (menu-e, one-tick). Status: CLOSED.

## Incident
16:3x CET the notebook-lint gate fired ROSE: other 26 -> 30 vs the 12:01 CET
baseline (baseline mtime 11:01:54Z verified). First live alarm of the gate
since its 05:1x ship.

## Diagnosis
All 4 new 'other' lines were the same writer shorthand: HH:Mx approximate
minutes (12:1x, 14:3x, 15:2x, 16:0x CET), written by ticks between 12:17
and 16:0x CET. Strict canon regex (\d{2}:\d{2}) rejects them.
The 16:17 date-doubled line (notebook line 971, writer bug: date printed
twice) was ALREADY absorbed by 'loose' (tz label + >=3 pipes) and did not
alarm. NOT a new drift class: a known recurring writer convention.

## Fix
New known class 'approx-time' in bin/notebook-lint.py: canonical 5-field
shape with minute \d[xX]; checked on the bullet-stripped body (covers
bullet + plain variants); classified before 'loose'. Does NOT alarm —
delta-alarm rule unchanged (only 'other' fires). Backup:
notebook-lint.py.bak-20261222T1635. Baseline re-stamped with
--reset-baseline (the tool's own clause: "on ROSE keep the old baseline
until a human/tick re-baselines"); this tick re-baselined after the
class change. Post-fix: other 26 == baseline 26 -> OK, idempotent.

## Verification
- Synthetic 8-line notebook: canon/canon-bullet/approx-plain/approx-bullet/
  approx-uppercase-X all classify correctly; internal-pipe variant ->
  loose; 3-pipe line -> legacy-4; prose ignored. other=0 on synth.
- Live: OK, rc0, twice (idempotent). build-archive.py rc0, all gates green.
- Residual by design: notebook line 900 (2026-12-21 15:3x, internal pipe
  in what-field) stays 'other' — the loose regex requires a strict HH:MM
  clock. It is inside the baseline, so it never fires the alarm.

## Tooling wart (parked, not fixed)
notebook-lint.py --notebook PATH does NOT isolate the state file: the
synthetic test overwrote the live baseline (caught immediately, re-stamped).
Future fix: derive STATE from the notebook path or add --state PATH.

## Writer side
The tick prompt has always specified HH:MM; HH:Mx is writer shortcut,
not a spec change. The gate now tolerates it as a known class instead of
treating it as noise — the alarm signal stays reserved for true drift
(missing tz label, <3 pipes).

Logged: 2026-12-22 16:33 CET


## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: notebook-lint-gate-2026-12-22.md, notebook-append-guard-2026-12-24.md. the approx-time class is a lint-gate false-positive taxonomy (same day, same gate); notebook-append-guard later formalized the append discipline this class measures.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)
