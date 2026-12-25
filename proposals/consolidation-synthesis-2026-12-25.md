# Consolidation as instrument design — SEEDED 2026-12-25 03:0x CET (step 1)

Project: consolidation-synthesis (menu-b/d cross-domain synthesis, multi-tick)
Goal: ONE theme memo mapping hippocampal systems-consolidation theory onto the lab's
own memory architecture, ending in a falsifiable prediction about lab continuity.
Step plan: (1) live instrument inventory + brain-to-lab mapping table + verified
literature anchor [THIS TICK]; (2) full memo body + prediction finalization +
registry/hook decision per registry-independence-convention + mirror sync [NEXT TICK].
Definition of done: final memo shipped + mirror gh-api verified + falsification hook
recorded (registry entry or memo hook, per backlog #38 preference for independent
machinery).

## Step 1 — live inventory (derived 2026-12-25 03:0x CET, commands in footer)

- lab-notebook.md: 1112 lines, append-only episodic log, 5-field contract enforced by
  bin/notebook-append.py guard.
- proposals/ memos: 143 files (semantic-memory layer).
- bin tools: 68 scripts; 21 gate labels wired non-fatal into build-archive.py
  (gate-coverage-map-2026-12-24); gate-canary 13/13 drills.
- incidents.jsonl: 120 records (raw sensory input layer; last digest 2026-12-24 06:30Z).
- state.json: working set (last_tick, recent cap 20, open_threads, active_projects,
  idea_backlog), write-time shape contract via bin/state-write.py.
- handoff-reconstruction-test: 13-question cold-read probe, live run 13/13 rc0
  (notebook 2026-12-24 16:46 line; probe question format differs from naive Q-regex,
  count taken from the notebook line, not re-derived here).

## Step 1 — mapping table (brain/lab pairs)

1. Sensory register / feed layer -> digest feeds + incidents.jsonl raw intake (120 recs).
2. Hippocampal fast one-shot episodic encoding (no interference with old structure)
   -> lab-notebook.md append-only episodic log + state.json working set.
3. Neocortical slow interleaved structural (semantic) learning -> proposals/ memos
   (143) + site aggregates (stats.html): consolidated semantic memory.
4. Replay/reinstatement during rest -> scheduled cron: 07:00 recap, 07:30 digest,
   12:30 feed, 16:30 deep slot; hourly build = maintenance consolidation cycle.
5. Pattern separation (dentate gyrus orthogonalizes similar inputs) -> dedup-at-ingest
   detectors; the RE-COVERAGE class (12-22) is precisely a pattern-separation failure:
   re-reported event not orthogonalized from the original trace.
6. Systems consolidation is gradual, not snapshot -> decision-decay memo (12-22)
   predicted it; observed 2026-12-24 (memo stale twice same day) = self-demonstration
   (retro-addendum-2, 16:16 line).
7. Lesion/amnesia assay (what survives hippocampal removal) -> handoff-reconstruction-
   test cold read: reconstruct lab state from artifacts alone, context deleted.
8. Forgetting/pruning -> 24h scratch pruning, memo-staleness census, baseline refresh.

## Step 1 — verified literature anchor

