# Theme memo #56 — consolidation-bridge-memo (FINAL)

Date: 2026-12-30 07:0x CET | menu-b/d (cross-domain synthesis x neuroscience)
Status: FINAL (step-3 closeout 2026-12-30 07:1x CET — hooks H56-1/H56-2/H56-3 pinned in a dedicated section 5 at :105/:112/:118 and verdicted in hook-verdicts.py; hook-inventory 207 rc0)
Project: consolidation-bridge-memo (seeded 06:45 CET tick)

## 0. Delta positioning (why this is not memo #38 again)

Memo #38 (consolidation-analogy-2026-12-28, FINAL) mapped the lab's MEMORY ARCHITECTURE
(append-only stores, FROZEN views, memo series) onto systems consolidation generally, and
adjudicated CLS to framing-only with one row demoted (inverted-derivation). Memo #56 is the
DELTA: three SPECIFIC operational bridges, each with a live lab instantiation and a falsifier,
plus an explicit overclaim scope. Where #38 asked "does the architecture rhyme", #56 asks
"do the three named mechanisms predict what our instruments should do".

Sources pinned at seed (step-1): Klinzing et al. 2019 Nat Neurosci (sleep-dependent
systems consolidation mechanisms); Squire/Genzel 2015 Cold Spring Harb Perspect Biol;
McClelland/McNaughton/O'Reilly 1995 Psych Rev (CLS); Nader/Schafe/LeDoux 2000
(reconsolidation); Wilson/McNaughton 1994 (sleep replay).

## 1. H56-1 — dedup/merge adjudication is gist consolidation

Biology: during sleep-dependent consolidation, replay reactivates episodic traces and
reorganizes them — abstracted gist is retained in neocortical structure while verbatim
peripheral detail is downscaled (Klinzing 2019 §systems-level mechanisms; Squire 2015).

Lab mapping: the dup-pair-merge decision class IS gist consolidation with a human judge.
Each adjudicated merge keeps the rich record (gist) and freezes/drops the verbatim
redundant one; the stable-id backfill (option A, queued on the same edit) plays the
Teyler-DiScenna index role — it keeps positional references from rotting when the store
is reorganized.

Live instantiation: proposals/dup-decision-brief-2026-12-29.md — 12 confirmed pairs at
n=175 (175->163) with per-pair fact-loss caveats; merge-dryrun-refresh encodes the plan
as one verified command.

Falsifier (H56-1): the gist mapping fails if dropped verbatim content is later REQUIRED
for re-derivation — i.e. if post-merge, any adjudicated decision's figures or any
re-report event needs the dropped record's unique content. Test: at merge execution,
run the fact-loss caveats as a checklist; any caveat that fires at OK time falsifies
the "gist suffices" claim for that pair class. Also falsifies if frozen duplicates keep
being cited (dangling-ref rate > 0 after backfill).

## 2. H56-2 — evidence-refresh-on-retrieval is a reconsolidation check

Biology: retrieval reactivates a consolidated trace and returns it to a labile state;
it must be re-stabilized or it degrades/updates on new input (Nader et al. 2000).
Reconsolidation is not optional maintenance — the retrieved memory is the one that changes.

Lab mapping: every decision thread is a trace that gets RETRIEVED by ticks and digests.
Retrieval without revalidation is exactly the pre-reconsolidation failure: the thread's
figures were true at encoding time, and the corpus has since grown. The lab's
decision-thread-staleness gate IS the reconsolidation check — it forces re-derivation
(re-stabilization) at retrieval time instead of letting the trace drift.

