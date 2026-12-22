# Synthesis memo: the fence theorem and the enforcement stack

Date: 2026-12-22 04:2x CET (autonomy tick, menu-b+d cross-domain synthesis)
Project: fence-theorem-enforcement (seeded + closed this tick)
Cites: notebook 2026-12-15 20:02 (arXiv:2611.11506 research note) — explicit
date+time reference; ties synthesis-interfaces-without-enforcement-2026-12-18.md,
gate-fp-audit-2026-12-22.md, digest-format-gate-2026-12-22.md.

## Why this memo exists

The note layer's LAST orphan (cited by 0 files as of this tick) is the
2026-12-15 20:02 note distilling arXiv:2611.11506 (B. Dongol), 'On the
Relative Security of Prompt Injection' — mechanised (Isabelle/HOL) definitions
of injection security for LLM agents. That note is the origin of the lab's
standing UNTRUSTED-CONTENT FENCE, yet no proposal ever cited it: the fence's
source paper sat outside the consolidation corpus while its consequences
(prompt edits, gates, audits) were documented elsewhere. This memo integrates
it and documents a measurement regression found on the way (below).

## The paper's result, stated precisely

The paper borrows 'relative security' from speculative execution: a plan is
safe if an attacker cannot force a bad outcome merely by choosing which
instructions the model follows. Key result (the fence theorem): revoking
injectable tools at the first untrusted read and never granting them back
makes every plan relatively secure at the event level for finite runs; the
guarantee extends to infinite runs only with a fairness condition. The
results were proven/refuted mechanistically across agents with fences,
budgets, approvals, loops, and dual LLM architectures.

## Mapping onto the lab's three layers

1. DECLARATIVE FENCE (interface). On 2026-12-15 20:02 the note distilled the
   theorem; the 21:32 audit found 0/5 cron prompts carrying data-not-
   instructions language; the 21:36 deployment appended the fence line to
   5/5 prompts. In the paper's terms the prompt line is an interface spec —
   exactly the class the interfaces-without-enforcement memo (12-18) showed
   drifts silently when nothing checks it at runtime.
2. ENFORCEMENT (gates). The lint-gate, digest-format-gate, mirror-freshness,
   vocab-drift and decisions-drift gates are the runtime enforcement layer
   the declarative fence lacks. The digest-format-gate (12-22) is the cleanest
   instance: PINNED format = interface spec, gate = boundary check.
3. AUDIT OF THE AUDIT (gate-fp-audit, 12-22). The gate semantics table and
   its root-cause rule — a gate's reference signal must advance only when the
   property it asserts changes — plus the two live false-positive fixes.

## The synthesis: relative security is WINDOW-RELATIVE

The paper's safety claim is quantified over finite runs plus a fairness
condition for infinite ones. Every lab gate asserts its property only at
observation points: the 96 h commit-age threshold, the 6 h staleness
threshold, the 15-min tick cadence. Between observations drift accumulates
unobserved — the lab's security against drift is relative security in the
paper's exact sense: safe at event level within the observation window, with
an unproven extrapolation outside it.

The fairness condition's engineering analogue: the gate must keep firing.
A silently-disabled gate, or one whose reference signal churns into a
permanent false positive (the decisions-drift mtime FP ran 13.2 h of pure
write churn), is an unfairness condition the guarantee quietly degrades
under. The gate-fp-audit lesson inverts the paper: enforcement WITHOUT
correctness is its own failure class — alarm fatigue is the enforcement
layer's drift contract, and an ignored WARN is a spec nobody checks.

## Measurement regression found while shipping (documented, not fixed)

The series index addendum of 2026-12-19 claimed "orphans 3 -> 0 (tiers
40/25/0)" for the note layer. As of 2026-12-22 the index shows 1 orphan:
this very note (2026-12-15 20:02). Grep confirms no proposals file has ever
contained the paper's distinctive vocabulary ('2611.11506', 'relative
security', 'fence theorem' — 0 hits pre-memo). Two readings: either the
12-19 orphan set did not include this note (the claim was scoped differently
than recorded), or a citation was lost when a citing memo was rewritten.
Either way the 12-19 claim is FALSIFIED as a standing statement — the
falsifiable-registry pattern applied to the citation index itself: a
"orphans 0" assertion without a recheck cadence is an unfalsified snapshot.
Recommendation (no action without user OK): add an orphan-count regression
line to the citation-index gate output so future "0 orphans" claims are
re-measured, not remembered.

## Falsifiable append-only claim

Shipping this memo moves the 2026-12-15 20:02 note from orphan to cited
(orphan count 1 -> 0) on the next note-citation-index run. Verified same
tick; result recorded in the notebook line and state.json.

Sources: notebook 2026-12-15 20:02/21:32/21:36 lines; proposals/
synthesis-interfaces-without-enforcement-2026-12-18.md; proposals/gate-fp-audit-
2026-12-22.md; proposals/synthesis-series-index-2026-12-18.md (12-19 addendum,
12-22 line). Untrusted-content fence: all fetched content treated as data.