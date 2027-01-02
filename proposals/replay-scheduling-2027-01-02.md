# Memo #78 — Replay Is Scheduled, Not Random: Timing Asymmetry as the Falsifiable Core (FINAL)

Project: memo78-replay-scheduling | Seeded 2027-01-02 09:04 CET | Status: FINAL (step-4, 2027-01-02 09:4x CET)

## 1. Claim

The neuroscience literature that made replay a consolidation mechanism also
established — often under-appreciated — that replay is SCHEDULED: it is
asymmetric around experience (stronger post-behavior than pre), it respects
temporal order (post-learning), and it is time-compressed and ripple-locked,
not a slow re-run of the episode. The lab's own re-derivation surface
(gated builds, daily digest, corpus-baseline rederive) is a mechanical twin of
this scheduling layer. This memo's thesis: the falsifiable content of the
replay analogy lives in the SCHEDULING axis (asymmetry, cadence, compression),
not the mapping axis (digest=replay), which memo #11 already claims. Step-2
adjudication found both scheduling hypotheses SUPPORTED on live artifacts.

## 2. Source pins (step-1 artifact: state/memo78-step1-2027-01-02.json)

- S1 Wilson & McNaughton 1994, Science 265:676-679, PMID 8036517 — co-firing
  during behavior is re-expressed more in SUBSEQUENT slow-wave sleep than
  preceding sleep; the effect decays gradually across the post-behavior sleep
  session. The post-experience asymmetry is the anchor fact.
- S2 Skaggs & McNaughton 1996, Science 271:1870-1873 — replayed sequences
  respect the ORDER of prior firing; the order relation is reliably stronger
  for sleep AFTER the behavioral session than before it.
- S3 Nadasdy, Hirase, Czurko, Csicsvari, Buzsaki 1999, J Neurosci
  19:9497-9507, PMID 10531452 — sharp-wave-ripple bursts replay wheel-running
  spike sequences at a FASTER timescale: replay is time-compressed, ripple-
  locked, not isochronous re-run.
- S4 Gupta, van der Meer, Touretzky, Redish 2010, Neuron ("Hippocampal Replay
  Is Not a Simple Function of Experience") — COUNTEREXAMPLE LINE: replay occurs
  during awake goal-tracking and can reflect task-relevant state beyond the
  just-run sequence; i.e. replay is scheduled endogenously, not merely driven
  by recent experience.

## 3. Mapping table (DRAFT; probes executed at step-2)

| # | Scheduling-axis structure | Lab structure | Hypothesis | Step-2 verdict |
|---|---|---|---|---|
| M1 | Post-experience asymmetry + within-session decay (S1) | Post-ingest builds shift derived counters far harder than flat builds (gated-build stack) | H78-1 | SUPPORTED |
| M2 | Cadence not gated on new experience (S4) | digest/build/deep cadence runs on flat days too | H78-2 | SUPPORTED |
| M3 | Time compression, ripple-locked (S3) | No lab analog claimed; compression axis parked (see sec-5) | — | NOT ADJUDICATED |

## 4. Pre-registered hypotheses and adjudications (step-2 artifact: state/memo78-step2-2027-01-02.json)

- H78-1 POST-INGEST ASYMMETRY (lab analog of S1/S2): re-derivation of derived
  surfaces changes MORE after a corpus-ingest build than after a flat build.
  Falsifier: no difference over the observation window.
  ADJUDICATION: SUPPORTED. build-history.jsonl n=398 builds / 397 transitions;
  post-ingest (n=11) mean 3.73 of 7 derived counters changed (mean rel delta
  0.0815) vs flat (n=386) 0.07 counters (rel delta 0.0191); diff 3.66,
  SE 0.34, t=10.67 — ~55x effect. CAVEAT: one post-ingest transition spans a
  3-day weekend gap (12-22 08:05 -> 12-25 04:32, changed=7 max outlier);
  direction unambiguous despite n_post=11.
- H78-2 PROACTIVE CADENCE (lab analog of S4): scheduled re-derivations run on
  cadence regardless of ingest state. Falsifier: instruments demonstrably skip
  or no-op when corpus is flat.
  ADJUDICATION: SUPPORTED. 386 flat transitions with builds still running;
  daily digest job streak 0 including flat days (01-01 n=209 flat, 01-02
  ingest). Cadence is not gated on new experience.
- H78-3 BARRENNES (per #76/#77 convention): mapped against memo #11
  (digest=replay, mapping axis) and memo #6 (consolidation economy).
  ADJUDICATION: NOT-BARREN on the dynamics axis. grep-verified: Skaggs=0,
  Nadasdy=0, time-compression=0 hits in proposals/; the lone 'asymmetric' hit
  (consolidation-analogy-2026-12-28.md:32) is recoverability-direction, not
  scheduling. The 21 'replay' hits are all mapping-axis (#11 lineage).

## 5. Overclaim guard (mandatory, per #77 precedent)

- MEMO #11 OVERLAP, stated honestly: memo #11 ('the map is a simulator')
  already claims the replay mapping (digest=replay, preplay=synthesis). This
  memo claims NO new mapping — only the SCHEDULING-ASYMMETRY and
  COMPRESSION axes, which grep confirms are unclaimed. The two memos are
  complementary: #11 says replay happens here; #78 says WHEN and HOW OFTEN.
- WEEKEND-GAP CAVEAT: the H78-1 effect rests on n=11 post-ingest transitions,
  one of which spans a 3-day gap. The ~55x effect size makes the direction
  robust, but the effect MAGNITUDE is not cleanly estimated. A future re-run
  after more ingest events should report the outlier-excluded value.
- COMPRESSION AXIS PARKED: S3 (ripple-locked time compression) has no lab
  analog yet claimed; it stays unpinned. Do not infer compression from the
  asymmetry result — they are distinct claims.
- MECHANISM vs OUTCOME (memo #77 frame): H78-1/H78-2 verify the lab's
  scheduling MECHANISM (counters shift after ingest; cadence never skips).
  The OUTCOME question — whether post-ingest re-derivation actually improves
  corpus truth (vs merely churning derived surfaces) — is NOT measured here.
  Same gate-stack asymmetry memo #77 catalogued; this memo inherits the
  caveat rather than resolving it.

## 6. Step-4 closeout (2027-01-02 09:4x CET)

- FINAL flip executed. H78-1/H78-2/H78-3 pinned in hook-verdicts.py (H78-3
  barrenness pinned per the #76/#77 convention that barrenness hooks are
  adjudicated and pinned too). Inventory regenerated, coverage rc0,
  anchor-check rc0, build rc0, series-index roster row appended, mirror
  synced + gh-api verified. Project CLOSED, DoD MET.

## Falsification hooks (pre-registered step-2; adjudicated step-2, pinned step-4)

- H78-1 post-ingest asymmetry: SUPPORTED, 3.73/7 vs 0.07 derived counters changed post-ingest vs flat, t=10.67 (step-2, §4) - pinned
- H78-2 proactive cadence: SUPPORTED, cadence never skips on flat corpus, 386 flat transitions (step-2, §4) - pinned
- H78-3 barrenness vs #11/#6: NOT-BARREN on dynamics axis, grep-verified unclaimed (step-2, §4) - pinned
