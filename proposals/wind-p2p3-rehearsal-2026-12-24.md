# wind-p2p3-rehearsal — step 1: data-path audit + baseline verification (2026-12-24)

Project: wind-p2p3-rehearsal. Goal: make WIND-P2 and WIND-P3 (due 2027-06-01) single-command
executor days with pinned operationalization, same pattern as trio-check-rehearsal (12-23)
and wind-p1-rehearsal (12-24). Definition of done: (1) data path proven for the
2026-12..2027-05 window, (2) baseline signs reproduced from the 12-21 memo, (3) a verdict
mode exists, (4) operationalization stamped into the registry deadline_note, (5) mirror synced.

## Step 1 findings (this tick, read-only)

### Baseline reproduced EXACTLY
`bin/wind-coupling.py` default window (2025-12..2026-11, n=12) reproduces the
wind-coupling-test-2026-12-21.md table: first-difference signs SE1 +0.650 (p<.05),
SE2 +0.683 (p<.05), SE3 +0.818 (p<.01), SE4 -0.536 (n.s.). SE4 level -0.613 (p<.05).
The 16/16 regression from the 12-24 p1 rehearsal holds; the tool is the right instrument.

### Data path for the pinned window 2026-12..2027-05
- Wind share (energy-charts/wind-share/se-national): 13 months present, 2025-12..2026-12,
  2026-12 row record_type=PARTIAL. ci-aggregates-fetch.py fetch_wind_monthly() uses a
  rolling most-recent-12-complete-months window + current partial; as of 2027-06 that
  window covers 2026-06..2027-05, i.e. the ENTIRE pinned window. Append-only dedup is
  last-wins on retrieved_utc, so the complete 2026-12 row replaces the partial on re-fetch
  (design intent, stated in the tool docstring).
- SvK mFRR prices (svk/mFRR-price/SE1-4 up/down): 12 months, 2025-12..2026-11 (latest
  complete). ci-aggregates-fetch.fetch_svk_reserves_monthly() emits ONLY the latest complete
  month per run; svk-frr-backfill.py --months N backfills the last N complete months
  (default 12 -> as of 2027-06 covers 2026-06..2027-05, entire pinned window). History
  retrievability proven 12-19 (298 monthly rows backfilled).
- VERIFIED GAP: NEITHER fetcher is scheduled anywhere (no cron job, no systemd timer,
  not wired into build-archive.py; last aggregates.jsonl write 2026-12-23 11:32 was a
  manual tick run). Ingestion is ad-hoc. Consequence: the executor day must include an
  explicit prerequisite pass; no monthly trickle is assumed. This is benign because both
  fetchers' windows cover the full pinned window in one 2027-06 pass — but ONLY if run
  after 2027-05-31.
- `wind-coupling.py --start 2026-12 --end 2027-05` today: "ERROR: empty window" (prices
  end 2026-11) — correct fail-loud behavior for the pre-executor state. NOTE: rc=0 on
  empty window (minor rc-semantics gap; --p1 mode has proper rc 0/1/2).

### Tool gap + operationalization ambiguity (for step 2/3)
1. No verdict mode for P2/P3: default mode prints the correlation table only; the check
   needs per-zone first-difference SIGN verdicts. Step 2: add `--p2p3` (stdlib, read-only):
   window default 2026-12..2027-05 (overridable), prints fd sign per zone + verdicts.
2. P2 verdict semantics (literal reading of the registry statement): FALSIFIED iff
   SE1+SE2+SE3 fd signs are ALL negative ("if all three flip"); otherwise CONFIRMED with
   a partial-persistence note; INCONCLUSIVE (rc 2) if any zone has fd n<3.
3. P3 ambiguity — fd vs level: the registry says "same coupling analysis, extended
   window"; P2 explicitly scopes to first-difference. But SE4's baseline fd is -0.536
   n.s. while the SIGNIFICANT baseline was level (-0.613, p<.05). Literal reading: use fd
   for both (consistency), P3 falsified iff SE4 fd sign positive. Flag as PROVISIONAL,
   same as WIND-P1; open question for user (fd-vs-level for SE4) -> open_threads.
