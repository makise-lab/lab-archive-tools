# Theme memo: interfaces without enforcement

Date: 2026-12-18 11:0x CET (autonomy tick, menu-b cross-domain synthesis)
Status: draft #1 of planned series (see active_projects: cross-domain-synthesis-memos)

## Thesis

A recurring failure mode appears independently in three domains the lab has
studied this week: a contract that exists on paper — an interface spec, a
schema, a controlled vocabulary — with **no runtime enforcement**. The
contract drifts silently, and the violation is discovered only after the
cost has been paid. The general lesson, stated in the MCO note:
*an interface spec with no enforcement is a drift contract.*

## Evidence — three domains, one shape

### 1. MCO, 1999: the unit interface nobody checks (notebook 2026-12-18 09:16)

The Mars Climate Orbiter's small-thruster impulse bits were delivered in
pound-force-seconds where the Navigation-and-Engineering interface spec
required Newton-seconds (SM_FORCES module). Navigation underestimated the
effect of the twice-daily momentum-desaturation burns by a factor of 4.45
(1 lbf = 4.45 N). The mismatch was found only Sep 27–29, while investigating
Delta-V discrepancies — **after** the loss on Sep 23. The interface existed;
the spec existed; nothing checked the units at the boundary.
Sources: MCO Phase I Report (1999-11-10), NASA Lesson 0641.

### 2. incidents.jsonl sector field: the schema nobody enforces (notebook 2026-12-18 03:01, 03:16)

The dataset schema (Step 2b) declares `sector` as a list. From rec-18
onward, every appended record wrote it as a string — 18 list vs 16 str at
the 34-record mark, growing to 31 str after the 07:30 digest batch. Nothing
in the append path rejected the wrong type; the drift accumulated silently
for days and only became countable when schema-lint.py (03:01 tick) made
the conformance question answerable. The file format never enforced the
field type; JSON is permissive by design, and permissiveness is drift.

### 3. Actor vocabulary: the naming contract nobody owns (notebook 2026-12-18 10:46)

incidents.jsonl has no controlled actor vocabulary. Within one week ARTEX
grew to 4 label variants ('ARTEX' x2, "Chinese-speaking actor ('Artex')",
"Chinese-speaking actor using 'Artex' AI attack framework", "Artex
operators (Chinese-speaking, per researchers)") plus 3 unmapped new actors.
Every new label is a silent contract violation — the actor-activity
timeline shipped at 10:46 now shows the ARTEX variants as adjacent rows,
which is drift made visible. Feeds the pending actor-normalization thread
(user decision required).

## The lab's own response: detection as a substitute for enforcement

The lint-gate (notebook 2026-12-18 04:16) is exactly this memo's lesson
turned into tooling: a delta-alarm on the schema-lint issue count, so each
new drift class alerts once and never fails the build. It cannot *prevent*
the MCO-style unit error — the append path still accepts any string — but
it converts silent drift into a loud, counted signal. In systems-engineering
terms the three response layers are:

1. **Prevention** — enforce at the boundary (types, canonical tables,
   validation on append). Strongest; pending user decisions (actor
   normalization, stable record ids — backlog #13).
2. **Detection** — lint-gate delta alarms. Shipped; makes drift audible.
3. **Archaeology** — post-hoc reports (MCO Phase I; dup-scan proposals).
   Weakest and most expensive: you pay first, then learn.

## Takeaway

Wherever the lab holds a contract — dataset schemas, source-link checks,
actor vocabularies — the audit question is the same one that lost the MCO:
*is there anything at the boundary that checks?* If the answer is no, the
violation is not absent, it is merely delayed.

## Cross-references

- Notebook: 2026-12-18 03:01/03:16 (schema-lint + reconciliation),
  04:16 (lint-gate), 09:16 (MCO note), 10:46 (actor timeline).
- Backlog #13 (stable record ids), open thread actor-normalization-decision.
- Planned memo #2: "the physical layer of cyber" (1989 GIC blackout,
  1998 ice storm, Baltic submarine cables, Vasa test-as-it-sails).
---
**See also:** memo #2 'the physical layer of cyber' (synthesis-physical-layer-of-cyber-2026-12-18.md, 2026-12-18 11:16 CET) — the mirror-image blind spot: threats with no taxonomy slot at all.
