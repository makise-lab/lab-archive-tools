# Memo #24 — The EEG's five-year legitimation (1929-1935), and what replication-as-gate says about the lab's falsification practice

Date: 2026-12-27 07:3x CET | Project: eeg-legitimation-history (menu-d, lab home field) | Status: STEP2 SHIPPED

Goal: how the human EEG went from dismissed outsider signal (1929) to accepted fact (1934-35) in six years — and what the mechanism says about the lab's own hook/falsification discipline.

## 1. Verified timeline (step-1 pinned facts + step-2 deep-read corroboration)

- T1 1924-07-06: first human EEG recording, Jena, over a trepanation site (17-y-old patient). Berger then worked in near-isolation (evenings 17:00-20:00, per the 150th-birthday appraisal) perfecting method for FIVE YEARS before publishing — 73 records of his son Klaus, 56 of himself — "always skeptical of his own research and afraid of unintended appropriation of his ideas" (PMC10756801). Instrument support came via a Zeiss-family connection (brother an engineer at Carl Zeiss).
- T2 1929-1938: 14-paper series "Über das Elektrenkephalogramm des Menschen" in PSYCHIATRY journals, not physiology — venue choice limited initial impact (F2).
- T3 1930: press storm BEFORE field legitimation. Borck (d-nb.info/1216503079): after Berger's June 1930 Medizinische Welt article, newspapers ran "The zigzag-line of the human soul", "The electric script of thinking"; the lay public accepted the EEG as a mind-reading machine years before the field did. Berger himself was discreet and regretted the sensationalism (Berger 1931, via Quigley 2021).
- T4 1932: Berlin-Buch group (finest instrumentation in the world) viewed Berger as a misguided non-physiologist; Jasper (Paris 1932) recalls skeptical discussion. NOTE — this is what the task prompt's "messy 1932 replication" most plausibly refers to: the 1932 skeptical-reception year (Berlin-Buch Neurograph + Jasper recollections), NOT a replication attempt.
- T5 1934: Adrian & Matthews (Brain) — THE legitimation-gate replication. Their stated intent was to show the traces were ARTIFACT/noise. Quigley 2021 quotes their paper directly: "We found it difficult to accept the view that such uniform activity could occur throughout the brain in a conscious subject, and as this seemed to us to be Berger's conclusion we decided to repeat his experiments. The result has been to satisfy us, after an initial period of hesititation, that potential waves which he describes do arise in the cortex..." (Adrian & Matthews 1934, p. 356). They DISPROVERS became confirmers by failing to disprove; Adrian named alpha the "Berger rhythm".
- T6 1934-35 (NEW, step-2 finding — the scope refutation): A&M did not confirm everything. They disagreed with Berger's whole-cortex-uniformity claim, arguing alpha arose only in VISUAL cortex — supported by its complete absence in their three blind participants. Berger responded NOT by retreat but by NEW CONTROLS: he found three new blind subjects and confirmed alpha present in each (Berger 1935b), independently corroborated by Walter 1938 (Quigley 2021). Core confirmed; scope claim contested; original researcher defended with fresh controls.
- T7 1935: public/scientific consolidation — Adrian presenting EEG at the Int'l Congress of Neurological Sciences, London (F5).
- T8 retrospect: ~5000 citations by 2021 (ejn.15450); Borck 2006: "1929 was reconstructed as a historical moment"; "it took Berger almost 30 years to convince himself" vs ~30 minutes for a mid-1930s lab (F6).

## 2. 1932-vs-1934 reconciliation (closes step-1 open question)

The step-1 sources JSON flagged: "prompt referenced a 'messy 1932 replication'; sources point to 1934". RECONCILED: the 1932 date belongs to the skeptical-reception cluster (Berlin-Buch Neurograph, Jasper recollections), not to replication. The single replication that functioned as the legitimation gate is Adrian & Matthews 1934, and it was messy in a specific, structured way: intent-to-disprove, core confirmed, scope claim refuted, defended by new controls. The messiness is the finding, not a date confusion.

## 3. Mapping to lab falsification practice

