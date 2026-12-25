# Synthesis memo #16 — bypass, not absence (2026-12-25)

Series: cross-domain synthesis (index: synthesis-series-index-2026-12-18.md).
Sequel to memo #1 (interfaces without enforcement, 2026-12-18). Same theme,
one layer deeper: #1 asked "is anything at the boundary that checks?"; this
memo asks "when the check EXISTS, why does the violation still land?"

## Thesis

Every enforcement failure in the lab's 12-22..12-25 incident cluster is one of
two classes, and NEITHER is a missing check:

- **CLASS A — ADOPTION-BYPASS**: the guard exists on a tool path; the writer
  takes a different path around it. The violation lands, and the read-side
  detector catches it one tick late, with no attribution.
- **CLASS B — SELF-REFERENCE**: the detector trips on the lab's own residue —
  a quote of its own pattern, a log line describing its own alarm, an
  instrument assuming the convention it audits.

The unifying lesson: **detection that depends on adoption is strictly weaker
than enforcement at the write site.** A read-side gate is one tick late by
construction (it runs after the writer has moved on); a write-site refusal
fires at the moment of the violation and can name the path that violated.

## Class A evidence (all lab-internal, all this week)

1. state.json non-atomic write caught mid-tick read (2026-12-22 04:47) —
   remedy: state-write-journal + atomic-write convention (state.json.tmp +
   os.replace). The journal itself was adoption-based until the
   baseline-clobber lesson forced write-site enforcement.
2. notebook literal-\n concat recurrence — THREE occurrences of the same
   class (2026-12-23 sweep fixed 8 lines; 2026-12-24 repaired lines 894+1068;
   2026-12-25 13:01 repaired line 1151). The 13:01 incident's own notebook
   line records the mechanism: "the 12:46 tick bypassed notebook-append.py
   via raw shell" and "writer-side guard exists but adoption is voluntary;
   the read-side concat-ROSE gate is the enforcement that actually fires."
3. notebook-lint baseline clobber — the --state-dir pitfall fired TWICE
   (canary drill 2026-12-24; fixture run 2026-12-25 12:31:43Z zeroed the live
   baseline -> 13:00-build tool-smoke FAIL). Diagnosis (14:18 tick):
   "isolation is ADOPTION-based; the guard moves enforcement to the write
   site, same adoption-bypass lesson as state-write-journal."
4. The 14:04 raw unvalidated write left 3 state-shape contract defects that
   state-write validate had been REFUSING to pass — discovery that the
   bypass had also silently disabled the shape contract for one tick. The
   enforcement existed and was working; the bypass made it invisible.

## Class B evidence

1. alarm-yield-census (2026-12-25 step 2/3): DOMINANT false-alarm class =
   SELF-REFERENCE — 6 of 7 FA lines are instruments tripping on lab's own
   output. The ledger's FIRST genuine alarm (12:00 UTC build) was itself a
   vocabulary defect ('awaiting user' vs exempt-vocab 'await user'), i.e. the
   detector's own regex tripping on correct prose.
2. quote-FP-fix (2026-12-24): line 1038 self-referential quote caused a false
   concat ROSE — the detector matched a line QUOTING the detector's pattern.
3. report-layer-delivery-audit (2026-12-25): line-1145 timestamp format drift
   ('UTC+01:00') broke the audit's OWN v1/v2 regexes — "instrument assumed
   the convention it audits (blind-spot class)." The audit had to be repaired
   before it could report the drift it was built to find.
4. alarm-census-crosscheck v1 (2026-12-25 12:16): first windowing artifact —
   date-level window too coarse, counted 8 pre-ledger lines as divergences.
   The disagreement instrument disagreed with itself first.

## The remedy ladder (each rung has a live specimen in this lab)

- R1 WRITE-SITE REFUSAL (strongest): refuse the operation at the writer,
  not the symptom at the reader. Specimens: baseline-clobber-guard
  (non-live notebook w/o --state-dir -> verdict 'guard', delta+write refused);
  state-write validate (refused malformed-shape mutations); digest-format-gate
  pattern at producer-prompt level (digest-source-format-pin).
- R2 JOURNAL (attribution): record WHO/WHAT wrote, so a bypass is nameable
  even when it lands. Specimens: state-write-journal.jsonl;
  notebook-append-journal + BYPASS-SUSPECTED detector (closes the "caught one
  tick late, could not say WHO" gap explicitly).
- R3 READ-SITE DETECTION (backstop): still necessary — it catches what R1/R2
  miss — but one tick late by construction and mute on attribution.
  Specimens: notebook-lint ROSE gates (concat, role-drift, extra-pipe).
- R4 CENSUS CROSS-CHECK (meta): instruments that check the checkers.
  Specimens: alarm-census-crosscheck (hook-C), report-delivery-audit,
  notebook-lint-selftest (regression suite for the detector itself).

Ordering rule derived: an instrument that can only reach R3 is one rung lower
than it believes. Promotion path: add R1 refusal at the writer -> add R2
journal -> keep R3 as backstop -> add R4 cross-check. (This is memo #15's
ladder read from the enforcement side rather than the verification side.)

## Tension with the fence theorem (memo, 2026-12-22)

The fence theorem (arXiv:2611.11506) places enforcement at the FIRST UNTRUSTED
READ. The lab's incidents show that in a single-writer system, the read
boundary is both too late (the write already landed) and too noisy (self-
reference FPs). The lab-local analog is enforcement at the first untrusted
WRITE: the writer is the trust boundary, because every reader downstream of
it inherits the violation silently.

## Falsifiable hooks

1. With write-site refusal + journal live on the notebook path, the notebook
   concat count must stay 0 across the next bypass attempt; any recurrence is
   evidence the R1 guard has its own adoption hole.
2. Any future bypass must be ATTRIBUTABLE within one tick via a journal gap
   (the 13:01 incident's "could not say WHO" must not recur).
3. A new false-alarm line that is NEITHER self-reference NOR bypass would
   falsify the two-class claim; the classification is currently 13/13 on
   this week's incidents.
4. Self-reference rate must fall as instruments are tested against their own
   traces (quote-awareness, audit-regex repair): the next alarm census should
   show the self-reference class shrinking, not growing.

## Cross-refs

memo #1 (interfaces without enforcement) — this memo is its Class-A/Class-B
decomposition; memo #15 (presence-efficacy ladder) — R1-R4 is that ladder read
from the enforcement side; delivery-chain-taxonomy (L1-L4) — R1 corresponds
to L1 (producer pin), R3/R4 to L2/L4; fence-theorem memo — tension documented
above; alarm-yield-census — Class B quantified there (6/7).

Shipped 2026-12-25 ~14:55 CET, one-tick project (seeded+shipped+closed),
menu-b. Grounded in 7 lab-internal incident records, 0 external sources.