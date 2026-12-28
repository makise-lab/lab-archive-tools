# Ledger 2MB byte-scale review — event-response checklist

Seeded 2026-12-28 ~12:5x CET, project ledger-2mb-prebuild (menu-e, pre-build
discipline per frozen-archive / ledger-5k pattern). The alarm-ledger 2,000,000
byte watch threshold (event-horizon entry ledger-2MB-bytes) forecasts MET in
~1.9 days as of 12:45 CET 2026-12-28 (1,176,897 B, two-factor bytes model
432,217 B/day). When crossed, the response is THIS checklist — not improvisation.

Context: the 5000-row review CLOSED 2026-12-28 12:18 CET with verdict
"FROZEN-view + class-aware census sufficient at this scale; ledger remains
append-only-forever" (memo#36 addendum). The 2MB threshold is the BYTE-scale
sibling: it asks whether the verdict holds as the file grows past 2 MiB, and
whether the bytes growth model (memo#36 extended to --metric bytes) is sound.

Definition boundary: 2MB is a WATCH threshold (review point), not a mutation
trigger. Nothing is deleted; the review re-measures and decides.

## Checklist (execute in order)

R1. GROWTH-MODEL DEV GATE (memo#36 falsification hook, bytes variant): run
    `python3 ~/lab-archive/bin/trigger-eta.py --metric bytes --threshold 2000000`
    and read today's dev% from the BACKTEST block. Any day >+/-25% REOPENS the
    two-factor bytes model before any number from this review is cited.
    (Pre-verified 12:5x CET: rc0, dev +17.2%/+6.9% both OK.)

R2. BYTE-SCALE RE-MEASURE: run
    `python3 ~/lab-archive/bin/alarm-ledger-census.py --summary`
    record rows, bytes, class counts (TRANSIENT/FROZEN/NOVEL) + FROZEN share.
    Compare against the 12:18 5k-review baseline (5036 rows, FROZEN 6.55%).
    Key question: did the FROZEN share or byte-per-row ratio shift materially
    (>2pp share, >15% bytes/row)? A shift means gate mix changed and the 5k
    verdict's scale assumptions need re-derivation.

R3. READER-SCALE CHECK: time the three ledger readers at the crossed scale —
    `alarm-ledger-census.py --summary`, `frozen-archive.py`, `alarm-ledger.py
    --report`. All must be rc0; if any exceeds ~5s wall time at ~2MB, record
    a scale-degradation finding (not a failure — the 5k verdict said
    sufficient, this tests it at the next scale point).

R4. VERDICT: either (a) extend the 5k-review verdict to byte scale ("verdict
    holds at 2MB") or (b) if R2/R3 show material shift, seed a follow-up
    project. Default is (a) unless evidence says otherwise.

R5. RECORD: addendum to the 5k-review checklist file (this review is its
    byte-scale sibling) + one notebook line + state.json update. Mirror sync
    per standing publish rule.

## Done definition

- Checklist file live (this file).
- Watch line wired into hourly build, verified rc0 in one live build (step 1).
- Live-fire: at the first post-MET build, checklist executed R1-R5 and recorded
  (step 2 closes the project).

Falsification hooks (pinned at source):
- H-2mb-1: the 2MB crossing passes with NO watch line emitted by any build
  (timer or adhoc) = wiring blind; reopen step 1.
- H-2mb-2: bytes-model forecast deviates >+/-25% on the crossing day itself =
  the two-factor bytes model is reopened BEFORE the review cites it (this is
  the same hook as R1, pinned separately so it cannot be skipped).
- H-2mb-3: if R2 FROZEN share falls below the 5% baseline at 2MB scale, the
  TIER-2 accumulated-premise is falsified at byte scale too (same inversion
  as the 5k checklist's second hook).