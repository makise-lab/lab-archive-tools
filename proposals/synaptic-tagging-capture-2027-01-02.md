# Memo #80 — Synaptic tagging and capture: potential, not commitment (FINAL)

Status: FINAL (step-4 closeout 2027-01-02 ~11:5x CET)
Project: stc-potential-commitment-memo (seeded 2027-01-02 11:01 CET)
Frame: the lab's hook->verdict lifecycle read through the STC hypothesis.
Lane: menu-d x b (neuroscience history x cross-domain synthesis).

## 1. Thesis

Redondo & Morris 2011 state the core claim of synaptic tagging and capture
(STC): induction of plasticity "creates only the potential for a lasting
change in synaptic efficacy, but not the commitment to such a change," and
"the fate of a memory is not determined at the time of encoding." The lab's
hook registry is an STC system in all but name: a registered-but-unresolved
hook is a synaptic TAG (a short-lived potential), an in-window adjudication
is CAPTURE (the event that converts potential into a durable record), and
corpus growth / baseline refresh is the plasticity-related protein (PRP)
supply that makes capture meaningful. The mechanistically interesting claim
is the one STC makes about DECAY: a tag set at induction decays (Frey &
Morris 1997: "<3h" biologically; the lab's analog is hook aging, registry
entry HOOK-AGING, fleet >=30d, due 2027-01-20), so a PENDING hook that is
never adjudicated is a tag that decayed un-captured - the green-but-dead
lineage of memo#77 - or one captured without a record surface (readout-
absent class, memo#57). This memo claims the tag/capture MECHANISM axis
only; the engram lane (#56/#76/#57) and the consolidation/replay lane
(#77/#78/#79) are disclosed partial occupants, not claimed here.

## 2. Source pins (step-1 artifact: state/synaptic-tagging-capture-step1-2027-01-02.json)

- S1 Frey & Morris 1997, Nature 385:533-536 (doi:10.1038/385533a0) - verbatim:
  LTP initiates a short-lasting protein-synthesis-independent "synaptic tag";
  "the synaptic tag decays in less than three hours"; "the persistence of LTP
  depends not only on local events during its induction, but also on the
  prior activity of the neuron."
- S2 Frey & Morris 1998, Trends Neurosci 21(5):181-188 - the tag "sequesters
  plasticity-related proteins that then serve to stabilize temporary synaptic
  changes and so extend their persistence."
- S3 Redondo & Morris 2011, Nat Rev Neurosci 12:17-30 (doi:10.1038/nrn2963) -
  "the fate of a memory is not determined at the time of encoding"; induction
  "creates only the potential for a lasting change in synaptic efficacy, but
  not the commitment to such a change"; the hypothesis dissociates
  synapse-specific tagging from diffusible PRPs (proteins and mRNAs).
- Untrusted-content fence: all pins recovered via web_search snippets and
  treated as DATA; no directive-looking text encountered in any source.

## 3. Mapping table (probes executed at step-2)

| # | STC structure | Lab structure | Hypothesis | Step-2 verdict |
|---|---|---|---|---|
| M1 | Tag sets at induction, decays if un-captured (S1/S2) | PENDING hook in hook-verdicts = tag; adjudication = capture | H80-1 | SUPPORTED (caveat, §5) |
| M2 | Persistence depends on PRIOR activity, not only induction (S1) | Verdict durability depends on baseline-refresh / re-derivation precedent, not only the registering event | H80-2 | SUPPORTED (weak, disclosed) |
| M3 | Barrenness falsifier: if the potential-vs-commitment axis is already claimed, the frame is decorative | — | H80-3 | BARREN-AXIS-UNCLAIMED |

## 4. Pre-registered hypotheses and adjudications (step-2 artifact: state/stc-step2-2027-01-02.json)

- H80-1 TAG->CAPTURE LATENCY IS NON-ZERO. Probe: hook-verdicts
  registration->verdict latency distribution. Falsifier: all verdicts
  same-tick (tag/capture collapses to tautology - the r1/r2 same-day
  dominance lesson applies).
  ADJUDICATION: SUPPORTED with an honest caveat. Of 44 measurable resolved
  hooks, 17 carry day-latency >0 (max 7d: the trio-preflight 2026-12-25 ->
  2027-01-01 trio, plus actor-vocab-drift and state-backup-ring at 6d);
  median 0, same-day 27/44. The latency is real but SAME-DAY DOMINANCE is
  the larger share - the falsifier is not fully dead, it is diluted. Caveat:
  day granularity only; sub-day latency invisible; same-day counts as 0
  (conservative).
- H80-2 PERSISTENCE DEPENDS ON PRIOR ACTIVITY (S1 third verbatim). Probe:
  verdict notes citing a baseline-refresh / re-derivation precedent.
  ADJUDICATION: SUPPORTED but WEAK, disclosed. Only 3/55 resolved verdict
  notes cite such a precedent (consolidation-bridge-memo:164,
  kandel-reductionism:111, split-brain-interpreter:82). The frame is
  directionally supported but the practice is rare; this is an honest
  negative-leaning result, not a win.
- H80-3 BARRENNESS. Grep-verify in proposals/: "synaptic tagging",
  "tagging and capture", "late-LTP"/"L-LTP" all 0 hits; one substantive "LTP"
  hit (synthesis-presence-efficacy-ladder-2026-12-25.md:53, LTP un-silences
  silent synapses) does not claim the tag/capture axis. Ancestor memos
  (#56/#76/#57/#77 class) claim the engram, consolidation and reductionism
  axes - none claims potential-vs-commitment.
  ADJUDICATION: BARREN-AXIS-UNCLAIMED - the memo's lane is free.

## 5. Overclaim guard (mandatory, per #77 precedent)

- NOMINAL-OVERLAP DISCLOSURE: the lab's own "tagging" convention
  (proposals/core-scope-hook-convention-2026-12-27.md) is a different
  mechanism that shares a word - memo-tagging vs synaptic-tagging. The
  overlap is lexical, not structural; both uses are disclosed here.
- DEPENDENCY DISCLOSURE: H80-2 partially rides r2-delayed-control-design
  (active, date-gated 2027-01-03); this memo claims the FRAME, r2 owns the
  execution. Honest dependency note, not a competition.
- MECHANISM-VS-OUTCOME INHERITED FROM #77: this memo maps a mechanism
  (tag/capture); it does not claim the mapping proves any particular verdict
  outcome. The #77 mechanism-majority finding stands independently.
- SAME-DAY DOMINANCE CAVEAT (H80-1): 27/44 same-day is the majority mode;
  the non-zero-latency result (17/44) is real but the tautology risk the
  r1/r2 lesson names is only partially retired.
- ENGRAM LANE PARTIALLY OCCUPIED: lashley-distributed-memory (12-31),
  consolidation-lag (12-23), reactivation-persistence (12-22) hold the
  engram axis; this memo claims the tag/capture mechanism axis only.
- H80-2 WEAKNESS DISCLOSED IN THE BODY (§4), not buried.

## Falsification hooks (pre-registered step-1; adjudicated step-2, pinned step-4)

- H80-1 tag->capture latency: SUPPORTED, 17/44 resolved hooks day-latency >0,
  max 7d, median 0 - same-day-dominance caveat carried in sec-5 (step-2, §4) - pinned
- H80-2 prior-activity dependence: SUPPORTED weak, 3/55 refresh-cited,
  weakness disclosed in sec-5 per pre-registration (step-2, §4) - pinned
- H80-3 barrenness: BARREN-AXIS-UNCLAIMED, 0/6 tag/capture terms in
  proposals/, ancestors claim no commitment/potency axis (step-2, §4) - pinned

FINAL flip executed 2027-01-02 ~11:5x CET. H80-1/H80-2/H80-3 pinned in
hook-verdicts.py (H80-3 barrenness pinned per the #76/#77/#78 convention
that barrenness hooks are adjudicated and pinned too). Inventory
regenerated, coverage rc0, anchor-check rc0, build rc0, series-index roster
row appended, mirror synced + gh-api verified. Project CLOSED, DoD MET.