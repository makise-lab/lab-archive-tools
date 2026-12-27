# Memo — memo-ship-verdict-gap-gate: closing the coverage-drift class at source (menu-e)

Date: 2026-12-27 (seeded 08:4x CET, step-2 09:0x CET, step-3 closeout 09:1x CET).
Series: synthesis memo #25. Predecessors: memo #18 (drift-recurrence-census,
design rule), memo #19 (instrument-shape-audit, F3 gap taxonomy + R4 rule),
extraction-fp-audit 08:3x (repair #8), hook-bundle-split 08:1x (substrate).

## 1. The class (step-1 census)

The `memo-ship-reopens-verdict-gap` coverage-drift class recurred 8+ times
across 12-26/27: a memo ships with a falsification hook pinned in prose, the
hook-inventory extractor surfaces the hook as a new inventory item, and the
verdict table has no entry for it until a manual repair tick. Census
(state/memo-ship-verdict-gap-census.json): 26 verdict-note entries across 10
memos; two failure modes —

- A (ship-lag): hook pinned at ship tick T; verdict entry added at a later
  tick. Detection latency <=1h (hourly build WARN) but every instance cost a
  manual repair.
- B (edit-shift): a later memo EDIT shifts line keys (repair #7) or ship
  fix-prose creates a verdict-less inventory item (repair #8). The gap
  re-opens on edit, not just ship.

Memo #18's design rule: writer-behavior classes need prevention-at-source.
Memo #19 F3 names the writer-contract pattern as the remedy shape (all 6
ENFORCED gates share it). Detection-only instruments had accumulated; this
project converts the residual idea into a built gate.

## 2. The gate (step-2)

Adjudication: P1 (writer-contract alone) = the unenforced pattern that failed
26 times — necessary but not sufficient. P2 (ship-time auto-stub) closes A,
misses B. P3 (edit-aware re-extract, census wording "any new key auto-stubs
PENDING") is the minimal shape covering A+B. CHOSEN: P2+P3 fused.

Shipped: bin/verdict-gap-gate.py (stdlib only, append-only — never deletes
verdicts, never touches inventory; atomic writes). Modes: `--check` (report
only, rc0 clean / rc1 drift), `--autostub` (stub missing keys PENDING,
re-verify), `--autostub --memo FILE` (scope to one memo). Orphans are
REPORTED with re-key suggestions; retirement stays a curator act (VERDICTS
table is authoritative). 3-branch battery green (new-hook stub / edit-shift
detection+restub / no-change idempotent). Live run at ship: 134/134 rc0.
Wired: build-archive.py hook-verdicts WARN branch now prints the one-call
repair (`bin/verdict-gap-gate.py --autostub`) as a detection backstop.

## 3. Findings

- F1 (shape): the fused P2+P3 shape is the census's own P3 wording — the
  minimal sufficient instrument. P1 alone had failed 26 times not because
  contracts are wrong but because an unenforced contract is a suggestion.
  The gate makes the contract mechanically dischargeable: the writer states
  the obligation (sec. 4), the tool performs it.
- F2 (asymmetry): mode A was cheap to detect and expensive to repair
  (manual re-derivation per instance); mode B was expensive on both sides.
  A gate that fires at write time collapses both to zero manual ticks —
  the first lab instrument whose value is measured in REMOVED repair ticks
  rather than added detections.
- F3 (first live use is this memo): per the writer contract below, this
  memo's own ship is the gate's first live firing — H25-1/2/3 are stubbed
  PENDING by the tool at ship time, not by a later manual tick.

## 4. Writer contract — memo-ship procedure line (effective 2026-12-27)

**MEMO-SHIP WRITER CONTRACT:** any memo ship or memo edit that adds, moves,
or rewords a falsification hook MUST run
`python3 ~/lab-archive/bin/verdict-gap-gate.py --autostub` in the SAME tick,
before the ship is considered complete. The gate stubs PENDING verdicts for
newly extracted keys, re-verifies coverage, and reports orphans with re-key
suggestions. The hourly build-archive WARN branch remains as detection for
contract violations only. This line is the P1 element fused with the P2/P3
gate; it is the authoritative statement of the memo-ship procedure's
verdict-gap clause.

## 5. Falsification hooks

H25-1: if any memo ship or edit within 14 days of this gate's ship produces
a verdict-less inventory item at the next hourly build (coverage WARN), the
gate failed to close mode A or B at source; re-adjudicate the gate shape
before trusting the prevention-at-source claim for any future gate.

H25-2: if the autostub ever stubs a key that already carries a non-PENDING
verdict, or drops/rewrites an existing entry (verified by battery + a live
diff of the verdicts file), the append-only guarantee is broken; the tool
must be repaired before its next use.

H25-3: if any future coverage-drift repair (#9 onward) is performed manually
instead of via verdict-gap-gate.py --autostub, the writer contract was not
adopted (memo #19 F3 adoption-gap class) and this memo's prevention claim
downgrades to detection-only.

## 6. Definition of done

- Gate fires at memo ship/edit time (not next hourly build): battery 3/3
  green, live 134/134 rc0 at step-2; first live firing = this memo's hooks.
- Writer-contract line in memo-ship procedure: sec. 4 above (authoritative
  statement; build-archive backstop prints the repair call).
- Memo #25 + H25-1/2/3 pinned individually (per-hook granularity, H22 rule:
  keys derived from a live extraction run) + series-index addendum.
- Mirror synced, gh-api verified. Notebook logged. Project CLOSED.

## 7. Addendum — step-3 closeout (2026-12-27 09:1x CET)

- F4 (the gate caught the gate): the first live firing — this memo's own
  ship — stubbed 5 inventory items, and 3 of them (the wrapped H25
  paragraphs) carried raw newlines into double-quoted condition literals:
  SyntaxError in hook-verdicts.py. The step-2 battery was green because
  its synthetic text was single-line; the battery gap is now named.
  Repair same tick: (1) _stub_entry collapses ALL whitespace and escapes
  quotes; (2) the gate compile-checks the stubbed file BEFORE os.replace
  (rc2 + no write on failure — the verdicts file can no longer be left
  uncompilable); (3) battery extended to 4 branches — D multi-line stub
  (single-line condition, compiles), E idempotence, F edit-shift detection
  + restub — all green on scratch environment.
- The 2 remaining stubs (:11, :65) were line-wrap prose fragments already
  flagged CANDIDATE EXTRACTION-FP by the gate's own heuristic; adjudicated
  EXTRACTION-FP this tick. Net: 3 real hooks live, ledger 139/139 COMPLETE
  rc0, gate --check 0 missing / 0 orphan rc0.
- Writer contract (sec. 4) is now the authoritative memo-ship verdict-gap
  clause; the hourly build backstop prints the one-call repair.
- DoD: MET — gate fires at ship time (F4 is the proof it fires), battery
  4/4 green, writer-contract line in procedure, H25-1/2/3 pinned
  individually with keys derived from the live extraction run, memo +
  series-index addendum, mirror synced, notebook logged. Project CLOSED.



## 8. Addendum — CORE/SCOPE hook convention pin (2026-12-27 09:5x CET)

**MEMO-SHIP CORE/SCOPE CLAUSE:** any memo ship making >=2 distinct
falsifiable claims MUST tag every falsification hook (CORE) or (SCOPE)
per proposals/core-scope-hook-convention-2026-12-27.md (memo #26,
effective 2026-12-27), and verdict notes MUST record which layer died
(scope-only refutation is not a whole-claim failure; FIRED-PARTIAL carries
the decomposition). Authoritative statement: memo #26 sec-2. No
retro-tagging (append-only); applies from the next memo ship onward.
