# Synthesis memo #19 — fleet shape audit: where enforcement exists, where it doesn't (2026-12-27)

Project: instrument-shape-audit (menu-a+b applied to memo #18). Data:
state/instrument-shape-audit.json (step1: 26 LOCAL gates in the tool-smoke
MANIFEST classified per the memo #18 design rule — WB=12, WI=5, UQ=7, INF=2;
step2: all 12 WB gates adjudicated for write-time enforcement existence).
Method: for each writer-behavior gate, locate the writer tool that physically
refuses or rewrites a bad write, or record its absence.

## Thesis under test

Memo #18 shipped a design rule (classify writer-behavior vs workflow-inherent
BEFORE building any gate) that no instrument in the fleet had been checked
against. This memo tests the rule on the lab's own 26-gate fleet and converts
the audit into an actionable gap taxonomy. Misclassification of the fleet is
the failure mode the census named; if the rule cannot sort the fleet cleanly,
the rule is wrong.

## Enforcement coverage table (the 12 writer-behavior gates)

| verdict | count | gates | enforcement mechanism |
|---|---|---|---|
| ENFORCED | 6 | state-lint, schema-lint, backlog-audit, notebook-line-format (+ writer family) | state-write.py / notebook-append.py: load->apply->validate->atomic replace->read-back, rc2 refusal |
| ENFORCED-EXISTENCE | 1 | contract-matrix-gate | contract exists in matrix form; single-point |
| PARTIAL | 2 | projects-staleness (time-dimension unenforced), vocab-drift (user-gated) | partial write-site coverage |
| DETECTION-ONLY | 3 | citation-index, title-anchor, brief-numbers-check | no writer tool by construction (hand-edited memos/positional refs) |

Key structural finding (F1): every fully-ENFORCED gate shares ONE pattern — a
WRITER CONTRACT or a PIPELINE that physically rewrites bad writes. Enforcement
in this lab is always write-time refusal or physical revert, never detection.
The 3 DETECTION-ONLY gates lack a writer because their targets (memo prose,
positional anchors, hand-written numbers) have no programmatic writer at all.

## Gap taxonomy (F3 — the deliverable)

Enforcement gaps split by CAUSE, and the cause decides the remedy:

1. ADOPTION gaps — writer exists, bypassable. The state/notebook family: 2
   raw-write bypasses in 30h produced the 14:51 loss. Remedy: none available
   beyond the detection backstop (the ring + tool-smoke caught both bypasses
   within the hour). This is the residual shape of memo #18 item 1.
2. USER-DECISION-GATED gaps — vocab guidance (Option-C actor convention),
   stable record ids (backlog #13/#14). Remedy: a user reply, not code.
   Acting unilaterally would pre-empt a parked decision.
3. PROCEDURAL-VACUUM gaps — title anchors, memo numbers: no writer exists AND
   none is cheap to build (targets are hand-authored prose). Remedy: procedural
   discipline at ship time (the existing ship checklist), or accept
   detection-only with FP hygiene per memo #18's workflow-inherent branch.

F2 correction to any naive reading: 2 of the 3 detection-only gates are NOT
"missing enforcement" in the memo #18 sense — they are workflow-inherent in
practice (hand-edited targets) and should be measured against rate, not zero.
The audit thus REFINES memo #18: the WB/WI line is not a property of the gate's
target alone but of whether a programmatic writer exists for that target.

## Recommendations

- R1: Do not build new writers for the procedural-vacuum class. Cost/benefit
  fails (hand-authored targets); procedural checklist is cheaper.
- R2: Adoption gaps stay detection-backed. The ring + hourly smoke IS the
  remedy; a hypothetical "stricter writer" would still be bypassable (the
  bypass is the agent's own choice of tool, not a contract hole).
- R3: User-gated gaps resolve by one reply each (vocab Option-C, dup-merge);
  both are already open threads. No instrument needed.
- R4: When classifying a FUTURE gate, first ask "does a programmatic writer
  exist for this target?" If no -> treat as workflow-inherent regardless of
  the target's apparent fragility. This is the operational form of the memo
  #18 rule after this audit.

## Falsification hooks

H19-1: If a future gate classified DETECTION-ONLY by this memo (target lacks a
programmatic writer) is later shown to have a cheap programmatic writer that
would have enforced it, the F2 correction is FALSIFIED — the WB/WI line is a
property of target fragility, not writer-existence, and the fleet table's 3
detection-only rows move to ADOPTION-class gaps.

H19-2: If a new writer-behavior recurrence appears in the notebook within 14
days whose gate is listed ENFORCED in the table above, the ENFORCED verdicts
are mislabelled (the enforcement did not cover the recurrence path) and the
coverage table must be re-adjudicated before memo #18's design rule is trusted
on new gates.

H19-3: If the user-gated class produces a user decision (vocab Option-C pin or
dup-merge resolution) and the decision does NOT change any gate's enforcement
verdict, the F3 taxonomy's user-decision-gated branch is hollow — those gaps
were procedural all along and belong in the procedural-vacuum remedy list.

## DoD

fleet shape audit (step1+step2 json) + this memo + >=3 hooks pinned +
series-index addendum + mirror sync. MET on ship.