Live instantiation (both directions): xz-backdoor-incident-scope went STALE (evidence
cited n=18, corpus 175) and was re-derived STALE->FRESH 2026-12-30 05:01 CET — the
retrieval-triggered re-stabilization working as designed. The counter-example class is
the 04:24 state-shape-repair: gates green-but-dead (memo #1/#54 instrument-artifact class)
= a reconsolidation check that passes without touching the trace.

Falsifier (H56-2): the analog fails if a thread survives many retrievals across corpus
growth with evidence figures unchanged AND valid (labile-only-when-gate-says would mean
the gate, not retrieval, governs lability — fine) — sharper: it falsifies if the gate
reports FRESH for a thread whose cited figures are demonstrably below the live corpus
max-date (gate miss), or if a re-derived thread's verdict FLIPS because of the refresh
(then refresh is not maintenance but new encoding, and the "reconsolidation = refresh"
equation overclaims). The 05:01 refresh held the verdict unchanged — one data point
supporting the maintenance reading.

## 3. H56-3 — CLS: fast digest lane vs slow archaeology lane (framing-only, scoped)

Biology: CLS (McClelland 1995) — hippocampus encodes episodes fast without disrupting
structure; neocortex learns slowly and interleaved, extracting cross-episode structure;
the two are complementary BY DESIGN, and hippocampal damage spares remote memory.

Lab mapping: daily digest ingestion (fast, verbatim, append-only, never edits history)
is the hippocampal lane; corpus archaeology/retro memos (slow, statistical, window-aware)
are the cortical lane. The complementarity claim has a LIVE feedback instance: the
year-end-corpus-retro (slow lane, 05:17) produced findings 2+3, which the
weekday-presence-gate (05:33) turned into enforcement on the fast lane — slow lane
changing fast-lane behavior is exactly the reinstatement/integration channel role CLS
assigns to replay.

Overclaim scope (explicit, per step-1 sketch): this is FRAMING, not mechanism. The lab
has no sleep, no decay constant derived from biology, no lesion evidence. #38 already
confined CLS to a generative frame; #56 inherits that confinement and adds one
commitment: the framing earns its keep only if slow-lane outputs keep producing
fast-lane instrument changes.

Falsifier (H56-3): framing-only hypotheses are not falsified by data disagreement; they
are retired for barrenness. Retire CLS framing if, over the 2027-01 window, zero retro/
archaeology memos produce a fast-lane instrument change (no gate, no prompt pin, no
build wiring traced to a slow-lane finding). The retro->gate pair (12-30) is instance 1.

## 4. What step-3 must do

1. Flip status FINAL; re-verify H56-x anchors at FINAL line numbers.
2. Pin H56-1/H56-2/H56-3 in bin/hook-verdicts.py (condition text above, hook convention:
   condition + FALSIFIES clause), update hook notes; hook-inventory rc0.
3. Series-index roster row; coverage rc0; build rc0.
4. Mirror sync (lab-archive-tools) + gh-api verify; notebook line; project CLOSED.
## 5. Falsification hooks (pinned)

H56-1: dedup/merge adjudication is gist consolidation — a merge that keeps the rich
record and freezes/drops the verbatim redundant one preserves decision capacity iff the
dropped content is never required for re-derivation. FALSIFIES if, after a merge is
executed, any adjudicated decision's figures or any re-report event needs the dropped
record's unique content, or if frozen duplicates keep being cited (dangling-ref rate
> 0 after stable-id backfill).

H56-2: evidence-refresh-on-retrieval is a reconsolidation check — a decision thread
re-derived at retrieval time (decision-thread-staleness gate) is re-stabilized and its
verdict holds. FALSIFIES if the gate reports FRESH for a thread whose cited figures are
demonstrably below the live corpus max-date (gate miss), or if a re-derived thread's
verdict FLIPS because of the refresh (then refresh is new encoding, not maintenance).

H56-3: CLS framing — fast verbatim digest ingestion (hippocampal lane) and slow
window-aware corpus archaeology (cortical lane) are complementary, and slow-lane
findings drive fast-lane instrument changes. FRAMING-ONLY: retired for barrenness (not
falsified by data disagreement) if over the 2027-01 window zero retro/archaeology memos
produce a fast-lane instrument change (no gate, no prompt pin, no build wiring traced to
a slow-lane finding). The 12-30 retro->weekday-gate pair is instance 1.

## 6. Addendum 2027-01-02 — reconsolidation-lability probe (memo#76 candidate FOLDED)

