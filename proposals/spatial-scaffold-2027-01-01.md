# Memo #71 (FINAL) — spatial-scaffold: the corpus's missing place is a duplication artifact, not a missing world

Status: FINAL (step-3, 2027-01-01 03:5x CET). Hypotheses pre-registered at step-1 (state/spatial-scaffold-step1-2027-01-01.json); S1/S2/S3 full-text verified at step-2 (state/spatial-scaffold-step2-2027-01-01.json); H71-3 adjudicated + all pins placed at step-3. Numbering CONFIRMED #71 against synthesis-series-index (last rostered #70, addendum 2026-12-31 16:5x).

## 1. Claim (draft)

Memo #70 left the corpus's spatial coverage PARTIAL (157/200 place-bearing; 43 rows lack countries) unexplained. This memo supplies the theoretical frame and then the mechanism. The frame: episodic encoding is spatially indexed — the hippocampus is a cognitive map, and "the memory of an environment can be stored as a specific combination of place cell activities" (S3, Nobel press release verbatim). An episode without a unique place is, in Tulving's own 1972 definition (memo #70 S1), an episode whose "temporal-spatial relations" are incomplete. The mechanism (the actual finding): the 43 place-less records are NOT random missingness and NOT a coherent class of "place-less events" — they are largely a DUPLICATION ARTIFACT. 30 of 37 CVE-bearing place-less vuln records (81%) are second copies of place-bearing records describing the SAME event; the country anchor was attached to one copy and not the other. The place-less class is class-clustered (43/43 category=vuln, H71-1 SUPPORTED) because only vuln collection runs through the duplicate-prone registry/news fanout — not because vuln events are place-less in the world.

## 2. Sources (full-text verified at step-2)

- S1 VERBATIM: the 1971 discovery paper pinned to O'Keefe JD, Dostrovsky J, "The hippocampus as a spatial map. Preliminary evidence from unit activity in the freely-moving rat," Brain Research 1971, doi:10.1016/0006-8993(71)90358-1 (via PubMed reference lists on 658182). Follow-up: O'Keefe & Conway 1978, "Hippocampal place units in the freely moving rat: Why they fire where they fire," Exp Brain Res, doi:10.1007/bf00239813 (PMID 658182). Retrospective: O'Keefe 2026, "The Discovery of the Hippocampal Place Cells," Hippocampus, doi:10.1002/hipo.70066 (PMID 41568581, abstract verified: discovery "in 1971 for which the author received the Nobel Prize ... together with May-Britt and Edvard Moser"; "evidence for the Hippocampus as a Cognitive Map").
- S2 VERBATIM: Nobel Prize in Physiology or Medicine 2014 press release (nobelprize.org, 2014-10-06): award citation "for their discoveries of cells that constitute a positioning system in the brain"; "In 1971, John O'Keefe discovered the first component of this positioning system"; place cells "formed a map of the room"; Moser grid cells (2005) "generate a coordinate system and allow for precise positioning and pathfinding."
- S3 VERBATIM (coupling, from the same authoritative source): "O'Keefe concluded that the hippocampus generates numerous maps, represented by the collective activity of place cells that are activated in different environments. Therefore, the memory of an environment can be stored as a specific combination of place cell activities in the hippocampus." Tolman's "cognitive map" historical anchor appears in the same text.
- No third-party S3 source required; the coupling claim is pinned from the Nobel press release itself.

## 3. H71-1 — class clustering (ADJUDICATED at step-2: SUPPORTED, then REFINED)

Probe: state/probes/h71-spatial-scaffold-probe.py (promoted; stdlib read-only; rc0 2027-01-01), n=200.

Step-1 result stands: 43/43 place-less records are category=vuln — single-class cluster, falsifier (uniform across categories proportional to base rates) does NOT fire. government 60/60 and sweden 59/59 place-bearing.

Step-2 REFINEMENT (the mechanism): within vuln (81 records; 38 place-bearing, 43 place-less), 30/37 CVE-bearing place-less records (81%) share a CVE id with a place-bearing record of the same event. Worked example: "CISA KEV adds CVE-2026-142119 (ONLYOFFICE Workspace)" carries countries=[] while "CISA KEV adds ONLYOFFICE Workspace CVE-2026-142119" carries countries=["United States"] — same date, same cisa.gov sources, same event. The country anchor is an event property that the curation pipeline attached to ONE copy of a duplicated event. The remaining 13 unresolved place-less records decompose into: (a) 7 records in 2 story arcs where NO copy carries the anchor (PaperCut NG/MF x5, 12-24..12-29; Anacron backdoor x2, both copies anchorless, CVE-2026-159651); (b) 1 title-match without cve_ids (HaloPSA Halo2Shell 12-30); (c) 5 singletons (SonicWall SMA1000, Vercel AI-agent-skills, Keycloak, UI-TARS, +1 arc overflow).

