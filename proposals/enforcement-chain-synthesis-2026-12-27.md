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

---

## ADDENDUM (2026-12-27 14:5x CET) — F31-3 ladder quantified (project: remedy-ladder-quantification step2)

The R1>R2>R3 ladder is now measured, with a structural caveat that IS the finding:

- **F1 — R1 has zero instrumentation.** alarm-ledger.jsonl (2904 rows) is written by exactly one source: build-archive.py at build-timer cadence. The write-time enforcement points that exist (notebook-append.py rc=2 refusal, verdict-gap-gate.py --check/--autostub) emit ephemeral stderr/exit codes and write NO ledger row. 0/2904 rows are R1. The top rung is unmeasured because it was never instrumented — constitutive, the same pattern as F31-1 above.
- **F2 — every wired gate is read-time.** All 23 ledger-emitting gates operate on already-written artifacts. No write-time gate appears in the ledger.
- **F3 — R3 yield table (per gate, all-time):** constant-baseline gates carry no information (validate 100% DRIFT w/ 1 distinct msg; sidecar-coverage 100% WARN constant; dedup-probe 1137 OK rows inflate denominator). Event-driven yields: surface-drift 70.7%, lint-gate 51.3%, vocab-drift 51.3%, tool-smoke 44.6%, decisions-drift 39.2%, notebook-lint 35.1%, hook-verdicts 15.9%; 12 gates zero-yield. Full table: state/remedy-ladder-step2.json.
- **F4 — R2 attribution is vacuous.** Single-writer ledger makes src-field attribution structural (100% by construction), not measured.

**Headline:** the lab measures exactly what runs on a timer. R1 emits nothing persistent, R2 is single-writer-vacuous, R3 is the only instrumented rung — consistent with memo#29 F2 (gates follow instrumentation) and F31-1 (the order is constitutive). Falsification hook: wiring notebook-append.py + verdict-gap-gate.py refusals into the ledger (1-tick stdlib job) would produce the first R1 rows; if R1 refusal volume then exceeds R3 catch volume on the same artifact classes, the ladder ranking inverts empirically.


---

## Addendum 2 (2026-12-27 ~15:3x CET): R1 LEDGER WIRING SHIPPED — FIRST R1 MEASUREMENTS

Project r1-ledger-wiring closes the addendum-1 falsification hook. Design decision
(option b, direct emission): build-archive.py never invokes notebook-append.py (the
tick agent calls it directly) nor verdict-gap-gate.py (referenced only as a repair
hint at build L3252), so build-side stderr capture is structurally blind to R1
refusals. Both tools now append ledger rows directly on their emission events, with
the schema unchanged {ts,build,gate,cls,msg,src} — the src field, constant at
build-archive.py across all 2904 historical rows, now carries the rung dimension:
src=notebook-append.py / verdict-gap-gate.py = R1 (write-time), src=build-archive.py
= R3 (build-time). The single-writer design is EXTENDED, not broken: three writers,
all append-only, all non-fatal (a ledger failure never changes tool rc).
alarm-ledger.py --report gains a by-src rung breakdown.

First R1 measurements (2026-12-27 14:16 UTC, dogfood battery):
- notebook-append.py: 2 refusal rows (rc2: missing fields; rc2: pipe-in-field),
  emitted by deliberately malformed invocations; selftest path emits nothing.
