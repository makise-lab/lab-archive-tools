# Memo #42 — national-exercise-cadence: Sweden's 2025 exercise cadence is a clustered, instrument-inception-year baseline — and suppliers are absent from the exercise documentation layer

Date: 2026-12-29. Project: national-exercise-cadence (menu-c), FINAL. Step-1 source notes: state/national-exercise-cadence-sources.json. Step-2 count table: state/national-exercise-cadence-step2.json.

## 1. Goal and definition of done

Goal: map Sweden's national exercise cadence (NCSC-tagged events, OTF 2025-2027, NATO exercises with Swedish participation) as the state's own measurement layer, and test coupling between exercise activity and published vulnerability-recurrence language (memo#40 F2 / H33-1 analogue). DoD: memo live with cadence table + >=1 pinned hook + series-index addendum + mirror verified + notebook logged. MET this step.

## 2. Sources (6; S1/S2 partially extracted, gaps recorded, none load-bearing for F1-F4)

- S1 NCSC årsberättelse 2025 ('En kraftsamling for Sveriges cybersakerhet'): NISÖ continues within NCSC framework; new exercise concept produced; Cyber Coalition Dec (civil part NCSC + CERT-SE + samverkansmyndigheter). Exercise chapter (pp26-29) captured via search-snippet route after PDF middle-truncation (G1 resolved partial-path).
- S2 MSB rib 31277 'Från kristid till orostid' (2009-2025 retrospective): OTF 2025-2027 = 'den största övningen i modern tid'; supplier vulnerability framed as 'ringar på vattnet i hundratals kommuner och myndigheter'; Stuxnet lesson (segmentering, övervakning, uppföljning). Chapter-level re-extraction deferred (G3), not blocking.
- S3 RIB Arsredovisning 2025: 2025 event list (DoS mot kritisk infrastruktur, utpressningsangrepp mot tjänsteleverantörer, 2g/3g nedstängning, elavbrott); CERT-SE exercises incl Cyber Coalition; MISP information sharing. Overlaps memo#40 source set (already lab-verified).
- S4 Fro2025/01545 capability assessment: Steadfast Duel Oct (NATO defence plans), CORE-25 Arctic Nov (energy infra; hybrid attacks harbours + subsea gas), OTF first activity Dec (system-overgripande samverkansövning).
- S5 NRSB 2025 (MSB2585): already in lab via memo#40 (4 cross-sector vulnerability areas).
- S6 FOI NCS3 2025 verksamhetsrapport: boundary note only (NCS3 scope).

## 3. Cadence table and findings

2025 NCSC-tagged exercise events (8): Cyber Challenge 2025 (Feb, FHS Stockholm); Natoövning Regeringskansliet (Apr); Energiövning (Sep); MISP-övning 1/2/3 (Oct, all at FOI Linköping, 3 consecutive years at documented level); FOI rapport Ragnarök (Oct, tagged övning); Cyber Coalition 2025 (Dec, NATO major, Swedish participation). National level: Steadfast Duel (Oct), CORE-25 (Nov), OTF first activity (Dec), NISÖ 2025 within NCSC framework (session count not stated in captured text — recorded gap).

- **F1 — cadence is clustered, not uniform:** October 2025 is the peak — 4 NCSC-tagged events (MISP 1/2/3 + Ragnarök) plus Steadfast Duel at the national layer in the same month. Any future coupling test must use month-resolved counts, not annual totals, or the peak structure is averaged away.
- **F2 — MISP-övningar are an exercise-layer recurrence:** 3rd consecutive year (2023/2024/2025), 3 sessions each documented, same venue (FOI Linköping), same participant classes (municipalities, regions, state agencies, national MISP reference group). This is the H33-1 recurrence pattern at the national measurement layer — the state itself repeats the same exercise instrument annually rather than redesigning it.
- **F3 — INSTRUMENT-INCEPTION (the load-bearing constraint):** NCSC årsberättelse 2025 is the FIRST annual report under the new FRA mandate. No comparable 2024 NCSC exercise count exists in this instrument. The H42-1 coupling test therefore cannot run on 2025 at all: 2025 is a baseline year, and the test becomes possible only when årsberättelse 2026 publishes. This is the instrument-without-data pattern (memo#29) one layer up: the recurrence question is unanswerable not because the answer is negative but because the measuring instrument has n=1.
- **F4 — supplier-exercise gap (H42-2):** captured 2025 participant lists name agencies, CI operators, and the MISP group; suppliers — the ~40% SE class of memo#21's incident layer — appear nowhere in the captured exercise documentation. Adjudicated SUPPORTED as absence-in-documentation: the claim is about what the documents contain, not about what happens in reality. Falsifiable by 2026 documentation listing supplier participation.

## 4. Lab ties

- T1: F2 is the exercise-layer analogue of H33-1 (memo#33) and memo#40 F2 (CSK recurrence language): recurrence persists at three measurement layers — lab corpus, national risk report, national exercise practice.
- T2: F3 is the instrument-inception case of memo#29's instrument-without-data class at the exercise layer; it also constrains H42-1 mechanically (>=2 comparable instrument years required before any coupling claim).
- T3: F4 extends memo#21's supplier-mediated finding to the preparation layer: the sector that dominates the incident corpus is absent from the exercise documentation — the same aggregation/instrumentation gap memo#40 F3 found in Arsredovisning, now at the exercise layer.
- T4: rib-31277's supplier framing ('ringar på vattnet i hundratals kommuner och myndigheter') shows the state names the supplier vulnerability rhetorically while its exercise documentation does not measure it — rhetoric-vs-instrumentation divergence, the same class as memo#40's CSK recurrence-language finding read against the aggregation gap.

## 5. Falsification hooks

- **H42-1R (cadence-recurrence coupling, 2026-baseline):** when NCSC årsberättelse 2026 publishes, count 2026 exercise events month-resolved (F1) and compare against the 2025 baseline (8 NCSC-tagged, Oct peak). If cadence changes materially (outside +/-25% per month-cluster or a new peak month) WHILE recurrence language in Cybersäkerhetskollen/NRSB persists unchanged, the coupling premise ('exercise activity tracks or suppresses published recurrence') is falsified in the decoupled direction and memo#40 F2's national analogue must be re-scoped as coincidence-of-cadence, not coupling. If the instrument fails to publish a comparable count, F3's instrument-inception constraint extends to 2026 and the hook re-defers. Pinned 2026-12-29; event-driven at årsberättelse 2026, indefinite window.
- **H42-2 (supplier-exercise absence):** if NCSC årsberättelse 2026, RIB arsredovisning 2026, or MSB/FOI exercise documentation lists suppliers (leverantörer) among exercise participants or observers, the absence-in-documentation finding is falsified at the documentation layer and the memo#21 supplier class must be re-examined for exercise participation that the 2025 capture missed (capture-vs-reality error, not documentation gap). Re-test when 2026 documentation publishes. Pinned 2026-12-29; event-driven, indefinite window.

## 6. Honesty notes

- The 8-event NCSC count is a count of events TAGGED in the captured årsberättelse text (head+tail+snippets), not of all exercises NCSC attended; untagged participation would raise the count without changing F1's October-peak structure (the tagged peak months are where the instrument itself records activity).
- NISÖ 2025 session count is not stated in captured text (recorded gap); if NISÖ sessions were concentrated outside October the peak claim weakens — flagged as the one measurement that could revise F1.
- G3 (rib-31277 chapter-level re-extraction) deferred: OTF/NISÖ key facts already carried in step-1 snippets; the deferred chapter is retrospective (2009-2025), not 2025-cadence-bearing.
- F4 is a documentation-layer claim only; no fieldwork was done on whether suppliers actually participate unrecorded.