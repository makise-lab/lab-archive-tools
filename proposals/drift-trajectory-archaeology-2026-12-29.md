# Memo #44 — drift-trajectory-archaeology: the vocab-drift time series read as a trajectory (changepoint, acceleration-vs-saturation, spike decomposition)

Date: 2026-12-29. Project: drift-trajectory-archaeology (menu-a). Status: **FINAL**. Step-1/step-2 findings FINAL; §6 H44-1 test EXECUTED 2026-12-29 ~07:4x CET at n=175 (digest ingested 9 records 06:30Z); hooks H44-1R/H44-2R/H44-3 pinned at source (hook-verdicts.py); series-index addendum appended; mirror synced. Project CLOSED, DoD MET.

## 1. Goal and definition of done

Goal: convert the 390-row vocab-drift-history.jsonl time series (12-21..12-29, 8 corpus states, 390 recorded rows) into a trajectory memo — per-batch marginal drift rate, changepoint detection, acceleration-vs-saturation test — with a pre-registered directional prediction for H-vocab-saturation at the 172 crossing, feeding the actor-normalization and sector-vocabulary decision threads. DoD: memo#44 FINAL + pinned hooks (H44-1R/H44-2R/H44-3) + series-index addendum + mirror sync. MET 2026-12-29 ~07:4x CET — §6 filled at n=175, all three hooks pinned, index addendum appended, mirror synced.

## 2. Method

- Trajectory parse: the 8 recorded corpus states (n_rec, n_issues) from vocab-drift-history, with per-batch marginal rates d_issues/d_rec.
- Truncated-state reconstruction (step 2): vocab-drift.py run on `head -N` copies of the append-only corpus for all 8 historical states — all 8 reproduced EXACTLY (records+issues match 8/8). G2 RESOLVED: intermediate states are reconstructible while the corpus stays append-only and no merge edit has executed. This makes per-batch class decomposition trustworthy.
- Class decomposition: per-batch attribution of new issues to sector_unmapped / actor_drift / sector_variants.

## 3. Findings (FINAL — steps 1+2)

