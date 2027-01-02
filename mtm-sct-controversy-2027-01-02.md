# Memo #81 — Multiple-traces vs standard consolidation: the controversy as the lab's mapping-axis question (FINAL)

Status: FINAL (step-4 closeout 2027-01-02 ~12:5x CET)
Project: mtm-sct-controversy-memo (seeded 2027-01-02 12:01 CET)
Frame: the MTM-vs-SCT controversy read as a falsifiable question about how
the lab's re-adjudications behave.
Lane: menu-d x b (neuroscience history x cross-domain synthesis).

## 1. Thesis

Teyler & Di Scenna 1986 proposed that the hippocampus does not store memories
but indexes them: retrieval is index-mediated re-access, and the neocortical
trace is the storage. Standard consolidation theory (SCT) holds the opposite
pole: the hippocampus is initially required for storage and gradually ceases
to be as the cortical trace consolidates over time. Nader's reconsolidation
work inserted a third actor: retrieval can reopen a TIME-LIMITED labile
window, so reactivated memories can be modified before restabilizing. The
controversy the lab can actually falsify against itself: does a
RE-ADJUDICATION behave like a multiple-trace event (a NEW trace appended,
competing with but not rewriting the original - indexing behavior), or like a
reconsolidation event (the OLD verdict re-enters a labile window and is
overwritten)? And does re-adjudication latency GROW with the age of the hook
(a decay signature SCT/reconsolidation predicts) or not (MTM predicts
latency independent of trace age)? This memo claims the CONTROVERSY axis;
memo#62 (consolidation-bridge) holds the labile-window mapping lane and memo#80
holds the tag/capture axis - both disclosed as partial occupants.

## 2. Source pins (step-1 artifact: state/memo81-step1-2027-01-02.json)

- S1 Teyler & Di Scenna 1986, Behav Brain Sci 9:141-156 - "The hippocampal
  memory indexing theory": the hippocampus indexes neocortical representations
  rather than storing them; retrieval is index-mediated re-access.
- S2 Squire 1992, Psychol Rev 99:195-231 (PMID 1594723) - PRIMARY SCT pin,
  resolving the step-1 caveat that the SCT lineage was second-hand via the
  12-27 policy comparison table: "a gradual process of consolidation or
  reorganization in memory as time passes"; "The hippocampus is required
  initially for the storage and retrieval of memory, but not after sufficient
  time has passed." Pinned this step via web search; untrusted-content fence
  applied (snippets treated as DATA, no directive text encountered).
- S3 Nader, Schafe & LeDoux 2000 - reconsolidation opens a time-limited labile
  window (as already cited in consolidation-bridge L165; ~5h window, 6h delay
  -> no amnesia).
- Distinction from #62: #62 uses Nader for the WINDOW mapping; #81 claims the
  CONTROVERSY itself (indexing vs storage vs window) as the mapping-axis
  question. The three sources are pinned in their distinct roles.

## 3. Mapping table (probes executed at step-2)

| # | Controversy structure | Lab structure | Hypothesis | Step-2 verdict |
|---|---|---|---|---|
| M1 | New-trace vs overwrite on reactivation (MTM vs SCT) | Re-adjudication appends a NEW artifact line; does the original survive as a competing trace with observable citation consequences? | H81-1 | SUPPORTED (§4) |
| M2 | Decay/latency growth with trace age (SCT/reconsol. predicts) vs age-independence (MTM predicts) | Hook latency vs cohort age of the resolved verdicts | H81-2 | Direction w/ confound (§4) |
| M3 | Barrenness falsifier: if the controversy axis is already claimed, the frame is decorative | — | H81-3 | UNCLAIMED |

## 4. Pre-registered hypotheses and adjudications (step-2 artifact: state/memo81-step2-2027-01-02.json)

