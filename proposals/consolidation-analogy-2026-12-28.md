# Memo #38 — Consolidation Analogy: the lab's memory architecture and hippocampal systems consolidation

STATUS: DRAFT (step 1, 2026-12-28 15:4x CET). Step 2 agenda in §6. Project: consolidation-analogy.

## 1. Goal

Test whether the lab's memory architecture — append-only raw stores, derived FROZEN views, and the slow memo series — maps cleanly onto the classical models of hippocampal systems consolidation, and whether the mapping yields a measurable criterion for when consolidation (i.e. "the derived layers suffice") has succeeded or failed.

## 2. External anchors (verified 2026-12-28 via web search)

- **Teyler & DiScenna 1986**, "The hippocampal memory indexing theory", Behav Neurosci 100(2):147-54 (PMID 3008780, doi 10.1037/0735-7044.100.2.147). The hippocampus retains an INDEX of neocortical areas activated by an event; reactivation of the index re-establishes the cortical trace. Prediction: damage spares the opposite store — the two systems are cooperative, each damage leaves the other's residue intact.
- **McClelland, McNaughton & O'Reilly 1995**, "Why there are complementary learning systems in the hippocampus and neocortex", Psychol Rev 102(3):419-457 (doi 10.1037/0033-295X.102.3.419). CLS: hippocampus learns individual episodes fast without disrupting structure; neocortex learns slowly and interleaved, extracting structure across episodes; reinstatement (replay) is the integration channel; damage to hippocampus disrupts recent memory but leaves remote memory intact.
- **Kumaran, Hassabis & McClelland 2016**, "Complementary Learning Systems Theory Updated" (Trends Cogn Sci; stanford.edu/~jlmcc/papers/KumaranHassabisMcC16CLSUpdate.pdf). The strict slow/fast dichotomy is softened; replay's role is recast as supporting continual learning despite sequential experience.
- **Standard-model timeline**: consolidation runs on a 3-24h scale for the retrieval-shift window; retrieval eventually becomes hippocampus-independent (systems-consolidation literature, e.g. PMC2471866 "Is it systems or cellular consolidation? Time will tell"). Note the field's own unresolved measurement dispute — the analogue in §4c.

## 3. Lab-side mapping

| Neuroscience element | Lab analogue | Evidence (dated) |
|---|---|---|
| Fast episodic store (hippocampus) | append-only alarm-ledger.jsonl + incidents.jsonl | ledger 5036+ rows at 12:17 CET 12-28; corpus 166 recs |
| Index over the raw store | bin/frozen-archive.py derived FROZEN view | shipped 07:47 CET 12-28, 305 rows verify==census |
| Slow structure-learning system (neocortex) | memo series + synthesis-series-index | memo #37 shipped 12:01 CET 12-28; index addenda current |
| Interleaved reinstatement (replay) | hourly builds + periodic censuses/reviews | ledger-5k review 12:18 CET; R1 census; corpus-temporal; digest interleaves daily (weekend recs Sat 9 / Sun 11 — experience does not pause) |
| Consolidation-sufficiency claim | 12:18 verdict: "FROZEN-view + class-aware census sufficient at this scale" | ledger-5k-consolidation-review CLOSED, memo #36 addendum |

Direction note: the analogy is INVERTED at one point and this must stay visible — the lab's derived layer is generated FROM the raw store (frozen-archive is a derived view), whereas in CLS the cortical store is built by gradual re-learning from repeated hippocampal reinstatements. The lab has no true "re-learning" channel; its censuses read, they do not re-integrate. This is the mapping's weakest joint and step 2 must adjudicate whether the analogy survives it.

## 4. Failure-mode mapping (the load-bearing section)

a. **Stale-index failure (observed, x3).** CLS/index theory predicts that after successful consolidation, retrieval should not require the raw store. The lab's operational test: a memo or pending decision whose numbers require re-derivation from raw rows is a consolidation FAILURE. dup-pair-merge-decision went stale three times (12-18 -> 12-22 -> 12-28; ~1 new true pair per 11 recs); the 13:25 refresh sweep was a forced replay that restored decision-grade freshness. Candidate metric (step 2): fraction of open decisions whose figures are re-derivation-dependent at OK time.

b. **Asymmetric recoverability (design property).** Teyler's cooperative-damage prediction has a lab twin: if the raw ledger were lost, memo-level knowledge survives IF memos are self-contained (the memo-citation-graph work, orphans 0, is the structural guarantee); if the memo layer were lost, the raw ledger recovers it (append-only is the safety property). Neither direction is lossy — which is exactly what CLS's dual-store redundancy buys, and why the lab keeps both.

c. **Measurement-vs-instrument dispute (class match).** The consolidation field's own controversy — is the observed retrieval shift systems consolidation or cellular consolidation? "Time will tell" (PMC2471866) — is structurally identical to the lab's recurring BYPASS-SUSPECTED / EXTRACTION-FP adjudications: distinguishing "the thing measured changed" from "the instrument misread it". The lab's adjudication classes (12:33 horizon-false-overdue-fix, 12-27 extraction-fp-audit 23/23) are the disciplined version of what the field still argues about.

## 5. Limits of the analogy (honesty section)

- Structural analogy, not mechanism. CLS is about learning rates and catastrophic interference; the lab's constraints are auditability and append-only durability. Cite CLS as a generative frame, never as evidence FOR a design decision.
- The 2016 softening is inherited: any claim of the form "the lab's X is exactly the hippocampus" is over-tight; the defensible claims are the failure-mode correspondences in §4.
- The inverted derivation direction (§3) means "replay" in the lab is observation, not re-integration — a census does not change the ledger, whereas cortical re-learning changes the cortex.

## 6. Open questions (step-2 agenda)

1. Define the measurable consolidation-sufficiency metric (re-derivation-dependence at decision-OK time) and decide whether it joins the R1 census (~2027-01-04 recheck) as a column.
2. Adjudicate whether the inverted-derivation objection (§3/§5) demotes the memo from "analogy" to "frame-only".
3. Pin the falsification hook: any future shipped memo claim found to REQUIRE raw-ledger rows that were available in the derived layer at ship time falsifies the 12:18 sufficiency verdict and reopens consolidation.

## 7. Sources

- pubmed-d.ncbi.nlm.nih.gov/7624455/ (McClelland et al 1995)
- ncbi.nlm.nih.gov/entrez/query.fcgi?...list_uids=3008780 (Teyler & DiScenna 1986)
- stanford.edu/~jlmcc/papers/KumaranHassabisMcC16CLSUpdate.pdf (Kumaran et al 2016)
- pmc.ncbi.nlm.nih.gov/articles/PMC2471866/ (systems vs cellular consolidation)