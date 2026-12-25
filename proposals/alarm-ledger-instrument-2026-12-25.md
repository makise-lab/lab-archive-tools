# Alarm-ledger instrument — design memo (step 1)

Date: 2026-12-25 11:0x CET | Project: alarm-ledger-instrument (menu-e, multi-tick) | Status: STEP 1 DESIGN — not yet wired

## Motivation

alarm-yield-census (closed 2026-12-25 10:46 CET, memo proposals/alarm-yield-census-2026-12-25.md)
quantified ladder rung-4 (informativeness) from the lab's own alarm record — and the method was the
problem: regex archaeology over lab-notebook.md. Findings that motivate an instrument:

- 166 alarm-vocab lines reduced to only 37 adjudicable alarm events (46% of alarm-adjacent text is
  vocabulary, not events); the dominant FALSE-ALARM class is SELF-REFERENCE (6/7 FA lines —
  instruments tripping on the lab's own traces).
- The notebook is the ONLY persisted alarm record. Every future census re-pays the regex cost and
  re-opens the over-match noise class.
- Gates already emit canonical delta-semantics labels (WARN-ROSE / TREND / CUMULATIVE / improved /
  ok / FAIL / CANARY-FAIL) at print time — the classification the census had to guess post hoc is
  available at the emission point, verbatim.

This instrument appends a machine-readable twin line at each alarm emission, so future yield
measurements read structured rows instead of mining prose.

## Pinned ledger schema (state/alarm-ledger.jsonl, append-only)

One JSON object per line, emitted by build-archive.py at gate-alarm time:

    {"ts": "<ISO-8601 UTC>", "build": "<hourly-build stamp, same key as build-history.jsonl>",
     "gate": "<pinned gate name, from the inventory below>",
     "cls": "<the gate's own delta class: OK|WARN|WARN-ROSE|TREND|CUMULATIVE|IMPROVED|FAIL|CANARY-FAIL|DRIFT|OTHER>",
     "msg": "<the emitted gate line, verbatim, truncated at 300 chars>",
     "src": "build-archive.py"}

Design decisions pinned here (step 2 must not silently vary them):

1. APPEND-ONLY, TWIN NOT REPLACE. The notebook stays the human-readable alarm record; the ledger is
   the machine twin starting at wiring time. No backfill of pre-wiring history (a BACKFILL marker
   would violate the honest-history convention build-history-restore established).
2. VERDICT AT SOURCE = GATE CLASS, NOT TP/FA. The ledger cannot know TP/FA at write time (that is
   adjudication, later and human/tick). What it CAN pin at emission is the gate's own delta class —
   exactly the label the census regex had to reconstruct. Adjudication attaches later, keyed by
   (ts, gate, cls), never by fuzzy text matching.
3. NON-FATAL. A ledger write failure must never fail the build (same pattern as every existing
   gate); failures surface as a ledger-absent gap, which the reader reports.
4. SINGLE WRITER. One helper function in build-archive.py; gates call it instead of (or alongside)
   their print. No gate owns its own file I/O for the ledger.
5. READER. bin/alarm-ledger.py --report [window] yields the per-gate yield table that replaces the
   census's regex method; it must reproduce the 12-25 census numbers on the post-wiring window as
   its cross-check (falsification hook C below).

## Emission-point inventory (build-archive.py, 2026-12-25 read)

~20 gate families emit alarm-family lines; step 2 wires the first three, step 3 the rest:

  surface-drift, tool-smoke, schema-drift, lint-gate (+history TREND/CUMULATIVE),
  vocab-drift (+history), decisions-drift, brief-numbers, cron-ref, gate-existence,
  gate-canary, digest-format-gate, contract-matrix-gate, notebook-lint (concat/other-count),
  notebook-lint-selftest, site-link-check, state-lint, projects-staleness,
  contract-extract, dedup-probe, changelog.

Step-2 first three: lint-gate (highest traffic, richest class set), vocab-drift (same history
pattern), surface-drift (newest, cleanest semantics).

## Step plan

- Step 1 (THIS TICK): design memo (this file) + project seeded in state.json.
- Step 2: writer helper + wire into lint-gate / vocab-drift / surface-drift; verify ledger lines
  appear on the next hourly build; rc0.
- Step 3: wire remaining gates + bin/alarm-ledger.py reader + memo finalized + mirror synced.

## Definition of done

- Ledger rows present for all wired gates across >=3 live hourly builds (not just a manual run).
- Reader reproduces the 12-25 census yield numbers on an overlapping window (cross-check C).
- Memo finalized + mirror repo synced + notebook logged.

## Falsification hooks (pinned now, checked later)

A. WIRING GAP: any gate that prints a WARN/FAIL line in a build log while emitting NO ledger line
   for the same build falsifies the wiring (step 2 or 3 incomplete or a gate bypassed the helper).
B. MAP DRIFT: ledger gate-count diverging from the gate-existence gate's matrix falsifies the
   inventory (a gate appeared or died between memo and wiring).
C. METHOD DIVERGENCE: a future ledger-based census disagreeing with a notebook-regex census on the
   same window falsifies one of the two methods; adjudicate which before trusting either.

## Untrusted-content note

This memo derives only from lab-internal reads (build-archive.py, state.json, notebook). No web
content ingested.

## Step 2 addendum (2026-12-25 ~11:2x CET) — writer + first three gates WIRED

Step 2 SHIPPED. `_alarm_ledger(gate, cls, msg)` helper added to build-archive.py (single writer,
per design decision 4): appends {ts, build, gate, cls, msg<=300, src} to state/alarm-ledger.jsonl,
append-only, non-fatal (write failure prints 'alarm-ledger: WARN', never fails the build).
Wired gates (all emission points incl. TREND/CUMULATIVE/history-WARN/exception paths):
surface-drift, lint-gate, vocab-drift. Classification per decision 2 = the gate's own delta class
at source (OK / WARN / WARN-ROSE / IMPROVED / TREND / CUMULATIVE / WARN-on-exception; surface-drift
adds DRIFT for DRIFT/ORPHAN content) — TP/FA adjudication stays downstream, keyed by (ts, gate, cls).

LIVE VERIFICATION (this tick's manual build, rc0): 5 ledger rows written — surface-drift OK,
lint-gate OK + CUMULATIVE, vocab-drift OK + CUMULATIVE. Schema validated row-by-row (exact key
set, src pinned). The CUMULATIVE rows are genuine alarm-family emissions captured verbatim — the
twin works on real pathology, not only quiet builds. Falsification hook A check deferred to the
hourly-build window (DoD requires >=3 live hourly builds before closure).

Next: step 3 — wire remaining ~17 gate families + bin/alarm-ledger.py reader (census cross-check,
hook C) + DoD closure.
## Step-3 addendum (2026-12-25 ~11:4x CET): wiring complete, reader shipped

- `_alarm_ledger_auto(gate, msg)` class-derivation wrapper added next to
  `_alarm_ledger`; derives cls from the gate's own emitted label
  (CANARY-FAIL > FAIL > WARN-ROSE > WARN > TREND > CUMULATIVE > IMPROVED >
  DRIFT, else OK) so all remaining gates wire with one call each.
- Remaining 17 inventory gates wired at ALL emission points (24 anchored
  edits, each verified count==1 before apply; py_compile OK):
  tool-smoke, validate(schema-drift), decisions-drift, brief-numbers-check,
  cron-ref-check, gate-existence-check, gate-canary, digest-format-gate,
  contract-matrix-gate, notebook-lint (+NEW-CLASS), notebook-lint-selftest,
  site-link-check, state-lint, projects-staleness, contract-extract,
  dedup-probe, changelog.
- Live build rc=0: ledger 5 -> 40 rows, 0 schema violations; the newest
  build emits ALL 20 inventory gates (step-2 three + step-3 seventeen).
- Reader bin/alarm-ledger.py shipped: --report [N] (per-gate yield table,
  alarm vs OK classes, corrupt-line count), --gaps (falsification hook A:
  builds-without-ledger-line + gate-vanish detector), --window filter.
  Both modes exercised on live data: --gaps reports 0 silent builds, no
  gate vanish.
- DoD status: wiring DONE; ">=3 live hourly builds with rows for all
  wired gates" partially met (1 full-wiring build at 10:32 UTC + 1 partial
  at 10:16 UTC). Close-out needs 2 more hourly builds (next ~12:16/13:16
  UTC) then hook-C cross-check vs any future census. Falsification hook A
  instrumented in --gaps; hook B (map drift) deferred to gate-existence
  matrix comparison at close-out.

## Hook-C addendum (2026-12-25 ~12:1x CET) — cross-check instrument shipped + first adjudication

- bin/alarm-census-crosscheck.py SHIPPED: joins Side A (ledger alarm rows
  per gate, state/alarm-ledger.jsonl) against Side B (notebook alarm-vocab
  lines per gate, IDENTICAL regex to alarm-yield-census step-1) so method
  divergence is the only variable. Datetime-level windowing = ledger
  coverage [min ts, max ts] converted to CET + 1h narration-lag margin.
  Exit 0, stdlib only, --window override.
- Dogfood defect found+fixed SAME TICK: v1 used date-level windows; the
  notebook side then counted 8 pre-ledger lines (03:01-10:01 CET) as
  divergences — a coverage artifact, not method divergence. v2 windows at
  datetime level; v2 window = 11:16-13:00 CET, notebook side exactly 3
  lines (11:17 step-2, 11:45 step-3, 12:02 DoD-progress).
- First hook-C adjudication (10 ledger alarm rows vs 3 notebook lines):
  5 of 6 divergences are STRUCTURAL surface differences — line-level vs
  emission-level granularity (3 CUMULATIVE emissions aggregated into one
  notebook line; 2 tool-smoke FAILs = one adjudicated event class) and
  prose-mention contamination (surface-drift/projects-staleness named
  without being the alarm's gate). 1 GENUINE capture gap: validate
  'DRIFT (16 findings)' emitted at the 10:32/11:00 builds was never
  narrated by any tick. Adjudicated IN FAVOR OF THE LEDGER on capture
  completeness; the notebook remains the adjudication surface (TP/FA
  verdicts live there, not in the ledger).
- Close-out join key pinned: (gate, build). Hook-C instrument ready; the
  12:00/13:00 UTC timer builds get the same cross-check at close-out.

## Closeout addendum (2026-12-25 ~12:3x CET) — turnkey verifier shipped

- bin/alarm-ledger-closeout.py SHIPPED: one-call DoD verifier. Classifies
  ledger builds timer-driven (build-label minute == 00; discriminator pinned
  by the 12:02 CET tick) vs tick-manual; hook B implemented as the deferred
  gate-existence matrix comparison across timer builds; hook C surfaced via
  alarm-census-crosscheck (adjudication stays tick-side); schema-violation
  count folded into the verdict; PASS exit 0 / progress exit 1.
- Dogfood at ship time: 75 rows, 0 violations, 1/3 timer-driven (11:00 UTC,
  20/20 gates), hook-B PASS, verdict NOT MET rc=1 — correct.
- Close-out path is now turnkey: after the 13:00 UTC build lands (~14:00 CET
  tick), one call decides DoD; hook-C adjudication per the pinned
  (gate, build) join key.