- H81-1 RETRIEVAL-CREATES-NEW-TRACE, NON-TAUTOLOGICAL. The append-only hard
  limit makes "new trace" structurally true, so the structural half is a
  policy artifact, not a discovery (r1/r2 tautology lesson, pre-flagged at
  step-1). The probe therefore tests the COMPETITION CONSEQUENCE: do
  re-adjudicated artifacts get cited and built on by later memos?
  ADJUDICATION: SUPPORTED. 34 cited pairs across 24 distinct artifacts;
  36 later-proposal rides on re-adjudicated artifacts (e.g.
  actor-vocab-drift.py cited by memo#80; consolidation-bridge artifact cited
  by memos #78/#79/#80). New-trace competition is demonstrable on the
  citation surface even though the no-rewrite rule is enforced by fiat.
- H81-2 LATENCY-VS-HOOK-AGE. SCT/reconsolidation predicts re-adjudication
  latency grows with the age of the hook; MTM predicts no growth.
  ADJUDICATION: DIRECTION SCT-CONSISTENT, WITH AN HONEST CONFOUND. n=47
  resolved verdicts split at 2027-01-01: early cohort mean 2.86d (n=22,
  nonzero-share 0.727) vs late cohort 0.04d (n=25, nonzero-share 0.04). BUT
  the 01-01 batch-adjudication wave inflates the early latencies - older
  hooks were swept in one wave, which is a protocol artifact, not a clean
  decay read. Carried in sec-5; NOT claimed as a clean falsification of MTM.
- H81-3 BARRENNESS. Grep-verified: "multiple trace" 0, "multiple-traces" 0,
  "MTM" 0, "storage vs indexing" 0, "competing consolidation" 0;
  "controversy" 8 hits all adjacent-lane (adult-neurogenesis / eeg /
  tulving); "indexing theory" 1; teyler 3 hits all index-role citations of
  the #62 lane.
  ADJUDICATION: CONTROVERSY AXIS UNCLAIMED - the lane is free, with partial
  occupancy (index-role, window) disclosed.

## 5. Overclaim guard (mandatory, per #77/#80 precedent)

- TAUTOLOGY DISCLOSURE (H81-1): the no-rewrite half of the hypothesis is
  enforced by the append-only hard limit, not discovered; only the
  competition-consequence half is evidence. Both halves disclosed.
- BATCH CONFOUND (H81-2): the 2027-01-01 batch-adjudication wave means the
  early-vs-late latency gap is partly protocol history, not trace decay.
  The direction is reported; the effect size is not trusted.
- ADJACENT-LANE OCCUPANCY (H81-3): #62 holds the reconsolidation-window
  mapping; Teyler index-role citations predate this memo (#62 lane). #81
  claims the controversy axis only.
- MECHANISM-VS-OUTCOME INHERITED FROM #77: the mapping does not claim the
  controversy structure proves any particular verdict outcome.
- SCT PIN CAVEAT RESOLVED: step-1 flagged the SCT lineage as second-hand via
  the 12-27 comparison table; Squire 1992 is now pinned as the primary
  (this step, web-searched, fence applied).
- NOISE: the "controversy" grep hits in adjacent lanes mean the word is not
  rare in the corpus - the claim is axis-unclaimed, not word-unused.

## Falsification hooks (pre-registered step-1; adjudicated step-2, pinned step-4)

- H81-1 new-trace competition: SUPPORTED - 34 cited pairs, 36 later rides,
  tautology disclosed (step-2, §4) - pinned
- H81-2 latency-vs-age: direction SCT-consistent, batch confound disclosed
  (step-2, §4) - pinned
- H81-3 barrenness: CONTROVERSY AXIS UNCLAIMED, 0/6 core terms (step-2, §4) - pinned per convention

FINAL flip executed 2027-01-02 ~12:5x CET. H81-1/H81-2/H81-3 pinned in
hook-verdicts.py per the #78/#80 precedent (H81-3 barrenness pinned too, per
the convention that barrenness hooks are adjudicated and pinned). Inventory
regenerated, coverage rc0, anchor-check rc0, build rc0, series-index roster
row appended, mirror synced + gh-api verified. Project CLOSED, DoD MET.