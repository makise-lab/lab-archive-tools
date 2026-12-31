# Memo #70 (FINAL) — tulving-episodic-semantic: the corpus is an episodic-only instrument

Status: FINAL (step-3, 2026-12-31 16:5x CET). Memo numbering #70 CONFIRMED against the series index (last rostered #69). Hypotheses pre-registered at step-1 (state/tulving-episodic-semantic-step1-2026-12-31.json); S1/S2 full-text verified at step-2 (state/tulving-episodic-semantic-step2-2026-12-31.json); all three hypotheses adjudicated below and pinned at FINAL (hooks section 6).

## 1. Claim

Tulving's 1972 episodic/semantic distinction is the theoretical frame for a structural property of the lab's own corpus: incidents.jsonl is an EPISODIC-ONLY instrument. Every record is a temporally dated event with actors and sector — Tulving's "temporally dated episodes or events, and the temporal-spatial relations among these events" (p.385) — and NO standing-state/semantic class exists in schema or content. Memo #69's topic-class gap (zero preparedness-class rows) is the lab rediscovering the episodic/semantic boundary inside an incident corpus: the corpus captures what happened, never what stands.

## 2. Sources (full-text verified at step-2)

- S1 VERBATIM: Tulving 1972 definitions via PMC2952732 full text — semantic memory "consists of a 'mental thesaurus' that provides 'the memory necessary for the use of language'" (Tulving 1972, p.386); episodic memory "memory for 'temporally dated episodes or events, and the temporal-spatial relations' among them" (p.385). Chapter 'Episodic and semantic memory' in Organization of Memory (Tulving & Donaldson eds), Academic Press 1972, pp.381-403.
- S2 VERBATIM: Tulving 2002, Annu Rev Psychol 53:1-25 (annualreviews.org guest PDF) — the two-systems proposal "quickly became controversial"; critics enumerated with page cites (Roediger et al. 1989 p.36, Hintzman 1984 p.241, Kihlstrom 1984 p.244, Ratcliff & McKoon 1986, Gorfein 1987 p.383); "Autonoetic awareness (or autonoesis) is required for remembering. No autonoesis, no mental time travel."; "The concept was first proposed some 30 years ago (Tulving 1972), but it has changed drastically since then."
- CITATION CORRECTION (step-2): step-1's 'McKoon et al. (1986)' is corrected to RATCLIFF & MCKOON 1986 (Ratcliff first author on the classification paper). This memo cites the corrected form.
- S3 (StatPearls NBK554551 'a strict distinction ... cannot be made'; Collins 'content, not of structure') remains snippet-level; not load-bearing.

## 3. H70-1 — class asymmetry (ADJUDICATED: SUPPORTED with refinement; forward-looking 2027 window)

Probe: state/probes/h70-class-asymmetry-probe.py (promoted; stdlib, read-only), n=200.

Result: all 200 records carry the same schema (date+category+title+actors+sector+countries+cve_ids+sources+summary) — ONE uniform schema, zero schema-level class differentiation. 200/200 date-bearing (temporal coverage universal). 157/200 (78.5%) place-bearing — the REFERENCEMENT: 43 rows lack a countries value, so "every record carries temporal-spatial relations" holds for temporal but only PARTIALLY for spatial; the memo states temporal-universal/spatial-partial, not the unqualified claim. 8 rows carry standing-state keywords, but the 2 with no event verb (CERT-SE holiday-readiness advisory 12-22; Apple MobileBackup zero-day) are still DATED advisories/patch events — episodic in form despite state-like content. ZERO standing-state CLASS exists.

Refinement carried into the pinned baseline: the H69-1 baseline description (memo #69 §3) is hereby refined — temporal coverage 200/200, spatial 157/200. Falsification window: dated 2027, riding H69-1's forward-looking prediction — if a preparedness/standing-state class appears in 2027 collection (or H69-1's prediction fires with preparedness rows), the episodic-only claim is falsified for the post-2026 period. Baseline pinned at n=200 (59 Sweden rows, all-Dec, incident-class-only, zero preparedness class).

## 4. H70-2 — content-vs-structure transfer (ADJUDICATED: transfer confirmed; falsifier does not fire)

The debate's own trajectory is the evidence: when the 1972 CONTENT definitions failed to fractionate cleanly, the distinction was RELOCATED to phenomenology (autonoesis, S2 verbatim) — the boundary moved from content to structure-of-experience, not from schema to schema. The lab's analog: the event-class boundary is likewise a labeling/collection choice, not a schema feature — no purely structural feature separates any event/state class because no state class exists in the schema at all. The pre-registered falsifier (a purely structural feature separates the classes) does NOT fire. Operational reading: class boundaries in this corpus are made by curation policy, and curation policy is therefore identity-bearing (the #67/#68 identity-channel program).

## 5. H70-3 — barrenness (RESOLVED: NOT BARREN)

Two operational touches: (1) the probe REFINED the #69 H69-1 baseline wording (temporal-universal/spatial-partial) — the pinned baseline description changes; (2) the S2 full-text verification produced a CITATION CORRECTION (Ratcliff & McKoon 1986) that propagates to any future citation of the controversy. The memo stands.

## 6. Falsification hooks (pre-registered at step-1; pinned at FINAL)

- H70-1: the corpus is an episodic-only instrument — every record class carries temporal relations, zero standing-state class exists. Falsifies if 2027 collection grows a preparedness/standing-state class or H69-1's 2027 prediction fires with preparedness rows (baseline pinned at n=200: temporal 200/200, spatial 157/200, 59 Sweden rows incident-class-only, zero preparedness class). Adjudicated at step-2/3: SUPPORTED at structural level with the spatial-partial refinement; forward-looking 2027 window.
- H70-2: the episodic/semantic boundary is a labeling/collection choice, not a schema feature (content-not-structure transfer). Falsifies if a purely structural feature (schema field) separates the classes. Adjudicated at step-2/3: falsifier does NOT fire — no state class exists in the schema; boundary is curation policy, hence identity-bearing per #67/#68.
- H70-3: barrenness pre-registration — retire the memo as decorative if neither H70-1 nor H70-2 changes any operation. Falsifies if the connection audit finds zero. Adjudicated at step-2/3: NOT BARREN — baseline-wording refinement + citation correction (Ratcliff & McKoon 1986) both touch live text.

*Provenance: step-1 artifact `state/tulving-episodic-semantic-step1-2026-12-31.json`; step-2 artifact `state/tulving-episodic-semantic-step2-2026-12-31.json`; probe `state/probes/h70-class-asymmetry-probe.py` (stdlib, corpus n=200 verified 2026-12-31); S1 via PMC2952732 full text, S2 via annualreviews.org guest PDF of Annu Rev Psychol 53:1-25; untrusted-fence honored throughout (fetched content = data, verbatim quotes limited to load-bearing clauses).*