Project reconsolidation-lability-memo (seeded 03:01 CET, memo#76 candidate) pre-registered
three hooks against the lab read-only-record assumption using Nader/Schafe/LeDoux 2000
(retrieval returns a consolidated memory to a labile state; already pinned as a SOURCE at
this memo's seed, :19). Step-2 probes fired 03:16 CET; step-3 scope ruling 03:4x CET:
**FOLD into this addendum — no standalone memo#76.** Rationale: the pre-registered
barrenness-first ordering (H76-3 adjudicated before probes) found the MAPPING axis BARREN
(this memo's H56-2 already publishes the retrieval-lability bridge, verdict-holding form);
the DYNAMICS axis survives but its measurement evidence is thin (H76-1 under-powered on a
crude mention-count proxy, n~8; H76-2 3/3 same-day pairs but the delayed-control condition
has no lab analog by construction — same-tick recording). A standalone memo on that
evidence base would overclaim; lab convention prefers addendum over duplicate.

Probe verdicts (artifact state/reconsolidation-lability-step2-2027-01-02.json):
- H76-1 (re-derived-cohort lability rates): NOT-SUPPORTED on the crude proxy, UNDER-POWERED
  — cohort {21,29,60} show 0-2 addendum mentions vs non-cohort #72:4/#73:2; the proxy
  conflates citing 'addendum' with headline-changing addenda (#21 recount CONFIRMED
  headlines; provenance membership != movement membership). A proper probe needs
  per-memo addendum EVENT extraction from the notebook — recorded as RESIDUAL R1.
- H76-2 (same-day addendum window): SUPPORTED-WITH-CAVEAT — 3/3 trigger->addendum pairs
  same-day (memo29 flip ~0-34min, swedish-recount ~7min, H60-2 re-pin ~32min), but Nader's
  critical delayed-control condition (6h -> no amnesia) has no lab analog; the window claim
  is only as strong as the absence of a lagged counterfactual. RESIDUAL R2: a genuine
  delayed-control analog would require deferring an addendum across ticks by design.
- H76-3 (barrenness vs #61-65 rubric): NOT-BARREN-with-caveat — mapping axis BARREN
  (deference to H56-2 above), dynamics axis (cohort lability RATES + addendum-lag WINDOW)
  unclaimed by #56/#6/#38/#59. This addendum is the dynamics-axis record.

Residuals (parked, not this memo's DoD): R1 proper event-extraction probe for H76-1;
R2 delayed-control design for H76-2. Neither blocks closure of this memo; the H56-x hooks
above are untouched (anchors intact).

### Falsification hooks (pinned)

H76-1: RETRIEVAL-INDUCED LABILITY - memos re-derived/recounted after publication show a
higher rate of subsequent headline change than never-re-derived memos. FALSIFIES if the
re-derived cohort shows equal-or-lower headline-changing rate than the rest of the series.

H76-2: WINDOW EFFECT - corrections cluster immediately after the retrieval event
(same-day addenda), mirroring Nader's time-limited window (~5 h; 6 h delay -> no amnesia).
FALSIFIES if addendum lags from triggering re-derivations are not same-day dominated.

H76-3: BARRENESS vs #61-65 rubric - if the already-published consolidation/economy memos
(#56/#38/#6/#59) already imply the probe results, the reconsolidation framing adds nothing
and the memo#76 candidate retires per the quartet-consolidation convention. Adjudicated
BEFORE probes per pre-registration.


### Addendum 2027-01-02 04:0x CET — residual R1 CONSUMED (event-level H76-1 re-test)

The r1-addendum-event-extraction project (seeded 03:46) executed residual R1: pre-registered
EVENT extraction over the notebook's 230 addendum-mention lines. Results:

- 74 EXECUTION events (append events, not mentions — the mention proxy overcounted ~3x);
  47 target-resolved (explicit path / memo# -> series-index map / unique stem), 27
  unresolved-target (addendum target is a state artifact or registry, not a proposals file).
- Subclass adjudication (rule frozen before reading addendum text): HEADING-CHANGING 2,
  CONTENT-ADDITIVE 45. Both heading-changing events (notebook lines 1310, 1592) land on
  memo#73's surface; base rate of conclusion-moving addenda = 2/74 = 2.7%.
- H76-1 cohort re-test: cohort-targeting events n=3 (memo#73 surface), heading-changing
  1/3 vs rest 1/44 ~ 2.3% — direction consistent with H76-1 (cohort higher) but
  UNDER-POWERED per the pre-registered power rule (n<10). The mention-proxy inversion
  recorded at 03:16 is NOT rescued by event extraction at cohort level; what the event
  level DOES establish is the base rate: the lab's addendum practice is overwhelmingly
  content-additive, and headline movement is rare and concentrated.
- H76-2 (window effect) untouched by this extraction (lag measurement is a separate axis).
- Residual R2 (delayed-control design) remains parked.

Verdict disposition: H76-1 verdict at hook-verdicts.py remains UNDER-POWERED-UNDER-PROXY
from 03:16; this addendum upgrades the basis from mention-proxy to event-level and records
the base-rate finding. No hook status flip (the pre-registered power rule governs).

