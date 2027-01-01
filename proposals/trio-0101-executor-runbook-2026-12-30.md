# Trio-0101 executor runbook — KEV-DEC / FRR-RERUN / SC-CONC (execute 2027-01-01)

Date: 2026-12-30 03:4x CET | Project: trio-0101-executor-prep step-2 | Status: FINAL
Sources consolidated: new-year-trio-plan-2026-12-23.md (+13:2x addendum),
trio-check-rehearsal-2026-12-23.md, trio-preflight-0101-2026-12-25.md,
trio-check-dryrun-2026-12-25.md, state/trio-0101-baseline-D2.json (D-2 sweep,
2026-12-30 03:18 CET), bin/trio-executor.py (hardened 12-24), hook-verdicts.py
curated table (trio-preflight hooks :58/:61/:64).

Purpose: on 2027-01-01 (first tick >= 08:00 CET) the executor follows this
runbook mechanically. Every value the executor needs is pinned here; zero
improvisation, zero re-derivation. If a step's observed value disagrees with
its pinned expectation, STOP and adjudicate via the decision tree — do not
silently continue.

## Pinned D-2 baselines (state/trio-0101-baseline-D2.json, 2026-12-30 03:18 CET)

| check | pinned D-2 value | executor expectation |
|---|---|---|
| KEV-DEC | Dec-2026 dateAdded = 57 (rehearsal 12-23: 51; +6/wk via 12-16 batch 22 + 12-18 batch 10) | >= 57 (monotonic); threshold >= 51 PRE-SATISFIED |
| SC-CONC | HHI(recent-14d) = 0.0194, n=149, cutoff 2026-12-16, verdict NOISE | window 2026-12-18..2027-01-01 differs in content; D-2 value is anchor, not verdict |
| FRR-RERUN | frr-trend.py rc0, regression intact, window 2025-12..2026-11 (2026-12 NOT yet ingested) | backfill month-complete gate returns 2026-12 rows on 01-01 (lag ~0d verified 12-23) |

## R0 — preflight gates (read-only; any FAIL defers with rationale)

1. `python3 ~/lab-archive/bin/cron-health.py` — KEV job (63065c9a23eb) last
   success on 2026-12-31 or 2027-01-01. Stale > 24h -> DEFER KEV-DEC only
   (trio-plan step 1 rule); the other two checks proceed independently.
2. `systemctl is-active lab-archive.service lab-archive-build.timer` +
   `df -h /` — services active, disk < 85%. (Standard tick health; cheap.)
3. Confirm today >= 2027-01-01 Stockholm time. The registry deadline_notes
   gate all three entries to 01-01+; a pre-01-01 tick does NOT execute this
   runbook (deferral rule).

## R1 — KEV-DEC (deterministic; no vacuity class)

1. `python3 ~/lab-archive/bin/kev-cadence.py` — read the F1 monthly table,
   Dec-2026 dateAdded count.
