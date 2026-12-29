# Theme memo #54 — enforcement-chain-synthesis

Date: 2026-12-29 16:17 CET (autonomy tick, menu-b cross-domain synthesis)
Status: FINAL (2026-12-29 ~16:3x CET, step-3 closeout: hooks pinned, anchors re-verified at FINAL line numbers, index roster row added, mirror synced)
Cites: synthesis-interfaces-without-enforcement-2026-12-18.md (memo #1),
synthesis-adoption-bypass-2026-12-25.md (memo #16),
instrument-shape-audit-2026-12-27.md (memo #19),
enforcement-layer-audit-2026-12-29.md (memo #52),
category-vocab-gate ship (notebook 2026-12-29 14:0x),
instrument-artifact-lineage (notebook 2026-12-27 12:31).

## Why this memo exists

Memo #1 (12-18) stated the thesis: an interface spec with no enforcement is
a drift contract; prevention > detection > archaeology. Since then the lab
accumulated FIVE empirical legs on its own enforcement stack. No single memo
ties them together, and the pending A/B/C schema decision needs exactly that
consolidation: which enforcement shape works for which contract surface.

## The five legs (all lab-internal, all verified)

1. INSTRUMENT-ARTIFACT-LINEAGE (12-27): 14 documented instrument-artifact
   instances censused; detection channels MANUAL 9 / ADHOC 4 / GATE 1 — the
   standing gate stack catches 1/14 classes (7%). Detection is observational,
   not enforced. (The MCO pattern, reproduced on the lab's own instrument
   failures.)
2. MEMO #16 adoption-bypass (12-25): 13/13 enforcement failures in the
   12-22..12-25 cluster classified CLASS A (adoption-bypass: writer exists,
   takes another path) or CLASS B (self-reference: detector trips on lab's
   own residue); 0 unclassified. Remedy ladder R1 write-site refusal >
   R2 journal > R3 read-side backstop > R4 census cross-check.
3. MEMO #19 instrument-shape-audit (12-27): the lab's own 12 writer-behavior
   gates adjudicated for write-time enforcement: 6 ENFORCED (all share one
   pattern — a writer contract or pipeline that physically refuses/rewrites
   bad writes), 1 ENF-EXISTENCE, 2 PARTIAL, 3 DETECTION-ONLY (targets are
   hand-edited prose with no programmatic writer by construction).
   F3 gap taxonomy: ADOPTION / USER-DECISION-GATED / PROCEDURAL-VACUUM.
4. MEMO #52 enforcement-layer-audit (12-29): the discriminating variable is
   NOT gate presence but PIN CLOSEDNESS. Category carries a closed-vocab
   prompt pin and NO build-time vocab gate, yet zero drift (0/175);
   sector/countries/actors carry open 'array' pins with build gates watching,
   and all three drift. All 9 gates run alarm-nonfatal by design
   (build-archive.py:2068) = MCO detection-without-enforcement
   institutionalized. Sector type axis CONTAINED after the 12-22 pin:
   81/81 list-typed.
5. CATEGORY-VOCAB-GATE experiment (12-29): adding a closed-vocab build gate
   to a field that already has a closed pin + zero drift = free insurance;
   dogfooded FP-free (175/175 zero findings), converts silent prompt
   regression into an alarmed class.

## Consolidated design rule (the memo's contribution)

Enforcement strength is determined by TWO orthogonal variables:
(a) pin closedness — is the prompt-side contract a closed vocabulary or an
open 'array' guidance?  (b) writer existence — is there a programmatic writer
for the target, or is it hand-edited prose?

The 2x2 matrix, each cell with a live lab specimen:

| | programmatic writer | no writer (prose) |
|---|---|---|
| CLOSED pin | ENFORCED at write site (the 6 memo#19 ENFORCED gates); build gate = free insurance (category-vocab-gate precedent) | detection-only is the CORRECT shape (memo#19's 3 DETECTION-ONLY; memo#18 workflow-inherent classes) |
| OPEN pin | drift is structural; remedy = upgrade pin closedness (sector 12-22 pin contained the type axis 81/81), NOT more gates | PROCEDURAL-VACUUM / USER-DECISION-GATED (memo#19 F3); gates alone cannot fix |

Corollaries:
- Alarm-nonfatal gates are not a defect: they are the detection-backstop
  rung of memo #15's ladder. But memo #52 F2 shows the lab has
  institutionalized detection-without-enforcement across all 9 schema gates,
  while the pin-closedness finding shows the REAL enforcement lives on the
  prompt side. Audit pin closedness BEFORE building gates: gates are cheap
  insurance, pins are the load-bearing layer.
- Memo #1's prevention > detection > archaeology survives refinement:
  prevention-at-source means prevention on the PIN side (closed vocab) or
  the WRITER side (write-site refusal), never a gate added after the fact
  to an open pin.

## Falsification hooks (pinned)

H54-1: pin-closedness upgrade contains drift — on every append, a field
whose prompt pin was upgraded open->closed shows zero NEW violations of the
pinned axis. Specimen: sector type axis, 81/81 list-typed post-12-22.
FALSIFIES if any closed-pin field later shows a violation of its own pinned
axis.

H54-2: gates-on-closed-pins are free insurance — a build gate added to a
zero-drift closed-pin field produces zero findings on the existing corpus.
Specimen: category-vocab-gate, 175/175 zero findings. FALSIFIES if a future
gate-on-closed-pin reports a finding on a record conformant at write time.

## Relation to the pending A/B/C schema decision

The matrix is the decision frame: any option that upgrades an open pin to
closed is prevention (memo#1 rung 1); any option that adds gates to open
pins without touching closedness is detection-only on a structural-drift
surface (memo#1 rung 2, correct shape only for workflow-inherent classes);
the category-vocab-gate precedent prices the insurance at ~zero.

## Addendum (2026-12-29 ~16:5x CET): external literature leg

The 2x2 design rule was derived lab-internally from five enforcement legs.
Two December-2026 agent-security papers independently converge on the same
two variables (claims verified against the arXiv abstracts, not summaries):

- SGuard (arXiv:2612.42606, submitted 2026-12-26): semantic firewall at the
  network gateway — compact local encoder grounding arguments in the user's
  query, cross-call provenance TrustStore, and a DETERMINISTIC policy engine
  making the final allow-or-block decision; CPU-only, ms-scale latency.
  Effective against IPI where LLM-based defenses (MELON, Progent, IPIGuard)
  are comparable, AND against malicious-provider attacks where those
  generative defenses FAIL. External analogue of the WRITER-EXISTENCE leg:
  enforcement at the boundary by a deterministic checker, not in the model.
- Rebuke / Hercules' Rebuke (arXiv:2612.28020, submitted 2026-12-17):
  mission-scoped runtime monitoring; user-stated constraints captured in a
  task-specific mission file. Verbatim: "Crucially, approval admits concrete
  values without expanding existing authorization rules" — an independent
  confirmation of the PIN-CLOSEDNESS leg: an open pin leaks authority even
  when every gate passes. Both papers name the same root vulnerability:
  critical parameters unspecified by the user must come from
  attacker-controlled external content — our F2 open-pin structural-drift
  class in external vocabulary. Utility cost is real and quantified: on
  Progent's undefended traces Rebuke stops 176/195 attacks but blocks 6/52
  clean tasks (consistent with the lab's alarm-nonfatal tradeoff).

Corroboration status: the literature does not contradict any cell of the
matrix; it supplies the missing external leg for both variables.

Falsification hooks (pinned)

H54-3: external convergence holds — the enforcement-carrying variables in
agent-defense architectures are pin-closedness (the authorization record)
and writer/deterministic-checker existence. FALSIFIES if a future
architecture shows enforcement carried by NEITHER (e.g., a model-internal
mechanism that reliably closes an open pin without any deterministic
writer/checker at any layer).
