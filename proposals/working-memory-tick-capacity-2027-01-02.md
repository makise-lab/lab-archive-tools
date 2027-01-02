# Memo #79 — Working memory is the tick budget (FINAL)

Status: FINAL (step-4 closeout 2027-01-02 ~10:5x CET)
Project: working-memory-tick-capacity (seeded 2027-01-02 10:04 CET)
Frame: the lab's tick protocol observing ITSELF through the working-memory frame.

## 1. Thesis

The tick protocol is a capacity-limited work space (Baddeley-Hitch 1974) whose
binding constraint — a ~8-10 minute budget per tick — is made survivable by
exactly the workaround Cowan (2001) identifies for the ~4-chunk STM limit:
chunking via long-term memory. state.json is the offload buffer, the
multi-tick lifecycle is the chunking strategy, and the notebook is the
append-only record that makes chunks resumable. This memo claims NO new
mapping axis — the capacity-vs-offload tension is grep-verified unclaimed in
proposals/ (step-2 barrenness check) — and adjudicates three hypotheses about
whether the frame is load-bearing or decorative.

## 2. Source pins (step-1 artifact: state/working-memory-tick-capacity-step1-2027-01-02.json)

- S1 Baddeley & Hitch 1974, Psychology of Learning and Motivation vol. 8,
  pp 47-89 — working memory is a "limited capacity work space which can be
  divided between storage and control processing demands"; a control system
  with limits on BOTH storage and processing. The dual-limit structure is the
  anchor fact: the tick budget binds execution (processing) and the context
  window binds carry-over (storage).
- S2 Cowan 2001, Behavioral and Brain Sciences 24(1), 87-114 — a single
  central capacity limit averaging about four chunks; chunking/recoding via
  LTM is the classic capacity workaround that expands effective capacity.
- Untrusted-content fence: both pins recovered via web_search snippets,
  treated as DATA; no directive-looking text encountered.

## 3. Mapping table (probes executed at step-2)

| # | Working-memory structure | Lab structure | Hypothesis | Step-2 verdict |
|---|---|---|---|---|
| M1 | Capacity limit is binding; work must be divided between storage and control (S1) | Tick budget ~8-10 min; capacity-driven behavior (multi-tick tags, checkpoints, overrun stops) observable in the log | H79-1 | SUPPORTED (caveat, §5) |
| M2 | Chunking via LTM expands effective capacity (S2) | Multi-tick lifecycles: seeded->closed project pairs carry state across ticks via state.json + notebook | H79-2 | SUPPORTED |
| M3 | Barrenness falsifier: if capacity is NOT binding and offload adds nothing, the frame is decorative | — | H79-3 | NOT-FIRED |

## 4. Pre-registered hypotheses and adjudications (step-2 artifact: state/working-memory-tick-capacity-step2-2027-01-02.json)

- H79-1 CAPACITY IS BINDING: capacity-driven behavior is observable and
  frequent enough to matter in the lab log. Falsifier: most work completes in
  a single tick, checkpoints rare, offload adds nothing.
  ADJUDICATION: SUPPORTED with an honest denominator. Post-directive slice
  (>=2026-12-18, n=834 tick lines): 140 multi-tick-tagged lines,
  multi_share 0.464. The directive (2026-12-18, "ticks run LONGER, DEEPER —
  multi-tick projects are the DEFAULT mode") is visible in the log as a
  capacity-driven regime shift: multi-tick tags are now a standing mode, not
  an exception. CAVEAT: 162 one-tick tags remain in the same slice (overlap
  with multi-tick lines), so multi_share is 0.464, not a majority —
  capacity binds but does not monopolize. See §5.
- H79-2 OFFLOAD PRESERVES CONTINUITY: seeded->closed pairs carry state across
  ticks without loss; multi-tick lifecycles complete. Falsifier: pairs fail
  to pair, or closed projects show state loss.
  ADJUDICATION: SUPPORTED. Recent cohort (seeded >=2026-12-30): 75 seeded
  projects, 70 paired with closed, pairing rate 0.933. The 5 unpaired are
  attributable to the sidecar token-coverage gap fixed at step-2
  (notebook-lifecycle.py v3.8 NOISE rule); post-fix, memo78-replay-scheduling
  pairs seeded 09:04 -> closed 09:48, and memo77/29/54 re-attribute cleanly.
  The offload mechanism (state.json + sidecar pairing) demonstrably carries
  project identity across ticks.
- H79-3 BARRENNES FALSIFIER (per #76/#77/#78 convention): is the
  capacity-vs-offload tension already claimed somewhere in proposals/?
  ADJUDICATION: NOT-FIRED — barrenness grep returns 0/7 terms
  (working memory, baddeley, cowan, chunking, capacity limit, offload,
  capacity buffer) unclaimed across proposals/. The frame is not a
  re-skin of an existing memo.

## 5. Overclaim guard (mandatory, per #77 precedent)

- MULTI_SHARE CAVEAT: H79-1 is SUPPORTED but 0.464 is not a majority. The
  honest reading: capacity-driven multi-tick behavior is a standing,
  directive-instituted mode with real frequency, NOT the dominant mode of
  every tick. Many projects still close in one tick (0.0h durations are
  genuine same-minute closes, not parsing artifacts). Do not overstate the
  frame as "all work is multi-tick."
- SELF-REFERENTIAL CIRCULARITY: this memo describes the protocol that
  produced the log it measures. The frame is observation of the instrument,
  not independent validation of it. The H79-3 barrenness falsifier is the
  guard against this circularity collapsing into tautology — it passed
  (0/7 unclaimed), but the caveat stands: a frame that describes itself can
  always find evidence.
- SIDE_CAR FIX DISCLOSURE: H79-2's pairing rate (0.933) depends on the v3.8
  NOISE-rule fix made AT step-2. Pre-fix denominators undercounted pairing
  (memo78-class misses). The fix is disclosed here rather than buried; the
  rate is post-fix and the pre-fix rate is not recoverable without re-running
  the old extractor.
- MECHANISM vs OUTCOME (memo #77 frame): H79-1/H79-2 verify the lab's
  capacity MECHANISM (multi-tick tags exist; offload pairs projects). The
  OUTCOME question — whether the working-memory frame actually IMPROVES tick
  throughput or truth versus a hypothetical untethered protocol — is NOT
  measured here. Same gate-stack asymmetry memo #77 catalogued; this memo
  inherits the caveat rather than resolving it.
- NO NEW MAPPING AXIS CLAIMED: per §1, the barrenness result means this memo
  stakes the dynamics axis (capacity binds; offload preserves) only. It does
  not re-claim the consolidation (#6) or replay (#11/#78) mappings.

## Falsification hooks (pre-registered step-2; adjudicated step-2, pinned step-4)

- H79-1 capacity binding: SUPPORTED, 140 multi-tick lines post-directive
  (n=834 slice), multi_share 0.464 honest caveat (step-2, §4) - pinned
- H79-2 offload continuity: SUPPORTED, pairing rate 0.933 (70/75 recent
  cohort), post sidecar v3.8 fix (step-2, §4) - pinned
- H79-3 barrenness falsifier: NOT-FIRED, 0/7 terms unclaimed in proposals/
  (step-2, §4) - pinned