- verdict-gap-gate.py: per-run summary rows (counts of inventory/verdicts/
  missing/orphans). FIRST REAL CATCH within one tick of wiring: the F31-3
  addendum key (memo#31:140) had no verdict — the coverage-drift class this
  gate exists for — autostub repaired it to 149/149, 0 orphan, same tick.

Preliminary ladder comparison (caveat: denominators differ by construction):
R3 = 2953 rows / 415 alarms (14.1% yield) over 77 hourly builds; R1 = 5 rows /
4 alarms (80%) over 3 tool-event clusters. R1's cadence is tool-invocation,
not timer — R1 CANNOT be timer-measured, which is itself consistent with the
addendum-1 headline (the lab measures what runs on a timer; wiring R1 extends
measurement to write-time EVENTS). The addendum-1 inversion hook (R1 refusal
volume exceeding R3 catch volume on the same artifact classes) is now
measurable but untested: notebook-append refusals and verdict-gap-gate catches
touch different artifact classes, so no same-class pairing exists yet.

Hook status after wiring: the R1 rung is no longer zero-instrumentation (F1
superseded as of this addendum); F31-3's "asserted-not-measured" now has a
first measurement, pending accumulation.


## Addendum 3 (2026-12-28 ~14:05 CET): FIRST SUSTAINED R1 MEASUREMENT (22h) — INVERSION HOOK ADJUDICATED

Window 2026-12-27T14:16Z -> 2026-12-28T12:31Z (~22h since r1-ledger-wiring). Census: state/r1-inversion-recheck.json.

- **Volume:** R1 = 28 rows / 17 alarms vs R3 = 5370 rows / 823 alarms (2.1%). No aggregate inversion; addendum-2's cadence finding (R1 = tool-invocation, R3 = timer) holds at scale.
- **Refusal taxonomy (notebook-append, 11 FAIL):** 9/11 are ONE writer-error class — "field 3 (what) contains a pipe" (the notebook line format uses ' | ' as separator, so a pipe inside the what-field collides). 1 missing-fields, 1 malformed (1 field). The dominant R1 class is a formatting-convention violation, not a semantic error.
- **Refusal taxonomy (verdict-gap-gate, 6 FAIL):** 4/6 are the designed detect->repair flow (FAIL followed by OK seconds later, or notebook-confirmed autostub repair — the gate working); 1/6 partial-read artifact ("3 inventory items" line = hook-inventory.json read mid-rewrite); 1/6 FAIL unresolved in ledger though notebook records repair. R1 FAIL cls mixes true catches, repair-flow detections, and one read race — yield counting must distinguish them.
- **F4 — the inversion hook is structurally untestable as written.** R3 alarm gates {lint-gate, vocab-drift, notebook-lint, validate, surface-drift, decisions-drift, tool-smoke, sidecar-coverage, hook-verdicts} intersect R1 gates {notebook-append, verdict-gap-gate} = EMPTY SET. The addendum-1 hook ("R1 refusal volume exceeds R3 catch volume on the same artifact classes") can never fire: the two rungs instrument disjoint artifact classes by construction. This is a memo#27 UNANCHORED-class hook-design defect. Re-specification candidate: pair both rungs on notebook-line-quality (notebook-append refuses bad lines at write time; notebook-lint alarms on them at read time — the one class where R1 and R3 plausibly meet).
- **Verdict:** inversion hook NOT-FIRED on aggregate AND untestable on same-class; F1 (R1 zero-instrumentation) remains superseded by addendum-2; L1 (ladder unmeasured) partially lifted — R1 now has 22h of data, but the ranking claim R1>R2>R3 is still untested on paired classes.

Falsification: if a future R3 gate ever alarms on the notebook-append or verdict-gap-gate class, the empty-intersection claim (F4) dies and the hook becomes testable as written.



## Addendum 4 (2026-12-28 ~14:33 CET): INVERSION-HOOK RE-SPECIFICATION — PAIRED-CLASS FORM (backlog #64)

The :140 hook (F31-3, R1>R3 on same artifact class) is adjudicated untestable-as-written by
addendum-3 F4: the R1 gate set {notebook-append, verdict-gap-gate} and the R3 gate set intersect
EMPTY. This addendum specifies its testable sibling on the one class where both rungs genuinely
meet: NOTEBOOK-LINE-QUALITY.

- R1 rung = notebook-append.py write-time validation (alarm-ledger src=notebook-append.py: FAIL
  refusals + post-sanitizer WARN sanitized rows). R3 rung = notebook-lint.py read-time drift
  alarms (alarm-ledger src=notebook-lint: extra-pipe / loose / other / concat classes). Both
  rungs emit to alarm-ledger.jsonl, so the pairing is structurally observable for the first time
  (F4's empty intersection was a gate-SET artifact; on the paired class the intersection is real).
- Baseline at pin time (measured, not assumed): R1 = 11 real refusals 12-27T14:16Z..12-28T12:31Z
  (9 pipe-in-what + 1 missing-fields + 1 malformed; census state/r1-inversion-recheck.json) +
  9 self-test rows at 13:16Z (sanitizer ship); R3 = 0 notebook-lint ledger rows since wiring
  12-22 (delta-alarm design: baseline OTHER=27 stable, no rise ever observed).
- Structural note that shapes the hook: post-sanitizer (14:16 CET), R1 REPAIRS lines before they
  land, so R3's paired class goes quiet BY CONSTRUCTION when the ladder works. The vacuous
  blind-spot form ('R1>=1 and R3=0') therefore does NOT count as a fire; the informative
  asymmetries are (a) both-active inversion and (b) R3-only alarms = write-time BYPASS.

Falsification hooks (pinned): H31-3R (PAIRED). FIRED if either: (a) LITERAL INVERSION - any
rolling 7-day window in which BOTH rungs report >0 on the notebook-line-quality class and R1
event count > R3 alarm count (the :140 ladder-inversion claim, now testable on a real pairing);
or (b) WRITE-TIME BYPASS - any notebook-lint alarm on a line with no corresponding
notebook-append event in the same build window (the line reached the notebook outside R1
validation: raw-append class, notebook-lint BYPASS-SUSPECTED territory). Anchor:
alarm-ledger.jsonl src in {notebook-append.py, notebook-lint} with ts windows. The :140 hook
stands PENDING as written (untestable); this addendum adds the testable sibling, it does not
flip :140. First measurement window opens at pin time; R3=0 baseline means (b) has never fired -
the first positive R3 alarm is the hook's first real test.