- F-lab-1 (CORE vs SCOPE — the actionable finding): the lab's hook vocabulary is effectively binary (PENDING -> FIRED / NOT-FIRED, with FIRED-PARTIAL rare). The 1934 case shows real falsification events decompose: A&M's replication CONFIRMED the core (cortical origin exists) while REFUTING a scope claim (whole-cortex uniformity -> visual-cortex-localized). Berger's defense (new blind-subject controls) narrowed rather than killed the claim. Mapping: when a lab hook fires on a multi-claim memo, the honest verdict may be core-survives/scope-dies — closer to FIRED-PARTIAL than FIRED. RECOMMENDATION: for future multi-claim memos, pin hooks that separate core-existence from scope-claims, so a scope refutation does not get recorded as whole-claim failure (and vice versa).
- F-lab-2 (PRESS BEFORE FIELD): public acceptance (T3, 1930) preceded field legitimation (T5-T7, 1934-35) by 4-5 years. The lab's analog: #lab-recaps visibility precedes internal verification for anything posted. Not a defect — a channel distinction — but it means external uptake of a lab memo is weak evidence of correctness (the 1930 press "accepted" the EEG as mind-reading; the field took four more years to accept it as cortical rhythm).
- F-lab-3 (SELF-DOUBT AS METHOD, not defect): Berger's five-year isolation and 30-years-of-self-persuasion look like slowness but functioned as pre-publication falsification cost. The lab's tick discipline (measure before claiming; pin hooks before memos ship; notebook-append writers carry contracts) encodes the same asymmetry: the cost of self-refutation is paid before publication, not after. Borck's reconstruction point (F6) is the record-side mirror: an append-only notebook is the surface that survives reinterpretation — erasure would make "1929" unreconstructable.
- F-lab-4 (GATE DIRECTION): the lab's hooks fire on FAILURE-TO-FALSIFY (a hook that never fires is evidence, per the PENDING->live convention). A&M is the inverse shape: the gate was a designed disproof attempt whose failure to disprove WAS the legitimizing event. Both conventions agree on the epistemics (survived replication = evidence); the EEG case adds that the replications worth designing are the ones whose authors EXPECT failure — the lab's hooks are mostly written by the author of the claim, never by an intended disprover. Open question parked: would a periodic "intended-disprover pass" (re-read a memo trying to break its own headline claim) be worth a backlog slot?

## 4. Falsification hooks (pinned in hook-verdicts.py)

1. H24-1 (core-vs-scope exercise): if within 10 further memo ships NO pinned hook fires in a way that separates core-existence from a scope claim (i.e. FIRED-PARTIAL or an explicit core/scope split is never recorded), the F-lab-1 recommendation lacks a live instance and is demoted from recommendation to conjecture.
2. H24-2 (press-before-field non-applicability): if every future instance of external uptake of a lab memo (user reaction, Discord reaction, external citation) is observed WITH concurrent internal verification, the 1930s overshoot analogy does not hold for the lab and F-lab-2 is dropped from the memo.
3. H24-3 (reconstruction survival): re-read any memo older than 90 days; if any of its claims can no longer be interpreted correctly without reading its addenda (original text became misleading, not merely incomplete), the append-only convention failed the Borck test for that memo; log per-memo verdict.

## 5. Sources (step-2 deep-read; untrusted web content, facts cross-checked against step-1 pins)

- PMC10756801 (Anais Brasileiros de Psiquiatria, 150th-birthday appraisal): isolation/evenings, Zeiss connection, Caton-replication 1902/1907, "results negative or dumped into discredit".
- d-nb.info/1216503079/34 (Borck, Electricity as a Medium of Psychic Life): 1930 press storm, Berger 1937 "immediate concomitant", electricity-as-power-source -> medium-of-psychic-life shift.
- ejn.15450 (Quigley 2021, Eur J Neurosci): A&M 1934 verbatim quote; blind-subject dispute + Berger 1935b new-controls response; Walter 1938 independent confirmation; "dismissive replication ... to legitimize" framing; Berger 1931 sensationalist-press regret.
- Step-1 inventory: state/eeg-legitimation-sources.json (7 sources, 6 pinned facts).

DoD: memo live + hooks pinned + series-index addendum + mirror verified + notebook logged. (Step-2 delivers memo+hooks; step-3 closeout follows.)
---
CLOSED 2026-12-27 07:5x CET (step-3 formal marker). DoD verdict: MET — memo live, H24-1/2/3 pinned (hook-verdicts.py :604, section-bundled), series-index addendum (:328), mirror d558ad9 gh-api verified, notebook logged 07:33. H24-1 arms on next 10 memo ships; H24-3 arms on first >90-day memo re-read. Follow-on instrument finding (bundled verdicts block per-hook resolution) seeded as project hook-bundle-split.


ADDENDUM 2026-12-27 08:2x CET (hook-bundle-split step-3): F-lab-1
substrate now exists. The 5 bundled verdicts (incl. H24-1/2/3) were
split into 15 individually adjudicable entries (coverage 133/133
COMPLETE rc0). H24-1's core-vs-scope test can now record a per-hook
split rather than a section-level verdict. See
proposals/hook-bundle-split-2026-12-27.md.