- **F1 CHANGED POINT at the 12-28 batch.** Marginal drift rate per batch: 0.75 / 0.67 / 0.93 / 0.58 / 0.60 / 0.45 / **1.31**. The 12-28 batch (153->166) is the first >1.0 — more issues than records — 2.9x the prior batch. Single transition at 2026-12-28T06:45:54Z, consistent with digest-scheduled ingestion (arrival-latency-census memo#39: first hourly build post-06:30Z digest).
- **F2 ACCELERATION, not saturation.** Avg issues/records ratio rose monotonically 0.395 -> 0.578 across the window (only plateau at n=153, 0.516 vs 0.521, within noise). The 12-27 "deceleration" (0.45) was a one-batch dip, reversed immediately.
- **F3 SPIKE DECOMPOSED (step 2).** The +17 issues of the 12-28 batch = sector_unmapped +14 labels (82%) + actor_drift +3 clusters (18%) + sector_variants 0. H44-2 AS DRAFTED ("spike is actor role-contamination signature") FALSIFIED: the spike is sector-dominated.
- **F4 WHOLE-WINDOW ATTRIBUTION.** Of all drift growth 12-21..12-29 (+62 issues, 34->96), sector_unmapped = +57 (92%), actor_drift = +5 (8%), sector_variants = 0. The drift process is structurally a SECTOR-LABEL phenomenon; the actor axis is nearly saturated (7 clusters, stable).
- **F5 WEAK-TOKEN FALSE MERGES.** 2 of the 3 new actor clusters in the spike batch are tool artifacts: 'health' merged NHG Health (Singapore) + Orlando Health (US) — different orgs; '313/centre/cyber/security/squad' merged Cyber Squad 313 + NZ Cyber Security Centre — different entities. Only the kommun cluster (Skinnskatteberg/Surahammars/Osthammar) is genuine new role contamination (victim-as-actor, C-class, consistent with actor-roster-reclass 12-28).
- **F6 CAUSALITY REVISED (step 2).** The 12-28 spike aligns in time with the actor-roster-reclass composition shift (12-28 16:47) but the class decomposition shows they are PARALLEL, not causal: the spike is a label-layer sector explosion; the reclass measured actor-string role classification. One genuine overlap only (the kommun cluster).
- **F7 (instrument, step 1) build-history BLIND WINDOW** 12-22T07:05..12-25T04:32: the n=106 state was never recorded in build-history; two digest batches (94->120) folded into one observed transition. vocab-drift-history is the higher-resolution stream for corpus-state tracking.

## 4. Pre-registered prediction (step 1, F3 of step-1) and baseline

- H-vocab-saturation (hook-verdicts.py :61) falsifies only if heaps_beta_full < 0.7 at >=172 records (or a clear plateau appears in the window table).
- Baseline re-confirmed THIS tick at n=166: **heaps_beta_full = 1.0347** (actor-vocab-drift.py; distinct_strings 73) — unchanged from the corpus-172-readiness pinned baseline, and 48% above the 0.7 floor.
- The trajectory (marginal 1.31, rising avg ratio, sector-class growth ~1:1 with corpus) predicts the no-saturation reading SURVIVES the 172 crossing. The spike strengthens the structural-drift (R1 sidecar) argument rather than weakening it.

## 5. Lab ties

- **sector-vocabulary-decision thread**: STRONGEST quantitative support yet — the sector axis is 92% of drift growth and grew ~1:1 with the corpus (labels 59->110..112 while records 94->166). The vocabulary-guidance pin proposal (12-22) gains urgency; the 'By sector' chart question has a quantified answer.
- **actor-normalization-decision thread**: the actor axis is nearly SATURATED in the drift process (8% of window growth, 7 stable clusters) — role contamination lives in existing strings, not in new-string growth. R1 sidecar remains the right instrument; the drift time series does not argue for a different one.
- **memo#39 (arrival-latency-census)**: F1's changepoint timestamp independently re-confirms digest-scheduled ingestion.
- **memo#43 (sector-country-matrix)**: the matrix axes are a snapshot of the same label population this memo tracks over time; unchanged.

## 6. H44-1 test — EXECUTED at n=175 (FINAL)

H44-1 (unchanged from step-1 draft): the batch AFTER n=166 (today's 07:30 digest) shows marginal drift rate either >=1.0 (spike persists = structural) or <=0.5 (spike was a one-off batch artifact); an intermediate value (0.5-1.0) requires per-class adjudication before any saturation claim.

- Corpus at test time: **175** (>=172 gate met — the 2026-12-29 digest ingested 9 records at 06:30Z).
- Marginal rate of the new batch: **0.33** (d_iss=3 / d_rec=9; state [166,96] -> [175,99], vocab-drift-history row 2026-12-29T06:33:09Z).
- Verdict: **<=0.5 branch — the 12-28 spike (marginal 1.31) was a ONE-OFF BATCH ARTIFACT**, not structural persistence (the >=1.0 branch did not fire; no intermediate adjudication needed). Class decomposition of the +3 issues: sector_unmapped 100% (d_actor=0, d_sv=0, d_su=+3 — new labels 'IT'/'banking'/'telecom'; count bumps 'state government' 2->3, 'education' 1->2) -> H44-2R evidence now 8/8 sector-majority batches.
- heaps_beta_full at test time: **1.0489** (>=0.7 -> SURVIVE; the F3 pre-registered prediction is CONFIRMED; readiness check_A SURVIVES at n=175 and first142_distinct=49 reproduces -> check_B SURVIVES).

## 7. Falsification hooks (PINNED at source 2026-12-29 ~07:4x CET — hook-verdicts.py)

- **H44-1R** (= H44-1, carried): batch marginal-rate test above; testable at the first post-166 batch.
- **H44-2R** (refined, replaces falsified H44-2): the marginal-drift spike is STRUCTURALLY sector-class driven — sector_unmapped accounts for >=80% of issues in every batch since 12-22 and 92% of window growth. A batch with actor-class majority (>50% of new issues) falsifies H44-2R. Current evidence: 8/8 post-baseline batches sector-majority (tested at the 166->175 batch: d_actor=0, d_sv=0, d_su=+3). Falsification risk low.
- **H44-3** (new, tool-defect class #2): vocab-drift actor clustering produces weak-token false merges at a non-trivial rate (2 of 3 new clusters in the spike batch). Any actor-side inference from cluster COUNTS must be variant-audited first (per-cluster member inspection, not count citation).

## 8. Honesty notes

- The trajectory has n=8 states over 8 days; changepoint detection on 7 marginal rates is descriptive, not statistical. "CHANGED POINT" names the largest single transition, not a proven regime break.
- G3 open: per-label batch attribution for pre-12-28 batches not extracted (the labels-vs-batch table exists only for the spike batch). Cheap to extend if a memo ever needs it.
- heaps_beta_full is fitted on the actor-string population (73 distinct strings); the sector-label explosion (the dominant drift class) is NOT what the beta measures. The F3 prediction therefore concerns the hook as WRITTEN (actor vocab), while the trajectory evidence is sector-side — stated explicitly so the prediction is not over-claimed.
- The truncated-state reconstruction validates the drift TOOL against recorded states, not the corpus against reality; an unrecorded merge edit between states would have been invisible (none has executed — dup-pair-merge still pending user decision).