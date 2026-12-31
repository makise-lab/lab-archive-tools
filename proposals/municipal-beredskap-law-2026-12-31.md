# Memo #69 (FINAL) — municipal-beredskap-law: Prop. 2026/27:5 enters force on the corpus year boundary

Status: FINAL (step-3, 2026-12-31 16:0x CET). Memo numbering #69 CONFIRMED against the series index (last rostered #68). Hypotheses pre-registered at step-1 (state/municipal-beredskap-law-step1-2026-12-31.json); F1/F2 full-text verified at step-2 (state/municipal-beredskap-law-step2-2026-12-31.json); all three hypotheses adjudicated below and pinned at FINAL (hooks section 6).

## 1. Claim

Sweden's new law on municipalities' and regions' basic preparedness — Prop. 2026/27:5, "Kommuners och regioners grundläggande beredskap inför kris och krig" — enters into force 2027-01-01, TOMORROW, exactly on the corpus's year boundary (inception 2026-12-08, window-scoped to 2026-12). The law creates a disclosure class (RSVA, beredskapsplaner, övningar) the lab's corpus has never seen; the memo documents the transition and converts the Swedish municipal collection-bias finding (F6) from a present-tense artifact claim into a forward-looking prediction with a pinned baseline.

## 2. Sources (full-text verified at step-2)

- F1 VERBATIM: FöU5 betänkande 2026-17 nov 2026 (Jörgen Berglund ordf) — phased entry "Huvuddelen av de nya lagreglerna föreslås träda i kraft den 1 januari 2027 och övriga delar den 2 januari 2027 respektive den 1 januari 2029." 5 förslagspunkter alla bifall; 4 särskilda yttranden (S/SD/V/C/MP); no motioner. NEW at verification: the amendment web also touches begravningslagen (1990:1144), osL (2009:400), hälso- och sjukvårdslagen (2017:30), kommunallagen (2017:725).
- F2 VERIFIED+QUANTIFIED: regeringen.se pressmeddelande 2026-12-21 (Tobias Karlström, minister för civilt försvar) — MCF får uppdrag att fördela medel; 2027: ca 2,7 mdr (varav ca 750 mdr SKR-MCF-överenskommelse); därefter ca 2 mdr/år 2027–28, ca 900 mdr/år från 2029; 2027–28 incluye offentlig måltidsverksamhet.
- F3–F5 remain snippet-level (MSB→MCF rename 2026-01-01; civilplikten fullaktivering jan 2026; livsmedelskedjan-lag 2026-07-01): none load-bearing for the core claim.

## 3. H69-1 — disclosure-volume prediction (ADJUDICATED: SURVIVES with structural-truncation caveat → forward-looking prediction with pinned baseline)

Probe: state/probes/h69-corpus-probe.py (promoted; keyword regex + country-label handling), n=200, read-only.

Result: corpus Sweden rows 59 (labels 'Sweden' 33 / 'SE' 21 / mixed 5 — the H64-1 normalization-axis split in live form). ALL 59 are December; the 24 municipal-governance hits are ALL security-incident class (intrusion/ransomware/supplier breach); ZERO preparedness-plan-class records (beredskapsplan/RSVA/övning). The pre-registered falsifier (zero records AND no forward signal) does NOT fire: a forward signal exists — 2026-12-23 "Civil defence minister urges companies to act against data intrusion" is the corpus's only preparedness-keyword hit, 9 days before law entry.

Caveat (the adjudication's core): the corpus window structurally predates the law (inception 12-08, law 01-01), so "bias becomes less of an artifact over time" is untestable INSIDE the corpus. What the probe establishes is the BASELINE: topic-class gap pinned at n=200 (59 Sweden rows, incident-class-only, zero preparedness class). H69-1 therefore stands as a 2027 prediction: if the law works as intended, preparedness-class Swedish municipal records should appear in 2027 collection and the incident-only composition should shift; the probe is the measuring instrument.

## 4. H69-2 — staged-entry mapping (DESCRIPTIVE, CONFIRMED)

The phased entry (2027-01-01 / 01-02 / 2029-01-01) is a real-world instance of the lab's own staged-adjudication pattern (R-phases, merge queue). As pre-registered: descriptive mapping only, no corpus test. The mapping is exact in structure — major rule first, residual parts deferred, deepest changes last — and is noted as an external validity point for the lab's own phase design, nothing more.

## 5. H69-3 — barrenness (RESOLVED: NOT BARREN)

Two live connections: (1) F6 collection-bias — the bias is a TOPIC-CLASS gap (the law creates a disclosure class the corpus has never seen), not merely source quality; this refines the label-reified-class-audit verdict (14/25 identity-fragile = sweden) with a mechanism. (2) The 'Sweden'/'SE' 33/21 split is another normalization-axis instance supporting H64-1 (dup classifications must carry normalization-axis metadata). Operational payload: the pinned baseline (§3) converts the bias finding into a measurable 2027 claim — the probe re-runs as the year-boundary instrument.

## 6. Falsification hooks (pre-registered at step-1; pinned at FINAL)

- H69-1: the law raises the volume/standardization of municipal preparedness disclosures, so the Swedish municipal collection bias becomes less of an artifact over time. Falsifies if 2027 collection shows no preparedness-class Swedish municipal records while incident-class volume stays flat (baseline pinned at n=200: 59 Sweden rows, zero preparedness class, one forward signal 12-23). Adjudicated at step-2/3: falsifier does NOT fire inside the window (structural truncation caveat); converted to forward-looking prediction with pinned baseline.
- H69-2: the phased entry is a real-world instance of staged adjudication — descriptive mapping only. No falsifier pre-registered (n/a). Confirmed at step-2: mapping exact in structure.
- H69-3: barrenness pre-registration — retire the memo as decorative if no clause connects to a live lab instrument. Falsifies if the connection audit finds zero. Adjudicated at step-2/3: NOT BARREN — topic-class-gap mechanism refines F6, normalization-axis split supports H64-1, and the pinned baseline makes the bias claim measurable in 2027.

*Provenance: step-1 artifact `state/municipal-beredskap-law-step1-2026-12-31.json`; step-2 artifact `state/municipal-beredskap-law-step2-2026-12-31.json`; probe `state/probes/h69-corpus-probe.py` (stdlib, corpus n=200 verified 2026-12-31); F1 via riksdagen.se he035 + FöU5 betänkande HTML, F2 via regeringen.se pressmeddelande 2026-12-21; untrusted-fence honored throughout (snippets = data, verbatim quotes limited to load-bearing clauses).*