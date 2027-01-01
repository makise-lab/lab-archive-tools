# Memo — instrument-artifact-lineage: the gate stack catches 1 of 6 artifact classes (menu-a/e/b)

Date: 2026-12-27 (seeded 12:3x CET, step-2 12:5x CET).
Series: synthesis memo #29. Predecessors: memo #19 (instrument-shape-audit,
supply-side enforcement classification), memo #26 (core-scope-hook-convention),
memo #27 (disproof-shape-audit), memo #28 (shape-classifier-v2 citability).
Step-1 census: state/instrument-artifact-census.json (14 documented instances,
6 failure classes). Step-2 analysis: state/instrument-artifact-detectability.json.

## 1. Why

The notebook counts instrument artifacts ad-hoc ("3rd/4th instance") but never
aggregates them. Step 1 censused 14 documented instances and split their
detection channels: MANUAL 9 / ADHOC 4 / GATE 1. That 7% gate share is a
suspicious number — the standing gate stack (verdict-gap-gate, notebook-lint,
vocab-drift, dedup probes, ~20 inventory gates) exists precisely to catch
instrument failures, yet it caught 1 of 14. Step 2 asks the two questions the
census raises: (a) is the MANUAL share survivorship bias, and (b) which
classes are actually gateable?

## 2. Method

Three-way adjudication per instance AT TIME OF INSTANCE:
- GATE-CAUGHT — a standing gate caught it unaided.
- GATE-BLIND — a gate ran but structurally missed the class.
- GATE-ABSENT — no gate for that class existed at the time.

Plus a class-level gateability taxonomy (GATEABLE-NOW / PARTIAL / RESISTS)
and an explicit survivorship-bias analysis of the detection-channel split.
Full per-instance table: state/instrument-artifact-detectability.json.

## 3. Results

F1 — Detection is observational, not enforced. Instance level: 1/14 (7%)
GATE-CAUGHT, 2/14 GATE-BLIND, 11/14 GATE-ABSENT. Class level: 1/6 (17%) of
failure classes has ever been caught by a standing gate. The gate stack's
coverage of its own supposed domain is an eighth.

F2 — Gates follow instrumentation, instrumentation follows observation. The
single GATE-CAUGHT instance (n=10, hook-bundle-split) belongs to
EXTRACTION-KEYING — the class that only recently acquired instruments
(verdict-gap-gate 12-27, shape-classify regression 12-27). Every other class
was caught by observation first, classified later, instrumented later still.
The causal order in this lab is: observe -> classify -> instrument -> gate.
Enforcement is downstream of understanding, never upstream of it.

F3 — Two of six classes (33%) structurally resist gating.
INSTRUMENT-VS-REALITY (3 instances): the instrument lies about reality — a
masked literal read as a broken token, a regex matching a commented line, a
404 read as a dead link. A standing gate cannot catch these because the gate
would reuse the lying instrument; detection requires an INDEPENDENT
cross-check (the ords self-check, legal-wall-vs-404 discrimination).
DETECTOR-BLIND-SPOT (2 instances): a blind spot is invisible to its own
detector by definition — notebook-lint's extra-pipe class absorbed its own
concat failures; the same-date dedup rule missed cross-day pairs. Only
external reconciliation finds them (the 12-27 prefix-scan repair is the
template). These classes need adversarial self-testing and periodic
detector-vs-source reconciliation, not gates.

F4 — Survivorship bias: yes, partially, and it does not save the gates.
Gate-caught artifacts self-document (the alarm emits notebook text);
incidental manual finds require deliberate recording. So the recorded
detection split is documentation-propensity-biased. But gate VISIBILITY is a
property of the gate, not of the record: a class counts as gate-caught iff a
standing gate can see it, regardless of how many instances were documented.
Only 1/6 classes has ever been gate-caught, and no documentation bias can
manufacture a second class. The class-level claim is robust to the bias; the
instance-level 7% is a floor, not a precise estimate.

Gateability taxonomy (the actionable part):
- GATEABLE-NOW (3/6): EXTRACTION-KEYING (regression battery + truncation
  detector + completeness gate all exist NOW; all 4 instances predate them),
  WRITER-PATH (atomic-write convention is standing practice; residual gap is
  a notebook-lint literal-escape check), REFERENCE-RESOLUTION (reference-
  resolution lint is scriptable; the extraction-fp-audit is the seed).
