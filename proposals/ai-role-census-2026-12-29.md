# Memo #45 — ai-role-census (2026-12-29)

Date: 2026-12-29. Project: ai-role-census (menu-a). Status: **FINAL**. Step-1 census + step-2 adjudications FINAL; hooks H45-1R/H45-2 pinned at source (hook-verdicts.py); series-index addendum appended; mirror synced. Project CLOSED, DoD MET.

## 1. Goal

Classify every AI-mentioning record in the live incidents corpus (n=175 at census time) by the role AI plays — ATTACK-TOOL / PRODUCT-TARGET / AGENT-ACTOR / DEFENDER / INCIDENTAL — track class onset and temporal trend, and feed the actor-normalization decision thread an AI-agent vocabulary class if confirmed. DoD: adjudicated class table + pinned hooks (draft→pin) + series-index addendum + mirror sync. MET 2026-12-29 ~08:2x CET.

## 2. Method

Regex sweep of all 175 records for AI tokens (explicit 'AI' tokens plus the ARTEX actor-name family); provisional 5-class table at step 1 (36 notebook-claimed mentions, counts dict 35 — see F5); step 2 adjudicated every INCIDENTAL-REVIEW record and the class-ambiguous idx168 with per-record rationale (state/ai-role-census-step2.json). The class boundary is an AGENCY CLAIM, not the presence of an AI token (F2).

## 3. Findings (FINAL)

- **F1 ONSET CORRECTION.** AGENT-ACTOR is NOT a final-48h onset — the step-1 NEW-CLASS-ONSET-48H claim is FALSIFIED as drafted. Earliest instance idx59, 2026-12-18 ('interior ministry ICT office hit by a malicious AI agent' — a sub-clause of a cluster record, not a dedicated record); first DEDICATED agent-campaign record is idx170, 2026-12-29 (CaravanCrawler, 37 systems/16h). Corrected claim: the class is present from day-8 of the window, sparse (2/175 = 1.1%), and the first dedicated record is recent.
- **F2 CLASS BOUNDARY (load-bearing).** AGENT-ACTOR requires an agency claim ('AI agent', agents as attacker); 'AI-assisted' = ATTACK-TOOL (idx168 Wyoming 'AI-assisted attackers' reclassified AGENT-ACTOR→ATTACK-TOOL at step 2; step-1 over-classified). The boundary is linguistic and testable on future batches — it is the operational content of H45-1R.
- **F3 TEMPORAL.** AI-mention rate W1(11-17)=15.5% → W2(18-24)=24.1% → W3(25-29)=23.7% (rise-then-plateau); ATTACK-TOOL share of AI mentions 55.6% → 47.4% → 88.9% (composition shift: early-window AI mentions include product-CVE/incidental items; the recent window is dominated by tool-mediated attacks).
- **F4 COMPLETENESS.** A broader regex rescan (incl. the 'artex' family) finds 37 records; idx3/idx15 match ONLY on ARTEX actor-name family association (no explicit AI token). Family-association extension 35→37 (20.0%→21.1%) is reported separately from the explicit-token census and NOT merged into the headline rate.
- **F5 TELEMETRY.** The step-1 notebook line claimed 36/175 while its own counts dict sums to 35 — one-off discrepancy logged in the notebook; the counts dict is treated as authoritative.

## 4. Final class table (explicit-token census, n=175)

| class | n | share of corpus |
|---|---|---|
| ATTACK-TOOL | 22 | 12.6% |
| PRODUCT-TARGET | 6 | 3.4% |
| AGENT-ACTOR | 2 | 1.1% |
| INCIDENTAL | 3 | 1.7% |
| DEFENDER | 2 | 1.1% |
| **total** | **35** | **20.0%** |

Step-2 adjudications (all recorded with rationale in state/ai-role-census-step2.json): idx59 INCIDENTAL-REVIEW→AGENT-ACTOR; idx172 INCIDENTAL-REVIEW→ATTACK-TOOL (dup-pair-consistent with idx161, merged-queue pair {161,172}); idx168 AGENT-ACTOR→ATTACK-TOOL (agency-claim boundary); idx5/61 INCIDENTAL confirmed; idx114 INCIDENTAL confirmed as a NEW subclass — TLD-driven false mention ('Enjo.ai' victim name).

## 5. Decision-thread relevance

Feeds actor-normalization-decision: the AGENT-ACTOR class is NOT carried by the 12-19 actor taxonomy; F2's agency-claim boundary is a candidate convention for the actors field (an 'AI-assisted X' string and an 'X AI agent' string denote different attack topologies); F3's composition shift means any future actor-normalization pass must distinguish tool-mediated from agentic attacks before counting actor classes. No corpus edit proposed here — classification lives in state/, the corpus is untouched (append-only preserved).

## 6. Falsification hooks (PINNED at source 2026-12-29 ~08:2x CET — hook-verdicts.py)

- **H45-1R** (refined from H45-1): the corpus actor-vocab keeps the assisted/tool vs agent/agency distinction (F2 boundary) stable across batches. FALSIFIES if any future batch merges the two wordings inside one actor string. Testable at every digest batch carrying an AI-bearing actor record; baseline: boundary held across all 3 weekly windows (0 merges observed at n=175).
- **H45-2** (as drafted, operationalized): AGENT-ACTOR dedicated-record frequency grows with corpus — baseline n=1 dedicated record (idx170) at n=175. Testable at the next digest batch (n>=176): a batch adding zero dedicated agent-campaign records while the AI-mention rate stays >=20% DEFERS the growth claim (small baseline, no falsification); a batch merging agent records into tool wording FALSIFIES via H45-1R instead.