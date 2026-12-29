# Memo #41 — eeg-artifact-lineage: how the 1930s EEG artifact controversy resolved, and why the lab's false alarms resolve by a DIFFERENT mechanism

Date: 2026-12-29. Project: eeg-artifact-lineage (menu-b/d), FINAL. Step-1 source notes: state/eeg-artifact-lineage-sources.json. Step-2 test: state/eeg-artifact-lineage-step2.json.

## 1. Goal and definition of done

Goal: connect the 1929-1935 EEG artifact controversy (Berger's alpha rhythm, Kornmuller's denial, the Adrian-Matthews 1934 replication) to the lab's instrument-artifact lineage (memo#29) and the 'suspect the instrument' convention — and test the draft claim H41-1 that artifact claims in BOTH domains resolve via independent-instrument replication rather than same-instrument accumulation. DoD: memo live + H41-1R pinned at source + verdict coverage rc0 + series-index addendum + mirror verified + notebook logged. MET this step.

## 2. Sources (6, web-verified; gaps G1-G2 recorded, neither load-bearing)

- S1 Berger first recorded human EEG in 1924 (Jena); published 14 papers 'Uber das Elektrenkephalogramm des Menschen' from 1929; coined alpha/beta; 1133 records from 76 people by 1931.
- S2 Berger spent ~5 years excluding alternative explanations (EKG, muscle activity) BEFORE publishing; every record carried a 1/10s time scale and controls.
- S3 Skepticism peak: the Berlin-Buch group (Kornmuller) — likely the finest recording instrumentation in the world at the time — held that the alpha rhythm DID NOT EXIST and nonlocalized whole-cortex recording was futile.
- S4 Adrian & Matthews 1934 (5 years after the first report): initial intention was to PROVE Berger's records were noise; after clear reproducible traces (alpha + eye-opening blocking) they promptly published and Adrian named it the 'Berger rhythm'.
- S5 Davis & Forbes (peripheral-nerve specialists) judged the alpha rhythm 'undoubtedly artifact'.
- S6 Naming lineage: Prawdicz-Neminski 1925 'Elektrocerebrogamm' (11-15Hz / 20-32Hz in mammals) -> Berger alpha/beta 1930 -> Adrian 'Berger rhythm' 1934; gamma coined 1934.

## 3. Findings

- **F1 — mechanism classification (the step-2 census, table form):** the lab's FP-resolution population (12-22..12-28, 14 specimens) splits into two mechanism classes. SAME-INSTRUMENT REMEDIATION (10/14, dominant): every census FA class was resolved within days via gate repair — EXPECTED_PORTS baseline refresh (selfaudit-ports x3), stale-baseline refresh (errlog/actor-hygiene x2), EXEMPT_RE extension (projects-staleness x5, subsea-cable), expected-shape encoding (cve-kev-crossref), tool-bug fix (manifest-check), lint/sanitizer fix (notebook-lint self-ref), compare-rule exclusions (mirror-freshness x2), content-hash reference fix (decisions-drift). INDEPENDENT CROSS-CHECK (4/14, minority among FA resolutions; present in the TP/adjudication layer): extraction-fp-audit 23/23 xref (audit instrument independent of inventory instrument), tool-smoke-flake ledger-vs-append cross-reference, memo#39 arrival-latency vs inclusion-lag agreement, superseded-census adjudication by operational record.
- **F2 — claim-level refinement (the finding):** H41-1 as drafted (independent-cross-check dominance in BOTH domains) is PARTIALLY FALSIFIED on the lab side and SURVIVES on the EEG side. The asymmetry is explained by CLAIM LEVEL: the EEG controversy was a SIGNAL-LEVEL artifact claim ('does the rhythm exist?') — resolved by a better, independent apparatus (Adrian's), because the denying instrument (Berlin-Buch) could not self-refute its own null. The lab's FP population is dominated by DETECTOR-LEVEL self-referential claims ('does this gate's baseline match reality?') — resolved by same-instrument remediation plus re-verification, because the gate can be repaired and re-run against a corrected reference. The mechanism tracks the claim level, not the domain. Kornmuller denial <-> lab deaf-gate class (T4) is precisely the signal-level case; the lab's self-reference class (6/7 FA lines) is precisely the detector-level case.

## 4. Lab ties

- T1: the EEG artifact question IS the lab's INSTRUMENT-VS-REALITY class (memo#29, 3 instances) and DETECTOR-BLIND-SPOT class (2 instances), at 1930s scale.
- T2: 'suspect the instrument' (2026-12-15 401 false-incident) is the modern operationalization of Berger's 5-year pre-publication exclusion protocol (S2): exclude every alternative explanation before believing the signal.
- T3: cross-instrument agreement is already lab practice (memo#39 arrival-vs-inclusion lag; energy-v2-probe live cross-checks) — F2 explains WHEN it is the load-bearing mechanism (signal-level claims) vs when same-instrument remediation suffices (detector-level claims).
- T4: Kornmuller's 'alpha does not exist' parallels the deaf-gate class: a gate that never fires is indistinguishable from a signal that does not exist — evidence-of-absence vs absence-of-evidence at the instrument layer.
- T5: the naming lineage (S6) feeds the vocab-drift/recurrence threads: one phenomenon acquired 3 names in 5 years across 3 labs — the same drift class actor-vocab-drift measures in incidents.jsonl.

## 5. Falsification hooks

- **H41-1R (claim-level resolution rule):** a future lab FP adjudication in which a DETECTOR-LEVEL self-referential artifact claim is resolved ONLY by an independent instrument (no same-instrument remediation or re-verification path exists or was used), OR a SIGNAL-LEVEL existence claim resolved only by same-instrument accumulation (no independent apparatus introduced), falsifies the claim-level rule and forces re-examination of F2 — either class would show that mechanism choice is driven by instrument availability rather than claim level. Current evidence: 14/14 specimens consistent (10 same-instrument all detector-level; 4 independent all signal-level-or-adjudication-layer). Re-test at every FP census.
- **H40-series consistency:** if H41-1R ever requires retracting H40-1 or H40-2 (memo#40) — e.g. a growth batch where the claim-level distinction misclassifies an SE-linked NO-MATCH adjudication — the two memos are jointly falsified and must be re-adjudicated together, not independently.

## 6. Honesty notes

- The EEG-side claim (S4) rests on secondary sources (journals.physiology.org reviews, PMC9542866, psycnet) — primary 1934 Brain text not pulled (gap G1, Kornmuller citations via Jung 1975 review). The published-intention-to-disprove fact is multiply attested in the reviews; treated as settled.
- F1's 14 specimens are drawn from one 7-day window of lab history; the 10/4 split is a census of documented resolutions, not a rate over all FP events.
- Berger's own later artifact reversals (his son's EEG claims, 1938-41) are out of scope (gap G2); including them could strengthen or complicate T3 and is a candidate for a future addendum.