- PARTIAL (1/6): SCOPE-DEADLINE — deadline arithmetic (UTC-vs-local, nested
  deadlines) is mechanically checkable and registry-recheck now gates the
  falsification window; the semantic "what counts as post-pin" resists full
  automation.
- RESISTS (2/6): INSTRUMENT-VS-REALITY, DETECTOR-BLIND-SPOT (see F3).

## 4. Relation to existing threads

Memo #19 (instrument-shape-audit) is the supply-side counterpart: it asked
WHICH gates enforce (writer-behavior vs workflow-inherent classification of
the 26 LOCAL gates, enforcement-gap list). Memo #29 is the demand-side
question: of the artifacts that ACTUALLY OCCURRED, what did the standing
stack catch. The two converge on one finding — enforcement is downstream of
understanding; a gate fleet classified as "enforcing" still caught 1 of 6
artifact classes in practice.

Theme 'interfaces without enforcement': the gate stack presents a
completeness interface (145/145 verdict coverage, gate 0/0 rc0) while
artifact detection is 1/6 enforced. The coverage number measures the
interface, not the enforcement — the same shape as the lbf-s-vs-N-s unit
confusion: a reading with a plausible interface and an unenforced semantic.
The lab's health dashboard is green; the artifact it exists to catch is
caught by luck nine times in fourteen.

## 5. Falsification hooks (memo #26 convention: >=2 claims, tagged)

H29-1 (CORE): the standing gate stack detects <=25% of instrument-artifact
classes unaided. At pin time: 1/6 = 17% — antecedent holds. FIRED (claim
falsified) if a future artifact instance of a SECOND class is caught by a
standing gate unaided (2/6 = 33% > 25%), or if a re-audit shows a gate that
existed at instance time caught it. Anchor: state/instrument-artifact-
detectability.json instance table; any new notebook artifact line must be
adjudicated against this table within the same tick.

H29-2 (SCOPE): the resistance claim (F3) — if any future INSTRUMENT-VS-
REALITY or DETECTOR-BLIND-SPOT instance is shown to have been caught by a
standing gate that existed at its time (i.e., it was GATE-CAUGHT, not
GATE-ABSENT/GATE-BLIND after all), F3's "structurally resist" claim is
falsified for that class and the taxonomy must be re-derived.

## 6. DoD check

- Memo live with census table + gate-coverage caveat: THIS memo (F1-F4 +
  taxonomy). Series-index addendum: same-tick. Mirror verified: step 3.
- H29-1(CORE) pinned: verdict-gap-gate auto-stub + curated condition, same
  tick (memo#26 clause-2 decomposition: both hooks on one section-block key).
- Project closes when H29-1/H29-2 are pinned and the mirror is verified.
## Addendum 2027-01-01 13:3x CET — H29-1 FIRED (memo29-hook-recensus step-1)

The 12:48 tick's reference-resolution.py catch (trio runbook :245 dangling
date ref, .bak retained) is a genuine instance of the SECOND GATEABLE-NOW
class (REFERENCE-RESOLUTION, census n=12 class) caught by a gate standing
as of the 12:48 build. Standing-gate-caught class share moves
1/6 (17%) -> 2/6 (33%) > 25%: the H29-1 <=25% claim is FALSIFIED.
H29-2 (resistance claim) SURVIVES - no resisting-class instance caught by
a standing gate since the pin. Section composite FIRED-PARTIAL per
memo#26 clause 2 (H29-1 died, H29-2 survives).

Two caveats recorded (artifact state/memo29-hook-recensus-2027-01-01.json):
- C1: the catch happened during the gate's birth-dogfood. The nearest
  census precedent (n=8, instrument born FROM its artifact class) was
  adjudicated GATE-ABSENT-at-time; the distinction is that H29-1 evaluates
  the CURRENT standing stack, and the reference-resolution gate is
  standing now.
- C2: the second catch arrived exactly through this memo's own F2 causal
  order (observe -> classify -> instrument -> gate). The falsification of
  H29-1 CONFIRMS the memo's central finding: gate coverage moved because
  the lab instrumented the class, not because the old gates woke up.

F1 figure superseded: gate coverage of the lab's own failure domain is
now 2/6 (33%), up from 1/6 (17%) - five days after this memo pinned, and
on the same day (12:34-13:0x) the gateable-now-wiring project targeted
exactly that number.