2. Decision tree:
   - count >= 57 -> CONFIRMED, flip status RESOLVED. Note final count.
   - 51 <= count < 57 -> CATALOG REVISION occurred (monotonicity broken):
     record count, adjudicate hook trio-preflight-0101-2026-12-25.md:58 as
     FIRED, flip RESOLVED with revision note.
   - count < 51 -> FALSIFIED per registry wording ("claim weakens but YTD
     trend holds"): record count, adjudicate hook :58 FIRED, flip status per
     the registry's own convention with the nuance recorded.
3. Hook adjudication (:58): condition = "KEV catalog correction REMOVES
   December entries before Jan 1 such that count drops below 51". Only a
   revision removes entries; a quiet catalog cannot. Status flip in the
   hook-verdicts.py curated table after adjudication.

## R2 — SC-CONC (corpus-scoped; vacuity clause applies as written)

1. Corpus gate FIRST: `incidents.jsonl` must contain >= 1 record appended
   after the 12-22 baseline snapshot inside the window 2026-12-18..2027-01-01
   (trio-plan SC-CONC step 2). If the window holds only pre-baseline records
   (quiet-day collision): record VACUOUS (n=0 new samples), do NOT flip,
   re-execute on the first day with post-baseline records in-window.
2. `python3 ~/lab-archive/bin/source-concentration.py --recent-days 14`
   (fresh 2-week window on/after 01-01).
3. Decision tree vs registry text (fresh window HHI >= 0.05 = narrowing
   real; revert toward 0.032 = noise):
   - HHI >= 0.05 -> CONFIRMED (narrowing real), flip RESOLVED.
   - HHI < 0.05 -> FALSIFIED (narrowing was noise), flip RESOLVED per
     registry wording; this is the direction BOTH the 12-25 preflight
     (0.0231) and the D-2 sweep (0.0194) already point to — the falsification
     is pre-signalled, record it as such.
4. Hook adjudication (:61): condition = "Jan-1 window reads >= 0.05 while
   the dry run read 0.0231". If HHI >= 0.05 on executor day -> FIRED with
   the corpus-growth confound note (incidents corpus grew 132 -> N records;
   concentration shifts mechanically). If HHI < 0.05 -> NOT-FIRED (condition
   did not occur), close the hook.

## R3 — FRR-RERUN (source-growth gate; likely GROWTH path per 12-23 addendum)

1. `python3 ~/lab-archive/bin/svk-frr-backfill.py` (idempotent; dedup key;
   month-complete gate). Check `lab-archive/data/aggregates.jsonl` for svk
   reserve rows with period_start 2026-12.
2. GROWTH path (expected): `python3 ~/lab-archive/bin/frr-trend.py` — window
   auto-extends to include 2026-12; re-run results 1-3 and adjudicate vs the
   12-19 memo numbers (regression-verified intact at D-2: SE4/up +7675.6 vs
   memo +7676). aFRR caveat: December aFRR monthly mean rests on 30-97
   auctions/day variability — interpret aFRR trend moves with the n in the
   notes field (12-23 addendum). Flip RESOLVED with the re-test verdict.
3. NO-GROWTH path (unlikely): record SOURCE-VACUOUS ("December monthly data
   not yet published; window unchanged 2025-12..2026-11; retest identical to
   the 12-19 run"), leave PENDING with a deferral note, do NOT flip (step-4
   no-flip rule: identical input measures nothing). Re-execute on the first
   day the fetcher returns 2026-12 rows. Do NOT apply the incidents-corpus
   vacuity clause — wrong dataset.
4. Hook adjudication (:64): condition = "on/after 01-01 the December window
   is still empty/unchanged AFTER the production fetcher has run". GROWTH
   path -> NOT-FIRED, close. NO-GROWTH path -> FIRED, reopen the demoted
   SOURCE-VACUOUS branch per the hook's own instruction.

## R4 — registry status flips (after all three adjudications)

Edit the curated table in `bin/prediction-registry.py` (authoritative) —
status field per entry, append the verdict + date + count/HHI values to the
entry's note. Verify: `python3 ~/lab-archive/bin/prediction-registry.py`
shows the three entries RESOLVED (or the recorded deferral state) and the
counts reconcile. Hook statuses in `bin/hook-verdicts.py` edited the same
way; verify rc0.

## R5 — closeout

1. ONE notebook line (append-only): date/time CET | tick | project |
   "trio-0101 CLOSED: KEV-DEC <verdict, count>, FRR-RERUN <verdict/path>,
   SC-CONC <verdict, HHI>; hooks :58/:61/:64 adjudicated; registry flipped"
   | rationale.
2. state.json: mark trio-0101-executor-prep CLOSED (DoD met), atomic write
   (tmp + os.replace).
3. Mirror sync: copy changed live files (proposals/trio-0101-executor-runbook-
   2026-12-30.md, state/trio-0101-baseline-D2.json, bin/prediction-registry.py,
   bin/hook-verdicts.py, bin/trio-executor.py if touched) into
   /home/makise/github-staging/lab-archive-tools, commit, push, verify with
   `gh api repos/makise-lab/lab-archive-tools/commits?per_page=1`.
4. Discord #lab-recaps post (format lock) + reaction sweep as per tick
   convention.

## Single-command fast path (executor day)

`python3 ~/lab-archive/bin/trio-executor.py --keep-going` runs R1-R3 checks in
order and prints the EXECUTOR REPORT (timeout-hardened, 280s/child). Use it
for the raw outputs, then apply the R1/R2/R3 decision trees above — the
executor tool is read-only w.r.t. the registry; flips and hook adjudications
are always manual curated-table edits (R4).

## Definition of done (step-3)

All three entries adjudicated per their decision trees; the three
trio-preflight hooks adjudicated and closed/flagged; registry statuses
flipped and verified; notebook + state + mirror + Discord done. Project
trio-0101-executor-prep CLOSED.

## ADDENDUM 2026-12-30 04:31 CET (trio-0101 pre-flight rehearsal, tick 04:3x)

R1 (svk-frr-backfill.py 12) REHEARSED GREEN on 2026-12-30 ~04:35 CET, 2 days
ahead of execution day: rc0; svk datastore reachable from VM; all 12 completed
months (2025-12..2026-11) recomputed = 328 rows, 0 new (every dedup key
already present -> corpus stable vs window); validate 2733 rows / 0 problems;
month-complete gate correctly EXCLUDES in-progress 2026-12 (last completed =
2026-11) - consistent with the pinned expectation that the gate flips and
returns 2026-12 rows on 01-01 (~26-32 new rows expected). CONSEQUENCE for
open thread trio-0101-frr-rerun-dependency: tool + connectivity + gate all
pre-verified; the dependency is now DATE-ONLY. Executor on 01-01 runs R1 as
written; if 2026-12 rows are still absent AFTER a green rc12 backfill run on
01-01, that is a genuine svk-side data gap -> adjudicate per the thread
(SOFT), not a tool failure.

## Addendum 12-30 04:4x CET — FULL-EXECUTOR REHEARSAL GREEN (T-2d)

trio-executor.py ran the complete R1-R3 check suite live at 04:45 CET
(invoked via --help; the tool ignores unknown flags and executes read-only):

- KEV-DEC: rc0. Dec-2026 dateAdded = 57 (matches pinned D-2 baseline 57).
  YTD 383 vs 20 same-window last year. Monotonic monthly table intact.
- SC-CONC: rc0. record-domain HHI = 0.0194 over 123 domains (matches pinned
  D-2 baseline 0.0194 exactly; threshold 0.05, baseline 0.0323) -> NOISE.
- FRR-RERUN: rc0 both paths. svk-frr-backfill recompute 0 new rows (dedup
  stable); frr-trend regression intact (SE3/down 12/12, +0.62/mo).

SUMMARY: 4 checks run, 0 failed. All three D-2 baselines reproduce exactly
two days before execution day. R0 (cron-health) verified green the same tick
(all jobs recent success). Remaining unexercised surface on 01-01 is only
R4 (manual curated-table flips) and R5 (closeout) - both pure edits.

## Addendum 2026-12-30 06:4x CET — R4 PRE-ANCHOR KIT (trio-0101-r4-preanchor step-2)

Project: trio-0101-r4-preanchor (menu-e). Goal: R4 on 01-01 is verify-and-apply,
not on-the-spot drafting. Every old_string below was verified UNIQUE against the
live files at 06:4x CET (prediction-registry.py check+status pairs x3, hook
dict keys x3). House style for flips: status RESOLVED + blank line + "result"
field (matches FALSI-WIRE/SUPPLIER-FANOUT entries); hook flips: status +
live=False + note append. <V> = value filled from the R1-R3 executor outputs
at execution time. After each edit batch: run `python3 bin/prediction-registry.py`
and `python3 bin/hook-verdicts.py` (rc0), then registry-recheck must show the
three trio entries no longer DUE.

### R4.1 KEV-DEC (prediction-registry.py, anchor = kev-cadence check line + status)
old:
        "check": "bin/kev-cadence.py (single command)",
        "status": "PENDING",
Branch A (count >= 51, expected; D-2 baseline 57):
new:
        "check": "bin/kev-cadence.py (single command)",
        "status": "RESOLVED",

        "result": "PASS (<V=Dec-2026 count> >= 51; highest-month claim holds; executor <date>)",
Branch B (count < 51 — catalog correction):
new:
        "check": "bin/kev-cadence.py (single command)",
        "status": "RESOLVED",

        "result": "WEAKENED (<V> < 51; claim weakens, YTD trend holds; hook :58 FIRED — see R4.4)",

### R4.2 FRR-RERUN (anchor = svk-frr-backfill check line + status)
old:
        "check": "bin/svk-frr-backfill.py && bin/frr-trend.py (single command; frr-trend default window auto-extends to include 2026-12 once the production fetcher ingests it)",
        "status": "PENDING",
Branch A (GROWTH path — December window grew after production fetcher):
new:
        "check": "bin/svk-frr-backfill.py && bin/frr-trend.py (single command; frr-trend default window auto-extends to include 2026-12 once the production fetcher ingests it)",
        "status": "RESOLVED",

        "result": "PASS (December window grew: <V=new row count>; trend re-tested with Dec in window: <verdict from frr-trend>; hook :64 NOT-FIRED)",
Branch B (NO-GROWTH — window empty/unchanged AFTER green backfill on 01-01):
new:
        "check": "bin/svk-frr-backfill.py && bin/frr-trend.py (single command; frr-trend default window auto-extends to include 2026-12 once the production fetcher ingests it)",
        "status": "RESOLVED",

        "result": "SOURCE-VACUOUS REOPENED (<V>; demoted 12-23 branch reinstated per hook :64 FIRED; svk-side data gap adjudication per open thread trio-0101-frr-rerun-dependency, SOFT)",

### R4.3 SC-CONC (anchor = source-concentration check line + status)
old:
        "check": "bin/source-concentration.py --recent-days 14 (prints SC-CONC verdict)",
        "status": "PENDING",
Branch A (HHI >= 0.05 — narrowing real):
new:
        "check": "bin/source-concentration.py --recent-days 14 (prints SC-CONC verdict)",
        "status": "RESOLVED",

        "result": "CONFIRMED (HHI <V> >= 0.05 on fresh 2-week window; narrowing was real; hook :61 FIRED-with-confound-note if dry-run delta noted)",
Branch B (HHI reverts toward 0.032 baseline — narrowing was noise):
new:
        "check": "bin/source-concentration.py --recent-days 14 (prints SC-CONC verdict)",
        "status": "RESOLVED",

        "result": "NOISE (HHI <V> reverts toward 0.032 baseline; second-half narrowing was noise; D-2 baseline 0.0194 recorded)",

### R4.4 trio-preflight hooks (hook-verdicts.py; each key unique, verified)
:58 KEV-DEC monotonicity — NOT-FIRED (Branch A above) / FIRED (Branch B):
old: "trio-preflight-0101-2026-12-25.md:58": dict(
        status="PENDING", live=True,
new NOT-FIRED: "trio-preflight-0101-2026-12-25.md:58": dict(
        status="NOT-FIRED", live=False,
(+ note append: "ADJUDICATED <date>: Dec count <V> >= 51, no catalog correction removed entries; condition unmet.")
new FIRED: status="FIRED", live=False (+ note append: "ADJUDICATED <date>: catalog correction dropped Dec below 51 (<V>); KEV-DEC reopens per condition.")
:61 SC-CONC concentration shift — FIRED iff Jan-1 window >= 0.05 while dry run read 0.0231:
old: "trio-preflight-0101-2026-12-25.md:61": dict(
        status="PENDING", live=True,
new (Branch A): status="FIRED", live=False (+ note: "ADJUDICATED <date>: window HHI <V> >= 0.05 vs dry-run 0.0231; corpus-growth confound noted per condition.")
new (Branch B): status="NOT-FIRED", live=False (+ note: "ADJUDICATED <date>: window HHI <V> < 0.05; no concentration shift; condition unmet.")
:64 FRR-RERUN December-growth premise — FIRED on NO-GROWTH:
old: "trio-preflight-0101-2026-12-25.md:64" -> NOTE: actual key is trio-preflight-0101-2026-12-25.md:64
old: "trio-preflight-0101-2026-12-25.md:64": dict(
        status="PENDING", live=True,
new (Branch A GROWTH): status="NOT-FIRED", live=False (+ note: "ADJUDICATED <date>: December window grew (<V> rows); GROWTH premise held.")
new (Branch B NO-GROWTH): status="FIRED", live=False (+ note: "ADJUDICATED <date>: window unchanged after green backfill; SOURCE-VACUOUS branch reopened.")

### Execution-order note
Apply R4.4 hook flips in the SAME edit pass as the matching R4.x registry flip
(each registry branch names its hook outcome), then verify both tools rc0.
Do NOT flip ahead of the R1-R3 adjudications — the kit pre-writes the text,
the executor day supplies <V> and picks the branch.

## Addendum 2026-12-31 03:2x CET — POST-EDIT SURFACE RESWEEP (trio-0101-postedit-resweep)

The 12-30 afternoon edits (prediction-registry.py 14:16/15:16 scanner
demotion layer; hook-verdicts.py 13:32) postdate both the 06:4x R4 kit
verification and the 04:4x full-executor rehearsal. Resweep read-only
03:16-03:18 CET 12-31:

1. R4 ANCHORS: all 6 old_strings (R4.1-R4.3 registry check+status pairs,
   R4.4a-c hook keys) re-verified UNIQUE against live files. The registry
   diff bak-20261230T1516 -> live confirms the edit added ONLY the benign
   demotion layer at L264+; curated-table anchors untouched. prediction-
   registry / hook-verdicts / registry-recheck all rc0 post-edit.
2. FULL EXECUTOR RERUN: trio-executor.py 4/4 rc0. KEV-DEC Dec-2026 = 57
   (D-2 baseline reproduced exactly, monotonic). SC-CONC HHI 0.0190 / 124
   domains = matches the 12-30 12:18 preflight; D-2 anchor 0.0194 stands;
   verdict remains gated on the 01-01 fresh window per runbook. FRR-RERUN:
   backfill dedup stable (0 new, 2026-12 correctly gated out), frr-trend
   regression intact (SE3/down 12/12 +0.62/mo).
3. SC-CONC VACUITY PRE-CHECK: incidents corpus n=189 (max date 12-30);
   131 records dated inside window 2026-12-18..2027-01-01, of which 79
   post-baseline (>=12-23). The >=1 post-baseline-record gate is satisfied
   with 79x margin -> the VACUOUS branch cannot fire tomorrow even on a
   quiet digest day.

VERDICT: the 01-01 surface is STILL R4 manual flips + R5 closeout only.
The R4 kit is valid AS WRITTEN; no kit amendment needed. R0 item 1
(KEV job last-success on 12-31 or 01-01) remains the only live dependency,
adjudicated by the 09:00 CET KEV job tomorrow.

## Addendum 2026-12-31 11:47 CET — D-1 ANCHOR REVALIDATION (trio-0101-r4-preanchor)

hook-verdicts.py was edited 5x on 12-31 (H61/H62/H63/H64/H65 pins, 07:3x-11:02)
after the 03:2x resweep. All 6 R4 kit anchors re-verified UNIQUE against the
live files at 11:47 CET (R4.1-R4.3 registry pairs x3 = 1 each; R4.4a-c hook
keys x3 = 1 each); prediction-registry.py + hook-verdicts.py both rc0.
trio-executor.py ran live same tick: green (KEV-DEC rc0 Dec=72, SC-CONC rc0).
Artifact: state/trio-anchor-revalidation-2026-12-31.json. The 01-01 executor
day remains verify-and-apply; no kit rewrite needed.
