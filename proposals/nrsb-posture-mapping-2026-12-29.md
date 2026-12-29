# Memo #40 — nrsb-posture-mapping: the lab's SE incident corpus against the national risk picture (NRSB 2025 / Cybersäkerhetskollen 2025)

Date: 2026-12-29. Project: nrsb-posture-mapping (menu-c), FINAL. Step-1 source notes: state/nrsb-posture-source-notes.json. Step-2 crosstab: state/nrsb-crosstab.json.

## 1. Goal and definition of done

Goal: test whether the lab's window-scoped Swedish incident corpus (n=166, 51 SE-linked records, all 2026-12) maps onto the categories the Swedish national risk picture actually recognizes — NRSB 2025 (MSB2585) and Cybersäkerhetskollen 2025 (MSB MCF0101) — or whether the lab is measuring a class the state does not name. DoD: crosstab adjudicated, both draft hooks pinned, memo shipped, series-index addendum, mirror synced. MET this step.

## 2. Sources (5, all extracted verbatim; gaps G1+G2 RESOLVED)

- S1 NRSB 2025 (rib 31068): 26 särskilt allvarliga hot (Table 1 extracted verbatim: biologiska/natur/teknologiska/sociala/säkerhet/militära + kroniska risker); 4 samhällsnivå-sårbarheter incl. it-störningar and skador på kritisk infrastruktur.
- S2 MCF NRSB page: NRSB continues under Myndigheten för civilt försvar; feeds Anslag 2:4 Krisberedskap.
- S3 Cybersäkerhetskollen 2025 (rib 31260 / MCF0101): 4th round; ~300 orgs Info+It, ~60 Ot, ~220 Leveranskedja; cybersäkerhetslagen (2025:1506) in force 2026-01-15; MCF cyber work moves to NCSC 2026-07-01.
- S4 MSB Årsredovisning 2025 (rib 31275): real 2025 events (DDoS mot KI, utpressningsangrepp hrtjänsteleverantör, DDoS betaltjänster, skadegörelse mot KI, 2G/3G-nedsäggning); CSK aggregation gap — inget avtal tecknat, aggregerade brister ej redovisbara.
- S5 Utgångspunkter för totalförsvaret 2025–2030: joint FM+MSB threat picture; dimensionering = väpnat angrepp.

## 3. Findings

- **F1 — crosstab (51 SE recs x NRSB categories):** 48/51 keyword-mapped; cyberangrepp 44, it-störningar/leveranskedja 19, el 5, NO-MATCH 3. The 3 NO-MATCH were manually adjudicated: 2 are corpus vocab-drift artifacts (Osby 'intrang' typo; a duplicate), 1 is an advisory-not-event (CERT-SE holiday readiness). Strict falsification of H40-1 (majority NO-MATCH) NOT met even at the conservative keyword floor.
- **F2 — recurrence language at national scale:** CSK 2025 carries explicit recurrence findings — "återigen allvarliga brister", "inga märkbara resultatförbättringar sedan 2024", "utvecklingstakten noterbart lägre"; only 3 of 47 four-round orgs reach nivå 1, none nivå 2+. The lab's H33-1 recurrence pattern (memo#33) has a national-scale analogue: the state's own measurement instrument re-finds the same deficiencies round after round without closing them.
- **F3 — instrument-without-data at national scale:** the CSK aggregation gap (no agreement signed → aggregate deficiencies not reportable, Årsredovisning 2025) is the same pattern as memo#29's instrument-without-data finding, one layer up: the instrument exists, the legal basis to aggregate it does not.
- **F4 — window effect confirmed:** Miljödata and SportAdmin (CSK 2025's names for 2025's omfattande cyberincidenter) have ZERO hits in the corpus — absence is a window effect (corpus is all 2026-12), not a coverage failure; same class as the xz-backdoor thread (historic refs live in memos, never appended).
- **F5 — supplier share reconciliation:** keyword floor 37% vs memo#21's adjudicated ~40% — consistent within adjudication slack; no contradiction between independent methods.

## 4. Lab ties

memo#21 (swedish-ci-posture: supplier-mediated ~40% SE class) ↔ NRSB it-störningar/leveranskedja category; memo#33 H33-1 (recurrence) ↔ CSK recurrence language; memo#29 (instrument-without-data) ↔ CSK aggregation gap. The corpus and the national picture measure the same object at different scales — this memo is the first direct cross-check.

## 5. Falsification hooks

- **H40-1 (category coverage):** a future corpus growth batch where >50% of NEW SE-linked records are NO-MATCH against the NRSB-recognized categories falsifies the claim that the lab's SE event classes fall within national risk categories — the corpus would be measuring a class the state does not name; re-derive the memo#21 class taxonomy before using it for posture claims. Current evidence: strict falsification not met even at keyword floor (3/51 NO-MATCH, all adjudicated non-events or drift artifacts). Re-test on every growth batch >=5 new SE recs.
- **H40-2 (recurrence persistence):** Cybersäkerhetskollen 2026 (expected next round; MCF cyber work moves to NCSC 2026-07-01, so instrument ownership may change) reports the recurrence language DROPPED — i.e. measurable improvement closes the deficiencies — falsifies the H33-1-at-national-scale claim and demands re-examination of whether lab-side recurrence findings are an artifact of window-scoped measurement rather than a real pattern. Current evidence: 2025 round explicit ("återigen allvarliga brister", no märkbara resultatförbättringar sedan 2024). Event-driven at the 2026 round, indefinite window.

## 6. Honesty notes

- The keyword classifier is a conservative floor: 12 records classified NO-MATCH by keyword but manually read as cyber-class are not counted as matches; H40-1's support claim is therefore stated at the floor, which is the stronger claim.
- n=51 SE-linked records is one month of a window-scoped corpus; F4 means this memo cannot speak to 2025 events at all.
- NRSB's threat list is biennial and agency-submission-based; the mapping is category-level, not event-level.
