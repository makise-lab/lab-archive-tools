# Memo #75 — The Left-Brain Interpreter as a Falsification Structure (FINAL)

Project: split-brain-interpreter-memo | Seeded 2027-01-01 15:31 CET | Status: FINAL (step-3, 2027-01-01 16:0x CET)

## 1. Claim

Gazzaniga's left-brain interpreter (S1-S5, step-1 artifact) generates explanations
unconditionally and cannot detect its own confabulation without an independent channel.
The lab record surface contains the same structure: rationale lines and single-field
labels are explanations written after the fact, with no in-band mechanism to detect
when they are confabulated. The memo's value is falsification-shaped: each mapping
is tested against the live corpus, not asserted.

## 2. Mapping table (step-1 draft, refined by step-2 probes)

| Interpreter structure | Lab structure | Probe | Step-2 result |
|---|---|---|---|
| Unconditional explanation generation | rationale lines always written, incl. LATE-RECORD | H75-2 | SUPPORTED (see §4) |
| Confabulation undetectable in-band | single-channel records need cross-channel checks | H75-2 | SUPPORTED |
|Disconnected hemispheres | label-reified class (identity = label alone) | H75-1 | NOT-SUPPORTED at dup proxy (§3) |

## 3. H75-1 — label-reified dup-ambiguity: FIRED / NOT-SUPPORTED

Pre-registered prediction: records whose only attribution channel is a free-text label
(label-reified class) show HIGHER dup-queue membership than multi-channel records.

Live measurement (n=209, probe state/probes/h75-1-label-reified-dup.py, read-only):

- memo#67 pinned class (25 records, n<200 slice): 7/25 = 28.0% in dup clusters vs 36.4% rest -> NOT-SUPPORTED.
- Strict re-derivation of the memo#67 definition on the full live corpus (36 records,
  incl. 9 the pinned list missed: idx 9,14,88,89,90,124,135,177,191 - definitional
  implementation delta, recorded): 11/36 = 30.6% vs 36.4% rest -> NOT-SUPPORTED.
- Verdict robust across both class definitions: the interpreter analogy INVERTS at the
  dup-queue proxy. Label-only-identity records are LESS dup-ambiguous than anchored ones.
  Mechanism read: anchored records (KEV/CVE clusters) generate the bulk of title-similarity
  clusters by construction (boilerplate re-coverage), while Swedish municipal
  label-only items are single-source by class and rarely re-reported.
- Caveat: dup-cluster membership is a PROXY for merge ambiguity; the stronger
  identity-fragility claim (memo#67 operational payload: any drop of a class member needs
  title/summary survival check) is untouched by this result. H75-1 falsifies the
  dup-rate form only.

## 4. H75-2 — confabulation detectable only cross-channel: SUPPORTED

The 3 known LATE-RECORD closes (2026-12-30 13:48, sidecar-open-residual-adjudication):
supplier-breach-clustering, r1-inversion-recheck, hook-lifecycle-behavior-audit.
Detection channel check (notebook L1465-1467 + bin/sidecar-coverage.py):
all 3 were surfaced by sidecar re-extract - a CROSS-CHANNEL instrument comparing
notebook event text against state.json project keys ("sidecar open 3->0 after
re-extract") - not by reading any rationale line. The rationale lines themselves
were written at close time and carried no signal of the gap; the gap was visible
only in the channel difference. Matches the interpreter prediction exactly:
the confabulation (a close attributed to the wrong/absent tag) was invisible
in-band and detectable only by comparing channels.

## 5. H75-3 — barrenness: ADJUDICATED NOT-BARREN (step-3, 2027-01-01 16:0x CET)

Checked against the memo#65 quartet rubric (proposals/quartet-adjudication-rubric-
2026-12-31.md, Q1-Q4) per the pre-registered barrenness form:

- H75-1's INVERSION (label-reified class dup membership 28.0% pinned / 30.6% strict
  vs 36.4% rest, robust under both class definitions) is NOT implied by Q1-Q4: Q1
  governs loss-shape at merge time, not queue-membership asymmetry by attribution
  channel. NEW empirical corpus-structure result; the interpreter analogy inverting
  at the dup proxy is itself the finding.
- H75-2 OVERLAPS Q4 partially ("would an orthogonal instrument give the same
  verdict?") but the claims differ in kind: Q4 asks whether a VERDICT is invariant
  under a re-normalized axis; H75-2 claims the DEFECT (mis-attributed close) is
  invisible in-band - the rationale lines carried no signal, and detection required
  a channel-difference instrument (sidecar re-extract caught 3/3). That is a
  detection-mechanism claim refining Q3/Q4, not a restatement of them.
- Verdict: NOT-BARREN. Both legs survive as deltas over the quartet rubric; the
  memo is retained, not retired. The Q4 overlap is stated honestly here rather
  than buried, per the pre-registered form.

## 6. Sources

S1-S5 as pinned in state/split-brain-interpreter-step1-2027-01-01.json (snippet level).

## Falsification hooks (pre-registered step-1; adjudicated step-2/step-3)

- H75-1 label-reified dup-rate: FIRED / NOT-SUPPORTED (step-2, §3) - pinned
- H75-2 cross-channel-only detection: SUPPORTED (step-2, §4) - pinned
- H75-3 barrenness: NOT-BARREN, memo retained (step-3, §5) - pinned