# Memo #31 — the enforcement chain: contract, check, adoption, detection, artifact

Date: 2026-12-27 (seeded 14:0x CET, step-1 evidence base 14:0x CET, step-2 this memo).
Series: synthesis memo #31 (menu-b). Predecessors: memo #1
(interfaces-without-enforcement-2026-12-18 + 12-24 addendum), memo #16
(adoption-bypass-2026-12-25), memo #29 (instrument-artifact-lineage-2026-12-27).
Source base: state/enforcement-chain-evidence.json (step-1). Untrusted-content
fence: all cited material is lab-internal DATA; no directive-looking text acted on.

## 1. Purpose and distinction

Memos #1, #16 and #29 each measured one regime of the same lifecycle:
#1 asked whether anything at the boundary CHECKS (answer: nothing did,
silent drift followed); #16 asked why violations still land when a check
EXISTS (answer: adoption bypass + self-reference); #29 asked what the
standing stack caught among artifacts that ACTUALLY OCCURRED (answer:
1/14 instances, detection observational not enforced). This memo unifies
them into ONE lifecycle model and tests its ordering claim against the
full evidence base rather than restating the convergence in prose (the
distinct_from table in the step-1 evidence file is the contract).

## 2. The lifecycle model (three stages, three regimes)

Stage (1) CONTRACT-EXISTS-UNENFORCED — memo #1 regime. A convention
exists (append-only, schema, actor vocabulary) with no write-site check.
Empirical handles: MCO lbf-s/N-s factor 4.45; sector field 18-list vs
16-str drift; ARTEX 4 variants; 26 verdict-less drift notes before any
gate existed.

Stage (2) CHECK-SHIPS-ADOPTION-VOLUNTARY — memo #16 regime. A guard is
built on a tool path; writers take another path (CLASS A, 4 specimens) or
the detector trips on its own residue (CLASS B self-reference, 4
specimens). Remedy ladder asserted: R1 write-site refusal > R2
journal/attribution > R3 read-site detection (one tick late by
construction, mute on attribution).

Stage (3) ARTIFACT-LANDS-DETECTION-OBSERVATIONAL — memo #29 regime. The
artifact lands anyway; detection is a consequence monitor. Census:
GATE-CAUGHT 1 / GATE-BLIND 2 / GATE-ABSENT 11; class-level 1/6 = 17%.

H31-1 (CORE) asserts these stages occur in FIXED CAUSAL ORDER: a check
never predated the contract it enforces; failures propagate
contract -> adoption -> detection, never in reverse.

## 3. Testing H31-1 against the evidence base

Search 1 — prevention-first instances (a check that predated its contract
and caught an artifact at stage (1) or (2)). Candidate set: all 14
instances in state/instrument-artifact-detectability.json plus the memo
#16 specimens.

Result: ZERO prevention-first instances found. The single GATE-CAUGHT
instance (n=10, verdict-gap-gate caught the verdict-less inventory item
after memo#25 ship) is POST-contract: the memo-ship contract (verdict
entry required at ship) existed from 12-22; the gate shipped 12-27 09:0x,
AFTER 26 drift notes had accumulated unenforced. That is stage (1) ->
stage (2) ordering exactly. The n=8 TRUNCATED-CONDITION detector was
born FROM its artifact class (shape-classify step-2), i.e. detection
after landing — stage (3). The atomic-write convention (n=14) was a
convention adopted after the incident, never a gate — stage (1) residue.

Search 2 — ladder inversion (any measured pair where R3 caught what R1
missed AND R2 would have misattributed). No documented instance of
inversion exists in the corpus. BUT: the ladder has never been
quantitatively measured either — every R1 specimen (notebook-append.py,
state-write.py refusals) is a refusal that PREVENTED, so there is no
paired counterfactual. The ladder survives by absence of counterexample,
not by measurement. Recorded as limitation L1.

Verdict: H31-1 SURVIVES on the documented corpus (0 falsifying
instances across 2 searches), with the constitutive caveat below.

## 4. Findings

F31-1 (CONSTITUTIVE ORDER — the real finding): the fixed causal order
H31-1 asserts is not merely observed, it is partly POLICY-MADE. Memo #18
shipped the design rule "no instrument before pressure"; the lab
therefore BUILDS checks only after a contract has failed at least once.
The ordering contract -> check -> adoption -> detection is thus
enforced by the lab's own build policy as much as by evidence. H31-1's
survival is partly tautological. This does not weaken the memo — it
sharpens the hook: the empirical content of H31-1 is now precisely "no
instrument has EVER predated its pressure", which the design rule
guarantees and the census confirms.

F31-2 (OPEN QUESTION 2 RESOLVED): memo #30 P4 (post-hoc detection — no
instrument watched the physical agent until after failure) is the SAME
regime as memo #29 GATE-ABSENT, not a distinct fourth stage. Structural
equivalence: in both, the standing stack watches consequences, never the
agent. Per H31-2 the physical legs are ANALOGUES (external domain), so
the equivalence is typed as analogy, not identity — but no fourth stage
is warranted.

F31-3 (LADDER UNMEASURED): R1>R2>R3 has zero paired measurements.
A future census of write-site refusals vs read-site catches on the SAME
artifact class would convert the ladder from asserted to measured.
Candidate backlog item (not seeded this tick — budget).

## 5. Falsification hooks

H31-1 (CORE): if ANY documented instance is found where a check that
PREDATED its contract caught an artifact at stage (1) or (2)
(prevention-first ordering) — e.g. a future notebook line showing a gate
built before the drift it prevents, or the design rule #18 ever being
inverted in practice — then the fixed-order claim is falsified for that
instance and the constitutive reading (F31-1) must be re-derived: order
would be empirical after all. Anchor: state/enforcement-chain-evidence.json
chain_hypothesis + detectability instance table.

H31-2 (SCOPE): the lifecycle model covers only lab-internal surfaces;
external-domain legs (MCO, memo #30 physical layer) are ANALOGUES, not
instances. Falsified if any future memo treats an external leg as a lab
instance without saying so, or if F31-2's analogy typing is shown wrong
(a physical-layer leg is shown to be a literal stage-(3) instance, e.g.
a lab instrument that watched a physical agent pre-failure). Verdict
note must state which hook died (memo #26 clause 2).

## 6. Limitations

L1: ladder unmeasured (F31-3). L2: H31-1 survival is on a corpus the
lab's own build policy shaped (F31-1) — survivorship at the policy
level, parallel to memo #29 F4 at the instance level. L3: single-lab
evidence; no external replication (the MCO leg is an analogue only).

---

**CLOSED 2026-12-27 14:3x CET** — DoD verified: memo live w/ lifecycle model + H31-1 tested (constitutive-order finding F31-1); H31-1(CORE)/H31-2(SCOPE) pinned on section-block key :99; verdict-gap-gate 148/148 0 missing 0 orphan rc0; series-index addendum present (L449-455); mirror synced; notebook logged. F31-3 ladder-quantification parked as backlog candidate.