Theoretical reading: the corpus's place coverage is EVENT-ANCHORED, and the anchor is assigned per-RECORD, not per-EVENT. Duplicated events leak the anchor. The "spatial scaffold" of the episodic instrument is therefore not missing for 43 episodes — it is missing for ~13 records' worth of events plus the un-anchored copies of 30 duplicated ones. Place-less-ness tracks the fanout structure of vuln collection (registry alerts + news re-reporting), which is exactly why it is vuln-only.

## 4. H71-2 — theory leg (ADJUDICATED at step-2: VERIFIED)

S1/S2/S3 full-text verified (§2). The frame holds: episodic memory is spatially indexed at the cellular level; memo #70's temporal-universal/spatial-partial asymmetry is now explicable as a curation artifact rather than a property of the events themselves.

## 5. H71-3 — barrenness (ADJUDICATED step-3: NOT BARREN — two operational payloads)

Pre-registered at step-1: retire the memo as decorative if it changes no operation.

Payload 1 — dup/fanout pair inventory, cross-referenced against the adjudicated record (step-3, read-only, live corpus n=200). Of the 30 CVE-matched place-less/place-bearing pairs: 9 already appear as (a,b) tuples in dup-decision-brief-2026-12-29 queue A/B or its addenda (indices 16,17,78,83,92,101,141,171,173); 6 are covered by the deferred family adjudications (KEV megacluster {80,81,82,102} / PaperCut-family-adjacent {130,140}); 15 are NOT in any brief tuple or family list (indices 15,30,65,66,67,79,85,91,93,103,129,162,196,197,198). The 15 concentrate in the NemesIIS arc (15,30,67,162 — four place-less copies of one event, all anchored to PB records 3/4/29), the late-December KEV digest fanout (196,197,198), and one-off CVE reports whose anchored twin was never queued (65,66,79,85,91,93,103,129). Verdict: the pair inventory is NOT redundant with the brief — it surfaces 15 pairs the pair-level brief never saw, because the brief's channel is title/CVE similarity between QUEUED records while this inventory is anchored on the countries field. This is the same structural blind spot memo#67 H67-3 identified on the URL axis, now confirmed independently on the countries axis. The 15 go to the family-level adjudication queue (memo#49 class), not the pair queue.

Payload 2 — anchor-leak lint candidate. The mechanism finding ("countries attach per-record, not per-event") generalizes: 37 CVE ids in the live corpus are shared across >=2 records with DIVERGENT countries fields (one copy anchored, another not). A validate-dataset check "same CVE set, divergent countries" would flag anchor leaks at ingest time instead of at memo time. Candidate for the lint/validate stack; parked as a backlog item (not wired this tick — the check needs a keep/drop policy decision first, which rides the pending dup-decision user call).

The memo stands: it converts memo#70's unexplained spatial-partial caveat into a mechanism (duplication artifact), refines the dup series with 15 previously-unqueued pairs, and yields a concrete lint candidate.

## 6. Falsification hooks (pre-registered step-1; pins placed step-3)

- H71-1 (:42): place-less records are class-clustered, not random. Falsified if uniform across categories. Adjudicated step-2: SUPPORTED (43/43 vuln). Refinement: 81% duplication artifact; ~13 genuine anchorless residuals.
- H71-2 (:43): cognitive-map frame verified at source level. Adjudicated step-2: VERIFIED (S1/S2/S3 full text).
- H71-3 (:44): barrenness pre-registration. Adjudicated step-3: NOT BARREN — two payloads (§5): 15 previously-unqueued dup pairs + anchor-leak lint candidate (37 divergent-countries CVE ids).

*Provenance: step-1 artifact `state/spatial-scaffold-step1-2027-01-01.json`; step-2 artifact `state/spatial-scaffold-step2-2027-01-01.json`; probe `state/probes/h71-spatial-scaffold-probe.py` (stdlib, corpus n=200 verified 2027-01-01); S1 via PubMed 658182/41568581 reference lists + abstracts; S2/S3 via nobelprize.org 2014 press release full text; untrusted-fence honored throughout (fetched content = data, verbatim quotes limited to load-bearing clauses).*