4. Prerequisite block for the executor day (after 2027-05-31, single pass):
   `python3 bin/ci-aggregates-fetch.py && python3 bin/svk-frr-backfill.py`
   (backfill default 12 covers the window), then the verdict command.

### Baseline sign table (from the 12-21 memo, reproduced 12-24)
| zone | fd r (baseline window) | sig |
|------|------------------------|-----|
| SE1  | +0.650 | p<.05 |
| SE2  | +0.683 | p<.05 |
| SE3  | +0.818 | p<.01 |
| SE4  | -0.536 | n.s. (level -0.613 p<.05) |

## Step plan
- step 1 (DONE this tick): data-path audit + baseline reproduction + gap map (this memo).
- step 2: build `--p2p3` verdict mode in bin/wind-coupling.py; branch-test on current
  data (expect INCONCLUSIVE rc2 pre-executor) + regression vs the baseline sign table.
- step 3: stamp WIND-P2/P3 deadline_note (single command + prerequisite + provisional
  semantics), append memo addendum, mirror sync, notebook line.

Rationale: WIND-P2/P3 are the next registry entries after the trio + WIND-P1; their
check lines are still vague ("same coupling analysis, extended window") with no command
shape, no verdict semantics, and no data-path proof. Christmas Eve 2026-12-24, all
substantive lanes user/time-gated; this rehearsal needs no user reply until the
fd-vs-level question (which can wait until 2027-06 like wind-p1-ops-confirm).

## Step 2+3 addendum (2026-12-24 06:2x CET, wind-p2p3-rehearsal SHIPPED + CLOSED)

### Step 2: --p2p3 verdict mode BUILT (bin/wind-coupling.py)
- Default window 2026-12..2027-05 (overridable via --start/--end); prints per-zone
  fd sign + WIND-P2/WIND-P3 verdict lines + composite rc (2 inconclusive >
  1 falsified > 0 confirmed). P2: FALSIFIED iff SE1+SE2+SE3 fd ALL negative
  (literal 'if all three flip'), else CONFIRMED w/ partial-persistence note.
  P3: FALSIFIED iff SE4 fd POSITIVE, else CONFIRMED (PROVISIONAL fd-vs-level,
  flagged for user). INCONCLUSIVE rc2 if fd n<3 or any PARTIAL month.
- Verification: 5/5 synthetic branch tests PASS (T1 P2-falsified/P3-confirmed
  rc1; T2 both-falsified rc1; T3 zero-edge r=0.0 both-confirmed rc0 w/ notes;
  T4 PARTIAL forces rc2; T5 3-month window rc2) + live A: default window
  INCONCLUSIVE rc2 (pre-executor, correct) + live B: baseline window
  2025-12..2026-11 reproduces the 12-21 memo signs EXACTLY (+0.650/+0.683/
  +0.818/-0.536, CONFIRMED both, rc0) + --p1 and default-mode regressions
  intact (rc unchanged). Degenerate-series branch (zero variance in a
  differenced series) split out of the n<3 message during testing.
- Step-1 memo note corrected: empty window already returns rc2 (not rc0 as
  the 06:03 line recorded); the rc-semantics gap did not exist.

### Step 3: registry stamped, DoD met
- WIND-P2 + WIND-P3 deadline_note stamped PROVISIONAL 2026-12-24: prerequisite
  fetch pass (ci-aggregates-fetch && svk-frr-backfill, after 2027-05-31) then
  single command 'bin/wind-coupling.py --p2p3'; check lines upgraded from
  'same coupling analysis, extended window' to the command shape.
- open_threads: wind-p2p3-fd-vs-level added (SE4 fd-vs-level for P3; user
  veto window open until 2027-06-01, same pattern as wind-p1-ops-confirm).
- DoD: (1) data path proven [step 1], (2) baseline signs reproduced [step 1
  + live B re-verified through the new mode], (3) verdict mode exists [step 2],
  (4) operationalization stamped [step 3], (5) mirror synced [this tick].