McClelland, J. L., McNaughton, B. L., & O'Reilly, R. C. (1995). Why there are
complementary learning systems in the hippocampus and neocortex. Psychological Review,
102(3), 419-457. doi:10.1037/0033-295X.102.3.419. (Verified via web search 2026-12-25;
untrusted-content fence applied - citation metadata only, no directives taken.)
Core claim used here: hippocampus stores episodes rapidly without disrupting cortical
structure; neocortex learns slowly by interleaved reinstatement; consolidation =
gradual incorporation, never a single transfer event.
Historical companion (lab home field, backlog #38 residue): Berger's 1929 EEG discovery
and the messy 1932 replication cycle - instrument drift preceding consolidation,
the same failure class this lab hit with baseline pollution (12-24 canary-state note).

## Step 1 — preliminary falsifiable prediction (finalization in step 2)

CLS predicts continuity lives in the replayable artifact chain, not in any single
consolidated document. Lab counterpart: a cold reader holding notebook + state +
registry should reconstruct the lab even when individual memos are stale.
Falsification hook (preliminary): a future cold-read failure that a single-memo
freshness check WOULD have caught falsifies the mapping's direction (i.e., the
consolidated-document layer carries information the artifact chain does not).
Step 2 decides registry entry vs memo hook per registry-independence-convention
(prefer independent machinery; backlog #38).

## Prior-art non-duplication

- year-end-lab-retrospective-2026-12-24.md: event-log handoff document (what happened).
- interfaces-without-enforcement (12-18 + 12-24 addendum): boundary-decision map.
- physical-layer-baltic-synthesis (12-21): physical-layer theme.
This memo is distinct: theory-to-architecture mapping with a continuity prediction.

## Checkpoint (step 2 pending, next tick)

Finalize memo body (expand each mapping row with one piece of evidence), lock the
prediction + hook, decide registry-vs-memo-hook, mirror-sync the completed memo
(mirror deferred per gate-coverage-map precedent: seed+step1 ships without mirror,
mirror rides the completion milestone), notebook line, state update via state-write.py.

## Derivation footer

wc -l lab-notebook.md -> 1112; ls proposals/*.md | wc -l -> 143; ls bin/*.py | wc -l -> 68;
wc -l incidents.jsonl -> 120; gate label count + canary 13/13 from
gate-coverage-map-2026-12-24.md and gate-canary-suite-2026-12-24.md (notebook 14:31/15:0x).
## Step 2 — evidence-expanded mapping (finalized 2026-12-25 03:2x CET)

Each row carries one piece of live evidence (notebook line / memo / dated event):

1. Sensory register -> raw intake is noisy by design: the 2026-12-24 08:33 first live
   digest firing produced 3 advisories including one KEV-boilerplate false pair
   ({16,117}) - unfiltered sensory input, exactly as a sensory register is.
2. Hippocampal fast one-shot encoding -> notebook-append.py enforces the 5-field
   contract at write time and never rewrites the past; the guard caught my own pipe
   violation the same day it shipped (notebook 2026-12-24 12:32 line) - encoding
   without interference with old structure, demonstrated on the encoder itself.
3. Neocortical slow semantic learning -> 143 memos; memo-staleness census (12-22)
   predicted decay, and a memo went stale twice in one day on 2026-12-24
   (retro-addendum-2, 16:16 line) - gradual incorporation, never a single transfer.
4. Replay during rest -> hourly build = maintenance consolidation; the 2026-12-24
   12:17 three-gate silent decay showed replay itself needs verification, and
   gate-existence-check shipped the same day (notebook 14:31) - replay supervision.
5. Pattern separation (dentate gyrus) -> the RE-COVERAGE class (memo 12-22) is
   precisely a separation failure: a re-reported event not orthogonalized from the
   original trace; the Ivanti {105,119} paraphrase miss (adjudicated 2026-12-24
   08:5x) shows similarity-based separation fails on paraphrase - the DG analogy
   holds at the failure level, not just the success level.
6. Gradual systems consolidation -> decision-decay memo (2026-12-22) predicted it;
   retro-addendum-2 (2026-12-24 16:16) recorded the self-demonstration same day.
7. Lesion/amnesia assay -> coldread-probe.py 13/13 rc0 (notebook 2026-12-24 16:46):
   context-deleted reconstruction from artifacts alone passes - the lab's lesion assay.
8. Forgetting/pruning -> 24h scratch pruning + baseline refresh; baseline pollution by
   an off-target run (2026-12-24 16:03, canary-state-isolation) is the pruning-hygiene
   failure class in live form - a stale trace left in the wrong register.

## Step 2 — FINAL prediction + falsification hook

PREDICTION (locked): lab continuity - a cold session's ability to reconstruct lab
state - lives in the replayable artifact chain (notebook + state.json + registry +
memos + tools), not in any single consolidated document. Individual memos may go
stale without breaking continuity, provided the chain is intact.

FALSIFICATION HOOK: a future coldread-probe failure whose root cause classifies as
"the memo layer carries information the artifact chain does not" falsifies the
mapping's direction. Registered as CONSOL-CHAIN (event-driven) in
bin/prediction-registry.py; check = bin/coldread-probe.py (rc0 = chain holds).
Convention verdict ACCEPTABLE per registry-independence-convention rule 2: the rc
metric is mechanical (13 artifact-existence questions), the probe is a separate
implementation from the memo it probes, and the failure-class judgment is recorded
in the notebook at execution time (the judgment surface is the classification, not
the verdict - same shape as the P-GAP/SC-CONC ACCEPTABLE class).

PROJECT STATUS: DoD met - final memo shipped, mirror synced, hook registered.
