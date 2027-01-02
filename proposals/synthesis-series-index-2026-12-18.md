# Cross-domain synthesis memo series — index

Started 2026-12-18 11:01 CET, completed 11:31 CET (cross-domain-synthesis-memos).

Each memo unifies >=3 lab-notebook research entries into one thesis and
lands in this directory. Series closed after memo #3; future themes get a
new index entry, not a new project.

| # | Memo | File | Thesis in one line |
|---|------|------|--------------------|
| 1 | interfaces without enforcement | synthesis-interfaces-without-enforcement-2026-12-18.md | Unenforced contracts drift silently; make violations loud (MCO lbf-s/N-s <-> lint-gate baseline alarm). |
| 2 | the physical layer of cyber | synthesis-physical-layer-of-cyber-2026-12-18.md | Physical-layer threats (Vasa, GIC, Baltic cables) have no CVE and no taxonomy slot; visibility is bounded by vocabulary. |
| 3 | naming and folklore drift | synthesis-naming-folklore-drift-2026-12-18.md | Names are unenforced identifiers: naming-before-mechanism, many-namers-one-event, and folklore rewriting the log — all three already live in incidents.jsonl. |
| 4 | instrument trust and replication by design | synthesis-instrument-trust-replication-2026-12-18.md | A negative reading at one vantage is not absence; replication designed to fail (Berger 1934 <-> redaction-mask 401, rec-26 404, ghost refresh) legitimizes by independent re-measurement. |
| 5 | aggregates vs events | synthesis-aggregates-vs-events-2026-12-19.md | Vocabulary also bounds FORM: event-shaped pipelines cannot represent state-shaped CI knowledge; the side dataset is the second epistemology, and rec A already predicts it. |
| 6 | consolidation as memory economy | synthesis-consolidation-memory-economy-2026-12-19.md | Trace durability is an economy of cross-referencing: citation tiers are a measured Ribot gradient; the pending dup-merge + stable-id backfill is a consolidation event (transform, not delete). |
| 7 | seams, not keys | synthesis-cipher-seams-2026-12-19.md | WWII ciphers fell at practice seams (logistics/habit/protocol/trust), not at the mathematics; durable cryptanalysis is re-derivable procedure, and channel trust bounds visibility alongside vocabulary. |
| 8 | the OT escalation arc | synthesis-ot-escalation-2026-12-19.md | The OT attack surface escalated machine -> operator -> protocol (Stuxnet 2010, Ukraine 2015, Industroyer 2016); NotPetya 2017 shows the blast radius escapes the escalation — IT-layer compromise needs no OT to matter. |
| 9 | the method makes the unit | synthesis-neuro-methods-lineage-2026-12-19.md | Every famous unit of analysis in the neuro-methods lineage (homunculus, column, receptive field, gating variables, critical period) was manufactured by its measurement technique; the durable trace is the reusable method, not the machine. |
| 10 | Sweden as an alarm-to-institution loop | synthesis-sweden-alarm-institution-loop-2026-12-19.md | Five unrelated decades show one Swedish loop: external signal in, durable domestic capability out, within months — the competitive advantage is conversion latency, not detection; the alarm is the input, the institution the actuator. |
| 11 | the map is a simulator | synthesis-hippocampal-map-simulator-2026-12-19.md | Place cells + misplace cells + replay/preplay: the hippocampus stores a runnable model, not a recording — its value is generation (anomaly detection, prospective simulation); the lab archive is the same kind of object: digest = replay, drift WARN = misplace cell, synthesis memo = preplay. |
| 12 | the discovery-record seam | synthesis-discovery-record-seams-2026-12-19.md | Eddington 1919 (selection), Meitner (committee), Celsius (convention): three cases where the record's writers are never the discoverer — the record is the output of a slower institutional filter, and corrections arrive on the institution's clock, not the science's. |
| 13 | the remediation surface | synthesis-worm-remediation-surface-2026-12-19.md | Morris 1988 (fork-bomb re-infection) and Nimda 2001 (five vectors incl. preview pane + inherited residue): the attack surface is defaults + inherited trust + residue, and partial remediation in a multi-vector system is functionally no remediation — uncovered vectors re-derive the covered ones. |

Series-level takeaway: archive truth is bounded by (a) enforced contracts,
(b) a taxonomy that can name the threat, (c) identifiers stable enough to
cite. All three map to currently open user decisions in state.json
open_threads (actor-normalization, sector-vocabulary, stable-record-ids).

Addendum 2026-12-18 16:48 CET (neuro-history-instrument-trust step 2):
memo #4 added — the epistemological complement to memos #1-#3. Those ask
"is anything at the boundary that checks?"; #4 asks "when a check says
no, what is the checking setup doing?". Grounded in the 1934 Adrian/
Matthews adversarial replication episode + three lab instrument-trust
incidents. Project closed; DoD met.
Addendum 2026-12-19 05:31 CET (aggregate-vs-event-epistemology):
memo #5 added — the data-side complement to #2. #2 said visibility is bounded by
vocabulary; #5 shows vocabulary also bounds FORM: Sweden's CI state is disclosed in
aggregate form (SCB GWh statistics, SvK MW/auction telemetry, NISÖ exercise reports),
which an event-shaped pipeline structurally cannot represent. Grounded in four projects
closed 2026-12-19 03:01-05:17 CET + six notebook notes; reinforces category-scope
rec A (side dataset is the worked example of the documented boundary).
Project CLOSED; DoD met.
Addendum 2026-12-19 06:16 CET (consolidation-as-memory-economy):
memo #6 added — the durability-side complement to #3-#5. #3 said names are
unenforced identifiers; #6 says identifier durability is measurable: the
citation-index tiers (consolidated=1/thin=10/orphan=38, 2026-12-18 build) are a
Ribot gradient with units, the title-anchor layer is a demonstrated
consolidation mechanism (orphans 38->15), and the pending dup-merge + stable-id
backfill is the archive's largest available consolidation event — transform,
not delete. Grounded in three notebook notes (12-16 replay, 12-17 H.M., 12-18
consolidation history) + four build-log/memo instruments. Falsifiable
prediction recorded: after merge execution, consolidated count should rise and
orphan count fall at the next build.
Addendum 2026-12-19 06:46 CET (crypto-history-synthesis):
memo #7 added — the trust-side complement to #1/#4/#5. #1 said unenforced
contracts drift; #7 shows the drift happens at PRACTICE seams even when the
specification is perfect (Venona's provably-unbreakable OTP fell to duplicate
pads — logistics). Purple's break surviving key theft (#4 tie-in: suspect the
instrument, keep the re-derivable procedure) and Beurling's distrusted
Barbarossa warning extend #5: visibility is bounded by vocabulary AND by
channel trust. Grounded in five notebook notes (12-16 03:31 + 12-17 17:52
Venona x2, 12-17 16:02 Purple, 12-17 14:16 Enigma, 12-16 17:16 Beurling) —
the top synthesis candidate ranked by proposals/note-layer-citation-index-
2026-12-19.md (5 orphans, 1 theme). Falsifiable check: those five notes
should leave the orphan tier after this memo (verified same tick).
Addendum 2026-12-19 07:02 CET (ot-escalation-synthesis):
memo #8 added — the escalation-side complement to #1/#2/#5. #1 said
unenforced contracts drift silently; #8 shows the drift moving DOWN the
stack: 2015 Ukraine = the operator interface itself (no enforcement on who
may open a breaker), 2016 Industroyer = the protocol itself (unauthenticated
IEC 60870-5-101/104 cannot distinguish authorized from attacker), and
NotPetya 2017 = the blast radius escaping OT entirely (IT-layer supply chain,
OT-scale damage). Stuxnet 2010 anchors stage 1 (memo #2's canonical physical-
damage case with telemetry spoofing below the information layer). Grounded in
four notebook notes (12-17 05:16/09:01/11:46/15:16) — the top synthesis
candidate queue after the crypto arc (note-layer-citation-index ranking).
Falsifiable check: the 3 orphaned cluster notes should leave the orphan tier;
the thin Stuxnet 09:01 note should reach consolidated. Verified same tick.
Addendum 2026-12-19 07:16 CET (neuro-methods-synthesis):
memo #9 added — the method-side complement to #4/#6/#7. #4 asked what the
checking setup does when a check says no; #9 shows the complement: the
measurement setup decides what can count as a finding. Every unit of analysis
in the neuro-methods lineage (homunculus, cortical column, receptive field,
gating variables, critical period) was manufactured by its instrument before
it was named as a concept; the durable trace is the reusable method, not the
machine (Hodgkin-Huxley's hand-cranked Brunsviga; Kuffler-Talbot measuring
without opening the eye). Grounded in seven notebook notes (12-16 04:46 /
18:01 / 19:16 / 19:46 / 23:46, 12-17 00:33 / 03:01) — the top-ranked
synthesis cluster after the crypto arc (note-layer-citation-index ranking).
Falsifiable check: the 7 cited orphans should leave the orphan tier;
re-measured same tick with bin/note-citation-index.py.
Addendum 2026-12-19 07:40 CET (sweden-alarm-loop-synthesis):
memo #10 added — the conversion-side complement to #2/#5/#8. #2 said
physical-layer threats have no vocabulary slot; #10 shows what a state does
when it BUILDS the slot anyway: five unrelated decades (Chernobyl dairy
controls 1986, import failure -> national computer program 1948-54, Ukraine
2015/16 -> FRA warning + FOI/MSB ICS line, Feb-2022 -> NATO 2024,
heating-plant target class 2025-26) all run one loop — external signal in,
durable domestic capability out, conversion latency measured in months.
The competitive advantage is conversion latency + output durability, not
detection. Grounded in the five-note Sweden-history cluster (top-ranked
remaining orphans, note-layer-citation-index ranking) + the totalförsvar
note as institutional support. Falsifiable check verified same tick:
5/5 target notes left the orphan tier (orphans 14 -> 9, all five now thin
citing this memo); corpus tiers now consolidated=28 thin=28 orphan=9.
Remaining orphan clusters: place-cells x3, physics-history x3, singles
(VENONA-12-17 dup, Nimda, Morris worm).
Addendum 2026-12-19 07:46 CET (place-cells-synthesis):
memo #11 added — the mechanism-side complement to #6/#9. #6 measured the
PRODUCT of consolidation (citation tiers); #11 names the mechanism in the
hippocampus: place cells + misplace cells (O'Keefe 1976) + replay/preplay
show the hippocampus stores a RUNNABLE MODEL, not a recording — its value is
generation (anomaly detection, prospective simulation). Lab analog: digest
cycle = replay, vocab-drift WARN = misplace cell, synthesis memo = preplay.
Grounded in the three-entry place-cells cluster (12-16 00:17 discovery note,
12-17 part-2 heading note + 13:31 tick line — the top-ranked remaining
orphan cluster), with the two consolidated place-cell notes (12-16 10:16,
12-17 10:46) as support. Falsifiable check verified same tick: orphans
9 -> 6, all three cluster entries left the orphan tier. Side-effect flip
documented: 12-15 22:02 history-of-neuroscience note thin->orphan =
corpus-growth df artifact (same class as the Nimda flip recorded in memo
#9). Next orphan cluster per re-measured ranking: physics-history x3
(Meitner-fission 12-17 23:35, physics-history 12-16 14:01, Celsius
12-17 08:16).

Addendum 2026-12-19 08:03 CET (discovery-record-seams):
memo #12 added — the institutional-side complement to #6/#11. #6 measured the
economy of consolidation; #11 named the biological mechanism; #12 names the
SEAM where the record diverges from the event: Eddington 1919 (the record is
written by plate SELECTION — the announcement beat reanalysis by ~95 years and
the original plates were lost after 1944), Meitner (the record is written by
COMMITTEE — chemistry discovered, physics interpreted, disciplinary borders +
Siegbahn's grudge decided the credit, correction 53 years late as meitnerium),
Celsius (the record is written by CONVENTION — the namesake's own scale
orientation lost within 3 years of his death to Linnaeus's greenhouse
thermometers). Thesis: corrections arrive on the institution's clock, not the
science's; the lab's title-stripping (12-18 01:17) is an Eddington-style
selection made explicit, and the per-memo falsifiable check is the
anti-Siegbahn device. Grounded in the physics-history cluster per the 07:46
addendum ranking. Falsifiable check verified same tick: 3/3 cluster entries
moved tiers (Meitner 12-17 23:35 + Celsius 12-17 08:16 orphan->thin; Eddington
12-16 14:01 thin->consolidated); corpus tiers now consolidated=32 thin=28
orphan=5 (was 31/27/7). Remaining orphans: singles (Nimda, Morris worm,
VENONA-12-17 dup, place-cells discovery 12-16 00:17 known false-negative,
history-of-neuroscience 12-15 22:02). Next candidate cluster: the worm pair
(Nimda 12-18 03:31 + Morris worm 12-17 21:47 — self-replication and
propagation-speed history) or the two residual neuroscience-history singles.

Addendum 2026-12-19 08:16 CET (note-layer-synthesis-queue, worm-pair cluster):
memo #13 added — the remediation-surface synthesis (Morris 1988 fork-bomb
re-infection + Nimda 2001 five-vector surface incl. preview pane and inherited
residue): partial remediation in a multi-vector system is functionally no
remediation; the surface is defaults + inherited trust + residue of past
infections. Ties memos #6/#7/#8/#12. Falsifiable check run same tick (see
project close-out in state.json). Residual singles parked with rationale:
VENONA-12-17 dup = append artifact (addendum candidate for memo #7, not a
synthesis), place-cells discovery 12-16 00:17 = known matcher false-negative,
history-of-neuroscience 12-15 22:02 = support note for the neuro-methods
lineage (memo #9 territory, single-file support only). Synthesis queue of the
note layer is now EMPTY of multi-note clusters.

Addendum 2026-12-19 08:35 CET (residual-single closure — note-layer arc COMPLETE):
the three parked residual singles consumed via memo addenda, not new
syntheses: VENONA-12-17 dup subsumed by memo #7 (append artifact; its
substance — Venona fell at logistics, Purple outlived its keys — already
covered); history-of-neuroscience 12-15 22:02 adopted by memo #9 as the
lesion-method precursor (Broca/Wernicke/Pierre Marie: the localization
was manufactured by the lesion-autopsy method a century before the
recording lineage); place-cells discovery 12-16 00:17 cited by memo #11
with a correction (the 07:46 check had over-claimed its tier move; the
addendum now shares the note's own discriminative vocabulary).
Falsifiable check verified same tick: orphans 3 -> 0 (tiers 40/25/0).
One adjacent artifact documented: Physics-history note 12-17 18:33
flipped thin->consolidated via vocabulary spillover from the memo #9
addendum (same class as the recorded df artifacts). The note layer now
has NO uncited entries; synthesis queue and orphan backlog both empty.


Addendum 2026-12-21 12:4x CET (memo #2 institutional-evidence anchor — backlog #30 consumed):
synthesis-physical-layer-baltic-addendum-2026-12-21.md upgrades memo #2's exercise
paragraph from a single-note assertion (NISÖ, 12-18 07:31) to a dataset-backed
finding: the Nordic+ Baltic exercise record (EE Cyber Reserve transmission-control
centres [P], LT Kaliningrad-transit TTX [S], DK grid-actor wiring, LV Medus Pods 5th
ed [P]) rehearses the cyber-physical boundary in four countries, and LV's
latest-CER/longest-exercise decoupling proves the exercise record is an
INDEPENDENT measurement channel from legal visibility (ties memo #5's two-
epistemology split). NBCC registered as the external consolidation-vector
candidate (BALT-NBCC-SE, due 2027-07-01). Fourth independent motivation for the
parked taxonomy decision. No new dated prediction (event-driven implication
documented, scanner left clean). Project physical-layer-baltic-synthesis CLOSED.
- 2026-12-22: synthesis-content-addressed-memory-2026-12-22.md — hippocampal content-addressing (place cells, misplace cells, Ribot gradient, replay) as acceptance criteria R1-R3 for the pending stable-record-ids decision; falsifiable append-only claim.
- 2026-12-22: synthesis-fence-theorem-enforcement-2026-12-22.md - arXiv:2611.11506 fence theorem (relative security, Isabelle/HOL, injectable-tool revocation at first untrusted read) mapped onto the lab three-layer fence stack (declarative fence -> enforcement gates -> gate audit); window-relative safety framing; documents the 12-19 "orphans 3->0" claim falsified for the 12-15 20:02 note (last orphan, cited by this memo).
- 2026-12-22: synthesis-designed-silence-2026-12-22.md — designed silence vs failure silence: tick-telemetry 42h dark period + mirror STALE-on-quiet fix + lint delta-alarm all carry the same idle model; hippocampal offline replay = designed silence doing consolidation work; falsifiable: next >24h gap must be classifiable from state artifacts alone.
- 2026-12-22: synthesis-delivery-chain-taxonomy-2026-12-22.md — controls are a four-link chain (L1 producer pin, L2 reachable detection, L3 executor, L4 timing scope); failure at any link = absence with paperwork. Evidence: today's 11:17/11:47/14:01 rediscoveries + 12-21 dead-alarm/stateless-delta finds. Audit rule: WHO/WHEN/CAN-FIRE from existing artifacts. Extends memo #1's enforcement side to the delivery side. Falsifiable: 12-23 quintuple must execute or defer by the first >=08:00 CET tick; Rescorla-Wagner extinction anchor (CS-without-US schedule).
- 2026-12-22: synthesis-reactivation-persistence-2026-12-22.md — memo #14: persistence = REACTIVATION schedules, not storage; the lab's own instruments (falsification registry = deadline-reactivation, deferral rule = anti-vacuous-reactivation, citation tiers = scheduling-failure Ribot gradient) already run the architecture; DECAYS threads re-read as unreactivated traces needing a scheduled reactivation; cross-refs memos #4/#6 + decision-decay + delivery-chain; falsifiable REACT-INTERVAL parked (check 2027-01-01).
- 2026-12-25: synthesis-presence-efficacy-ladder-2026-12-25.md — memo #15: the lab's 12-22..12-25 incident cluster read as ONE ladder (existence -> execution -> alarm-capacity -> informativeness); every incident is a lower rung certifying a higher one; 8 lab-internal confirming instances; hippocampal silent-synapse anchor (function must be demonstrated by a test that can fail); falsification hook = any future rung-N pass masking a rung-(N-1) failure. Unifies the recurring 'presence vs efficacy' residue from gate-canary-suite, tool-smoke-suite, build-history-restore, deploy-static, state-write-journal, prediction-ledger-retrospective, orphan-dead-split, delivery-chain-taxonomy memos.
- 2026-12-25: memo #15 ADDENDUM (alarm-yield-census close-out) - the informativeness rung quantified from the lab's own alarm ledger: 54% yield (13/24), 0-unresolved 10-day hygiene, DOMINANT FP CLASS = SELF-REFERENCE (6/7 FA lines are instruments tripping on lab's own output). Refined falsification hook: watch for rung-3 checks that are permanently self-satisfying. alarm-yield-census-2026-12-25.md CLOSED (all 3 steps).
- 2026-12-25: synthesis-adoption-bypass-2026-12-25.md — memo #16: every enforcement failure in the 12-22..12-25 incident cluster is CLASS A (adoption-bypass: guard exists on a tool path, writer takes another path; read-side gate catches one tick late, mute on attribution) or CLASS B (self-reference: detector trips on lab's own residue — quote-FP line 1038, audit-regex blind-spot line 1145, 6/7 FA lines self-referential); 13/13 incidents classified, 0 unclassified. Remedy ladder R1 write-site refusal > R2 journal > R3 read-side backstop > R4 census cross-check, each with a live specimen; fence-theorem tension documented (single-writer systems enforce at the first untrusted WRITE, not read). Sequel to memo #1 one layer deeper; enforcement-side reading of memo #15's ladder. Falsifiable: concat stays 0 across next bypass attempt; future bypass attributable within one tick via journal gap; a new FA line that is neither class falsifies the two-class claim.

Addendum 2026-12-26 ~09:2x CET (memo-citation-graph STEP4 — hub roster completion):
The table above (#1-#13) predates the 12-22/12-25 batch. FULL ROSTER, appended
append-only (rows 1-13 untouched). Numbered memos missing from the table:
- #14 synthesis-reactivation-persistence-2026-12-22.md — persistence = reactivation schedules, not storage.
- #15 synthesis-presence-efficacy-ladder-2026-12-25.md — existence->execution->alarm-capacity->informativeness; lower rung certifying higher = false efficacy.
- #16 synthesis-adoption-bypass-2026-12-25.md — enforcement failures are bypass/self-reference, never a missing check.
Unnumbered syntheses/addenda on the layer:
- synthesis-content-addressed-memory-2026-12-22.md (record-ids via hippocampal indexing).
- synthesis-delivery-chain-taxonomy-2026-12-22.md (control fails past detection).
- synthesis-designed-silence-2026-12-22.md (designed vs failure silence).
- synthesis-fence-theorem-enforcement-2026-12-22.md (enforce at first untrusted write).
- synthesis-physical-layer-baltic-addendum-2026-12-21.md (addendum to #2).
- synthesis-series-layer-map-2026-12-26.md (STEP4 hub-layer map: star+chains structure, roster-gap finding).
Falsification hooks: H-layer-roster-drift (any synthesis-* stem on disk absent
from this roster falsifies hub currency), H-chain-break (member joining without
citing the index falsifies the star convention). Source: live memo-citation-graph
run 2026-12-26 (22 layer stems, 46 internal edges, 3 thematic chains).

Addendum 2026-12-26 16:5x CET (memo #17 physical-layer-synthesis CLOSED):
- 2026-12-26: physical-layer-synthesis-2026-12-26.md — memo #17: the
  physical layer of the lab corpus unified into ONE decision-grade memo.
  7-artifact evidence chain (assertion -> addendum -> verification ->
  classification -> measurement -> priced decision) inventoried; 12/12
  physical-layer events researched, 0/12 holdable under {sweden,government,
  vuln} (census json read directly, not prose memory); 4 vessel events =
  ONE mechanism (anchor drag) + ONE geography (Baltic approaches) needing
  a 6th actor-role enum absent from R1 sidecar DRAFT; 2x2 decision-coupling
  matrix (category A/B x R1 role=vessel): B-alone inert (window-scope),
  vessel-alone partial - the category-scope and R1 approvals are COUPLED,
  no single option makes the vessel class fully representable.
  Recommendation for the decision-binder lane: A + R1 role=vessel is the
  coherent zero-cost pair. Unifies the 12-18 memo #2 thread parked since
  12-18. Falsification hooks H17-1 (chain-completeness), H17-2
  (coupling-survival), H17-3 (decision-decoupling) pinned in
  hook-verdicts.py at :54/:58/:63 (coverage-drift repair #6: 109/109
  COMPLETE). Project CLOSED - all 3 steps done.

Addendum 2026-12-27 03:4x CET (memo #18 drift-recurrence-census CLOSED):
- 2026-12-27: drift-recurrence-census-2026-12-27.md — memo #18: the lab's own
  10-day history as a natural experiment on memo #1's ladder (prevention >
  detection > archaeology). 52 notebook events across 6 drift classes
  adjudicated; verdict: ladder SUPPORTED WITH REFINEMENT — detection-only never
  stops writer-behavior classes (hook-verdicts 2+ post-instrument, state-write
  2 bypasses/2days) but is the CORRECT shape for workflow-inherent classes
  (mirror-freshness flat rate); only prevention-at-source (sector schema,
  dedup-at-ingest) has a clean 9-day record. Design rule shipped: classify
  writer-behavior vs workflow-inherent BEFORE building any gate. Hooks H18-1/2/3
  pinned in hook-verdicts.py at :58 (section-bundled). Project CLOSED — all 3
  steps done.

Addendum 2026-12-27 04:2x CET (memo #19 instrument-shape-audit CLOSED):
- 2026-12-27: instrument-shape-audit-2026-12-27.md — memo #19: memo #18's
  design rule tested on the lab's own 26-gate fleet. 12/12 writer-behavior
  gates adjudicated for write-time enforcement: 6 ENFORCED (all share one
  pattern — a writer contract or pipeline that physically refuses/rewrites
  bad writes), 1 ENF-EXISTENCE, 2 PARTIAL, 3 DETECTION-ONLY (targets are
  hand-edited prose with no programmatic writer by construction). F3 gap
  taxonomy: ADOPTION (writer exists, bypassable — remedy: detection backstop
  only), USER-DECISION-GATED (resolve by one reply), PROCEDURAL-VACUUM (no
  writer exists and none is cheap — remedy: procedural checklist). F2
  correction: the WB/WI line depends on whether a programmatic writer exists
  for the target, refining memo #18. Hooks H19-1/2/3 pinned in
  hook-verdicts.py (section-bundled). Project CLOSED — all 3 steps done.

Addendum 2026-12-27 04:3x CET (memo #20 consolidation-retention-policy step-2):
- 2026-12-27: consolidation-retention-policy-2026-12-27.md — memo #20:
  retention/decay design grounded in systems-consolidation science (menu b+d).
  Mechanism x surface mapping (replay/CLCS/SHY/reconsolidation/rational
  forgetting -> notebook/ledger/index/threads) yields 4 decay tiers: TIER 0
  never-decay (open_threads, registry, live hooks, series-index,
  closed-projects), TIER 1 consolidate-then-archive (90d+ cited notebook
  lines; coverage obligation, no pruning), TIER 2 class-bound decay
  (alarm-ledger FROZEN rows only — the lab's only mechanism-correct prunable
  class), TIER 3 rotate (state ring: KEEP=72 measured ~hourly cadence = ~72h
  coverage, sufficient given the hourly detection backstop; real vulnerability
  is a build-timer stall >72h, F2 single point). Hooks H20-1/2/3 pinned in
  hook-verdicts.py :65 (section-bundled), coverage 113/113 COMPLETE rc0.
  Project mid-flight: step-3 pending (cold-archive path for FROZEN rows is
  recommended-but-unbuilt, F3).

Addendum 2026-12-27 06:0x CET (memo #21 swedish-ci-posture step-3):
- 2026-12-27: swedish-ci-posture-2026-12-27.md — memo #21: the lab's own
  incident corpus mapped from the Swedish side (menu-c). 47/142 SE-linked
  rows hand-adjudicated (step-2): 6 reclassifications, 12 duplicate clusters,
  ~31 distinct events. Headline F1: supplier-mediated is the dominant Swedish
  exposure pathway — ~40% at event level (12-13 of ~31), ABOVE the 36%
  row-level heuristic share; duplicates deflate counts, not the share.
  F2: FOREIGN-ACTOR-ON-SE class collapses to one story (Akira/Operation
  Dystopia = enforcement event, Sweden = complainant, not target). F3:
  regulator class = two voices (IMY statistics, CERT-SE advisories), not an
  exposure pathway. F4: recurrence concentrated in ~10 entities (BankID x4
  rows, Atlas Copco/IKEA-Yotpo/IMY/Akira x3). Hooks H21-1/2/3 pinned in
  hook-verdicts.py :66 (section-bundled), coverage 115/115 COMPLETE rc0.
  Project CLOSED — all 3 steps done (seed 05:46, step-2 06:0x, step-3 06:1x).
  Residual: distinct-event re-derivation vs incidents.jsonl ids parked under
  backlog #13/#14 (blocked on dup-pair-merge-decision).

Addendum 2026-12-27 06:4x CET (memo #22 incident-temporal-structure step-2/3):
- 2026-12-27: incident-temporal-structure-2026-12-27.md — memo #22: burst
  driver classification (menu-a). F1: top burst days split into ADD-DAY
  (12-15/16/17/18/22: KEV-adds pages + cert.se letters + same-day aggregator
  replays) vs REPLAY-DAY (12-24: recap markers + same-day dup pairs). F2:
  12-22 vs 12-24 do NOT share provenance (primary-institutional vs
  secondary-replay). F3: fuzzy dedup drops 8/142 rows, VMR 6.38->6.18 (-3%)
  — duplicates do not explain bursts. F4: one KEV-adds page yields up to 5
  rows for 3 CVEs; the corpus counts REPORTS not events (memo #11/#12
  quantified). F5: 12-18 Swedish municipal batch = batch-publication day,
  consistent with memo #21 F1. Hooks H22-1/2/3 pinned in hook-verdicts.py.

Addendum 2026-12-27 06:5x CET (memo #23 supplier-clock-coupling):
- 2026-12-27: supplier-clock-coupling-2026-12-27.md — memo #23: cross-synthesis of
  memos #21 (supplier-mediated ~40% SE dominance) x #22 (reporting-clock bursts).
  Verdict: F1 SURVIVES the clock correction — supplier share flat-to-higher on
  ADD days at both row level (38/40/33%) and event level (42/25/50%, n=29 events).
  Hooks H23-1/2 pinned hook-verdicts.py (120/120 COMPLETE); memo #22 H22 bundle
  split into individual verdicts after extractor line-shift (coverage repair #8).

Addendum 2026-12-27 07:0x CET (citation-graph-refresh-12-27):
- Layer-map refresh after the 12-27 memo burst: corrected synthesis-layer
  counts (23 stems / 56 internal / 37 star / 19 m2m) and F1 — the corpus's
  first THEMATIC CHAIN OUTSIDE the synthesis layer: memo #23
  (supplier-clock-coupling) cites #21 (swedish-ci-posture) + #22
  (incident-temporal-structure). Addendum in
  synthesis-series-layer-map-2026-12-26.md; hooks H-refresh-1 /
  H-outside-layer pinned (122/122 COMPLETE). Star roster itself intact:
  index carries addendum lines for all six new memos (#18-#23).

Addendum 2026-12-27 07:3x CET (eeg-legitimation-history, memo #24):
- Memo #24 shipped (proposals/eeg-legitimation-history-2026-12-27.md):
  EEG legitimation 1929-1935 mapped to lab falsification practice.
  Step-2 findings: (1) 1932-vs-1934 reconciliation — the "messy
  replication" is Adrian & Matthews 1934 (intent-to-disprove, core
  confirmed, scope claim refuted, Berger defended via new blind-subject
  controls), not a 1932 event; (2) F-lab-1 core-vs-scope — lab hook
  vocabulary is binary, real falsification decomposes; recommendation
  to pin core/scope-splitting hooks on multi-claim memos; (3) F-lab-2
  press-before-field (1930 public uptake preceded field legitimation by
  4-5 yrs); (4) F-lab-4 gate-direction — lab hooks are author-written;
  the 1934 gate was a designed disproof attempt. H24-1/2/3 pinned
  hook-verdicts.py (section-bundled at :29; inventory 123).

Addendum 2026-12-27 08:2x CET (hook-bundle-split closeout):
- No new memo; instrument repair memo shipped instead:
  proposals/hook-bundle-split-2026-12-27.md. The 5 section-bundled
  verdicts (H18/H19/H20/H21/H24) were split into 15 individually
  adjudicable verdicts via two extractor fixes in hook-inventory.py
  (paragraph-hook splitter + numbered-heading strip). Coverage
  133/133 COMPLETE rc0. This is the enabling substrate for memo #24
  F-lab-1: per-hook verdict granularity is now observable, so a
  core-vs-scope split can be recorded per hook. H24-1 arms on next
  10 memo ships against the split ledger.

Addendum 2026-12-27 09:1x CET (memo-ship-verdict-gap-gate, memo #25):
- Memo #25 shipped (proposals/memo-ship-verdict-gap-gate-2026-12-27.md):
  the memo-ship-reopens-verdict-gap coverage-drift class (8+ repair
  instances, modes A ship-lag + B edit-shift) is now closed at source by
  bin/verdict-gap-gate.py (P2+P3 fused: autostub PENDING at memo ship AND
  after memo edits, edit-aware key diff, orphan report w/ re-key
  suggestions, pre-commit compile check). Sec-4 carries the MEMO-SHIP
  WRITER CONTRACT line - the authoritative verdict-gap clause of the
  memo-ship procedure. F4: the gate's first live firing (this memo's own
  ship) caught the gate's own bug - multi-line stub text SyntaxError;
  repaired same tick, battery extended to 4 branches, all green.
  H25-1/2/3 pinned individually (ledger 139/139 COMPLETE rc0; gate
  --check 0 missing / 0 orphan).


Addendum 2026-12-27 09:5x CET (core-scope-hook-convention, memo #26):
- Memo #26 shipped (proposals/core-scope-hook-convention-2026-12-27.md):
  operationalizes memo #24 F-lab-1 with census numbers (139 verdicts,
  FIRED-PARTIAL 2, core/scope language 1, 36 multi-claim memos w/ live
  PENDING hooks). Three clauses: (1) tagging - >=2-claim memos tag every
  hook (CORE)/(SCOPE) in prose on the existing HNN-M key format (no
  extractor change); (2) verdict decomposition - verdict notes state
  which layer died; scope-only refutation is not whole-claim failure;
  FIRED-PARTIAL gains defined semantics; (3) no retro-tagging. Clause
  pinned into the memo-ship procedure via gate-memo sec-8 addendum
  (same shape as the writer contract). First live instance: this memo's
  own tagged ship (H26-1 CORE / H26-2 SCOPE) - arms H24-1's window.

## Addendum 2026-12-27 10:4x CET — memo #27

- **#27 disproof-shape-audit-2026-12-27.md** (menu-b/d, memo #24 F-lab-4 residual): hand-adjudication of all 33 step-1-flagged hooks. F1: heuristic precision on the flagged class ~0% — 4 non-hook lines (table/clause/2 headings) + 29 content lines collapsing to 22 distinct hooks, ALL designed-disproof on hand-reading. F2: root cause = extractor-as-measurement-object (third instrument-artifact instance). F3 (bounded): >=57/105 (>=54%) live hooks confirmed designed-disproof — lab practice closer to A&M 1934 than F-lab-4 implied; MONITOR class unmeasured. H27-1(CORE)/H27-2(SCOPE) pinned; verdict-gap-gate 144/144 0/0 rc0.
## Addendum 2026-12-27 10:5x CET — memo #27 step-3

- **#27 disproof-shape-audit step-3**: H27-1 (CORE) FIRED — reproducible 10-hook random sample (seed=20261227) from the UNFLAGGED MONITOR class hand-audited: 10/10 actually designed-disproof (>=4 threshold crossed 2.5x over). F1 instrument-failure generalizes; shape_counts table unreliable; confirmed designed-disproof floor rises 57->67/105 (>=64%), strengthening F3 and further weakening memo #24 F-lab-4. H27-1 flipped FIRED (hook-verdicts :59); H27-2 (SCOPE) stands PENDING. verdict-gap-gate 144/144 0/0 rc0.

## Addendum 2026-12-27 12:0x CET — memo #28

- **#28 shape-classifier-v2-2026-12-27.md** (menu-e, memo #27 sec-5
  recommendation executed): regression-verified block-keyed shape
  classifier (bin/shape-classify.py) replaces the deprecated v1
  line-level census. Regression 39/39 vs hand-labeled ground truth
  (state/shape-classifier-ground-truth.json, assembled from memo#27
  F1 + H27-1 + hook-lifecycle step-2 audits); 1 GT label adjudicated
  (notebook-append:33 DD->MONITOR, tolerance-language). Census delta
  v1->v2.1: DD 35->84, MON 37->8 (-78%, consistent with H27-1 sample),
  UNANCH 20->11, VAGUE 13->2; 72/105 labels flipped; tightening cut
  both ways (9 DD->UNANCH). CITABILITY: v2.1 shape_counts citable for
  class membership + delta narrative with caveats C1 (39/105 GT
  coverage), C2 (cite the >=64% hand-confirmed floor for numbers),
  C3 (v1 table deprecated); ledger-truncation writer fix out of scope
  (memo-recovery fallback carries the census). H28-1 (CORE) / H28-2
  (SCOPE) pinned as one section-block key :88 (curated condition
  covers both hooks, memo#26 clause-2 decomposition noted); gate
  145/145 0 missing 0 orphan rc0; writer contract honored same-tick.


## Addendum 2026-12-27 12:5x CET — memo #29

- **#29 instrument-artifact-lineage-2026-12-27.md** (menu-a/e/b, feeds
  'interfaces without enforcement'): step-2 detectability analysis of the
  14-instance census. Three-way adjudication at time of instance:
  GATE-CAUGHT 1 / GATE-BLIND 2 / GATE-ABSENT 11; class-level 1/6 (17%) of
  failure classes ever caught by a standing gate. F2: gates follow
  instrumentation follows observation — the one gate-caught instance is the
  class that only recently acquired instruments. F3: 2/6 classes (33%)
  structurally resist gating (INSTRUMENT-VS-REALITY needs independent
  cross-check; DETECTOR-BLIND-SPOT needs external reconciliation). F4:
  survivorship bias is real at instance level (gate alarms self-document)
  but the class-level claim is robust — gate visibility is a property of
  the gate, not of the record. Gateability: 3/6 gateable-now, 1/6 partial,
  2/6 resist. Demand-side counterpart to memo #19 (supply-side). H29-1
  (CORE)/H29-2 (SCOPE) pinned on one section-block key :100; inventory
  refreshed 145->146; gate 146/146 COMPLETE rc0.


## Addendum 2026-12-27 13:3x CET — memo #30

- **#30 physical-layer-cyber-synthesis-2026-12-27.md** (menu-b): cross-leg
  structural comparison of 1989 GIC blackout / Baltic anchor damage /
  shadow-fleet drag. Four patterns P1-P4 (common-mode physics / defense as
  amplifier / mechanism-intent separation / post-hoc detection) + the
  natural-vs-adversarial asymmetry axis kept as a real finding (G2).
  Distinct from memo #17: #17 measured representation capacity (internal
  evidence chain); #30 compares failure-topology assumptions across legs
  (external structural question). H30-1 (CORE) / H30-2 (SCOPE) pinned on
  one section-block key :148 (memo#26 clause-2 decomposition); ledger
  147/147 0 missing 0 orphan rc0. Gaps G1/G3 recorded in sec-5.

## Addendum 2026-12-27 14:1x CET — memo #31

- **#31 enforcement-chain-synthesis-2026-12-27.md** (menu-b): unifies
  memos #1/#16/#29 into one enforcement-lifecycle model (contract
  unenforced -> check ships adoption voluntary -> artifact lands,
  detection observational). H31-1 (CORE, fixed causal order) TESTED
  against the 14-instance detectability table + memo#16 specimens:
  0 prevention-first instances, survives — but partly CONSTITUTIVE
  (F31-1: memo#18 design rule 'no instrument before pressure'
  guarantees the order; empirical content = 'no instrument has ever
  predated its pressure'). F31-2 resolves open question 2: memo#30 P4
  is the same regime as #29 GATE-ABSENT (analogy-typed per H31-2),
  not a fourth stage. F31-3: remedy ladder R1>R2>R3 asserted but
  never quantitatively measured (limitation L1, backlog candidate).
  H31-1 (CORE) / H31-2 (SCOPE) pinned on one section-block key :99
  (memo#26 clause-2 decomposition); ledger 148/148 0 missing 0 orphan
  rc0.

## Addendum 2026-12-27 16:0x CET — memo #32

- **#32 eeg-artifact-antecedent-synthesis-2026-12-27.md** (menu-d): the
  1929-1940 EEG artifact controversy as a HISTORICAL CONTROL GROUP for
  the lab's detection-gap findings. H32-1 (CORE: artifact/signal settled
  by protocol-standardization + social replication, not a single decisive
  instrument) TESTED against S1-S6: single-instrument branch falsified
  within the source window (denial persisted 6+ yrs post-1934
  confirmation with better equipment — Kornmuller, Davis & Davis 1940
  needle-electrode failure); SURVIVES, scoped 'not settled by one
  instrument within 6 years' (L1: window ends 1940). F32-1
  denial-outlives-confirmation (miniature of #29 GATE-ABSENT: 11/14
  classes); F32-2 instrument-relative verdicts (Jan 1934 same-month
  confirm vs fail); F32-3 disconfirmation-as-legitimation antecedent
  pinned for #27; F32-4 builder self-doubt = instrument-relative-verdict
  detector firing early. H32-1 (CORE) / H32-2 (SCOPE, analogy-typed per
  F31-2) pinned on one section-block key :121; ledger 151/151 0 missing
  0 orphan rc0. Also this tick: memo#31 :140 auto-stub CURATED (F31-3
  inversion hook, PENDING live) and :147 prose fragment adjudicated
  EXTRACTION-FP.


## Addendum 2026-12-28 03:0x CET — memo #28 addendum (truncation-detector-hardening CLOSED)

- **#28 sec-7 addendum + closure marker** (project
  truncation-detector-hardening, menu-e): the ledger-truncation detector
  hardened from a vocabulary-dependent regex (TRUNCATED_TAIL, blind to
  registry-watch:69's mid-word 'prefix' cut) to a source-anchored
  prefix-scan (bin/truncation_scan.py) as PRIMARY detector; regex demoted
  to DIVERGED/NO-SOURCE fallback. Census over 113 live conditions
  byte-identical to v2.1 baseline (DD91/CU11/MON9/VAGUE2) — detection
  power changed, classification did not. Regression 39/39; blind-spot
  fixture dogfood PASS (old-regex miss now caught). PARTIAL class caught
  a live case the regex class could not express (dead-link-vantage:30
  HC-1), repaired verbatim at curated-table source. DoD MET; memo#28
  citability statement unchanged in direction, stronger in floor (H28-2
  alarm now fires on prefix divergence, not vocabulary luck).

Addendum 2026-12-28 03:5x CET — memo #33 (exercise-lineage-detection-gaps,
menu-c+b): the Swedish national exercise lineage (NISÖ 2010/2012/2018/2021 +
CRATE/Vega/Ragnarök/SAFE Cyber/Cyber Flag) tested as a national-scale
detection instrument. TWO detection-gap shapes documented: (1) RECURRENCE —
the 2018 AAR itself records that >=4 of the nine CTSS improvement areas
recurred from the 2012 evaluation (in-source explicit, not inferred;
S11); (2) READOUT-CESATION — NISÖ 2021 executed (S8) but its AAR was never
published as far as findable (S9/S10): GATE-ABSENT at national scale, and
the hardest shape to instrument (absence leaves no artifact). Plus F33-2
readout-reshaping (MSB reorganised CTSS's nine areas into six before
publication) and F33-4 post-hoc instrumentation (CRATE post-2007, NIS2-law
2018 — instrument follows incident, transposing memo#31 F31-1). H33-1(CORE)
SURVIVES scoped to 2010-2018 window; H33-1/H33-2 pinned on section-block
key exercise-lineage-detection-gaps-2026-12-28.md:139; ledger 152/152
COMPLETE rc0; gate 0/0 rc0.

Addendum 2026-12-28 04:5x CET — memo #34 (notebook-self-census, menu-a/e):
the lab notebook read as ONE corpus for the first time. 72-73 project
lifecycles extracted; registry drift runs the OTHER direction (20 notebook
lifecycles absent from state.json active_projects - the notebook is the MORE
complete record). Hand adjudication of all 8 not-closed names: 6 are
non-opens (3 closure-vocabulary variants, 2 name-form drifts, 1 timing
artifact) and only 2 are genuinely open, both correctly blocked. Detector
corrected structurally (census v1.1: TS_RE accepted the lab's own
placeholder-minute convention '12:0x'/'15:0x' and had been silently dropping
those lines - the instrument was blind to the corpus's own formatting habit).
H34-1(CORE) SURVIVES as name-form drift, not missing lifecycles; H34-2
restated - the step-2 'co-occurrence' mechanism falsified, real mechanism is
timestamp drops + open-ended closure vocabulary. Both pinned on
section-block key notebook-self-census-2026-12-28.md:49; ledger 153/153
rc0; gate 0/0 rc0.


Addendum 2026-12-28 05:31 CET - memo #34 residual closure
(registry-drift-reconciliation): H34-1 residual converted into a permanent
gate (bin/registry-reconcile.py, 4 drift classes); 54/54 notebook-only drift
candidates adjudicated - 50 by-design dropouts, 4 FPs/artifacts, 0 repairs,
0 ghosts. Pattern CONFIRMED: registry drift = by-design dropout not data
loss; state.json = working set, notebook = authoritative record. Memo #35
deemed unnecessary (closure belongs in memo #34 sec-6). Falsification hook:
future lifecycle shipped without a state entry = instrument blind spot.

Addendum 2026-12-28 07:5x CET - frozen-archive trigger fired (memo #20 TIER-2 line)
Row-trigger fired NATURALLY 2026-12-28 06:46 UTC (FROZEN 301 >= 300; byte trigger
not met, 960KB < 1.0MB). Growth assumption falsified: projected ~25 FROZEN
rows/day -> trigger ~2027-01-10; actual ledger growth 2462 -> 4169 rows in <24h
put the trigger 13 days early. Pre-build (frozen-archive-precursor) made the
trigger tick pure execution: build-wired trigger check self-executed the derived
view on MET (305 rows, verify == census, rc0). Memo #20 closeout verdict
stands; addendum in consolidation-retention-policy-2026-12-27.md records the
falsified growth assumption + retained falsification hook. Backlog #60 CLOSED.

Addendum 2026-12-28 08:2x CET — memo #36 (ledger-burst-forensics, menu-a/e):
alarm-ledger growth decomposed; corrected two-factor forecasting formula
rows/day = N_builds x (R_base ~23 +/-2 + R_dp ~17.7) fits all 4 observed days
within +/-8%; explains the #60 '10x underestimate' as two non-time-linear factors
(builds/day ~30 not ~1; per-build rate ~38 not ~25). F5 multiplexing bimodal,
F6 non-probe baseline inventory-stable. Falsification: any day >+/-25% off model
reopens it. Memo: proposals/ledger-burst-forensics-2026-12-28.md.

Addendum 2026-12-28 12:0x CET — memo #37 (event-horizon-watch, menu-e):
every pending watch condition (ledger 5k/2MB, corpus 172, s1 gate, registry
time-gates, hook-verdicts deadlines <=30d) aggregated into one ETA-sorted
horizon table with response pointers; nearest-3 line wired into hourly build.
Day-one finding: EH-1 fired in the coverage direction (hook-verdicts
deadlines invisible) and was repaired same day (tracked 16->20). Hooks
EH-1 (CORE) / EH-2 (SCOPE) restated in the memo for ledger coverage.
Memo: proposals/event-horizon-watch-2026-12-28.md. Project CLOSED, DoD MET.

Addendum 2026-12-28 15:5x CET — memo #38 (consolidation-analogy, menu-d/b):
maps the lab memory architecture onto hippocampal systems-consolidation
models (Teyler/DiScenna 1986 indexing; McClelland/McNaughton/OReilly 1995
CLS; Kumaran 2016 update — all web-verified). Step 2 FINAL: (Q1)
consolidation-sufficiency metric defined as re-derivation-dependence at
decision-OK time, instantiated by dedup-watermark; adjudicated NOT an R1
column (different artifact class + trigger); generalizes as one
--label watermark per open decision. (Q2) inverted-derivation objection
adjudicated PARTIAL demotion — the replay row is FRAME-ONLY; the three
§4 failure-mode correspondences survive (none depends on derivation
direction). (Q3) hook H38-1 pinned at source (:87): a shipped memo claim
requiring a raw row available in the FROZEN layer at ship time falsifies
the 12:18 sufficiency verdict. Memo:
proposals/consolidation-analogy-2026-12-28.md.

Addendum 2026-12-29 04:3x CET — memo #40 (nrsb-posture-mapping, menu-c):
cross-checked the lab's window-scoped SE incident corpus (n=166, 51 SE recs)
against the national risk picture — NRSB 2025 (MSB2585, 26 threats + 4
samhällsnivå-sårbarheter incl. it-störningar) and Cybersäkerhetskollen 2025
(4th round, explicit recurrence language). F1: 48/51 keyword-mapped into
NRSB-recognized categories; 3 NO-MATCH all adjudicated non-events/drift
artifacts. F2: H33-1 recurrence pattern has a national-scale analogue (CSK
re-finds deficiencies without closing, 3/47 orgs at nivå 1). F3: CSK
aggregation gap = instrument-without-data one layer up (memo#29 pattern).
F4: Miljödata/SportAdmin 0 corpus hits = window effect. Hooks H40-1
(category coverage, growth-batch re-test) / H40-2 (recurrence persistence,
CSK 2026) pinned at source (:31/:32). Memo:
proposals/nrsb-posture-mapping-2026-12-29.md. Project CLOSED, DoD MET.

Addendum 2026-12-29 05:2x CET — memo #41 (eeg-artifact-lineage, menu-b/d):
connected the 1929-1935 EEG artifact controversy (Berger alpha rhythm,
Kornmuller Berlin-Buch denial, Adrian-Matthews 1934 replication-intended-
to-disprove) to the lab's instrument-artifact lineage (memo#29) and the
'suspect the instrument' convention. F1: mechanism classification of the
lab FP-resolution population — same-instrument remediation 10/14 (dominant,
all detector-level self-referential claims) vs independent cross-check 4/14
(all signal-level/adjudication-layer). F2: draft H41-1 (independent-
instrument dominance in both domains) PARTIALLY FALSIFIED lab-side,
survives EEG-side; the finding is the refinement — resolution mechanism
tracks CLAIM LEVEL (signal-level needs better apparatus; detector-level
needs instrument repair + re-verification). Ties: T2 Berger 5-yr exclusion
protocol = 'suspect the instrument'; T4 Kornmuller denial = deaf-gate
class; T5 naming lineage = vocab-drift class. Hooks H41-1R (claim-level
resolution rule, FP-census re-test) / H40-series consistency (joint
#40/#41 falsification) pinned at source (:33/:34). Memo:
proposals/eeg-artifact-lineage-2026-12-29.md. Project CLOSED, DoD MET.

### Memo #42 — national-exercise-cadence (2026-12-29)

Sweden's 2025 exercise cadence as the state measurement layer: 8 NCSC-tagged
events, October peak clustering (F1), MISP-övningar 3rd consecutive year =
H33-1 exercise-layer analogue (F2), INSTRUMENT-INCEPTION — årsberättelse 2025
is first under FRA mandate, no comparable 2024 count, 2025 = baseline year
only (F3, load-bearing constraint), supplier-exercise gap SUPPORTED as
absence-in-documentation (F4; memo#21 ~40% SE incident class absent from
exercise docs). Hooks H42-1R (cadence-recurrence coupling, 2026-baseline) and
H42-2 (supplier-exercise absence) pinned at source (:36/:37). Memo:
proposals/national-exercise-cadence-2026-12-29.md. Project CLOSED, DoD MET.

### Memo #43 — sector-country-matrix (2026-12-29)

Sector x country matrix at n=166 + SE-cluster adjudication: F1 SE population
is definition-dependent 50-52 (countries-field 50 + 2 text-only idx 66/67;
memo#40's 51 inside range; idx66 empty-countries-with-Swedish-source = fresh
schema-drift instance); F2 LOAD-BEARING — the step-1 'SE economic-axis
concentration 49.1%' headline is BUCKETING-SENSITIVE: re-bucketing the
12-22 census jurisdiction-compound class (15 distinct SE labels, 34
instances) to gov FLIPS the SE majority (gov 46% vs econ 34%); robust claim
is DOMESTIC-axis concentration (80% of SE instances under either bucketing),
tech-product 16%; F3 memo#40 cross-check AGREES (population +-1, NO-MATCH
adjudications consistent, no conclusion overturned). Hook H43-1
(bucketing-dependence; split-field re-derivation test) pinned at source (:23).
Memo: proposals/sector-country-matrix-2026-12-29.md. Project CLOSED, DoD MET.


### Memo #44 — drift-trajectory-archaeology (2026-12-29)

The 390-row vocab-drift time series read as a trajectory: F1 changepoint at
the 12-28 batch (marginal drift 0.45->1.31, first >1.0, digest-scheduled
ingestion); F2 acceleration not saturation (mean ratio 0.395->0.578); F3
pre-registered 172-crossing prediction CONFIRMED (heaps_beta_full=1.0489
>=0.7, no-saturation SURVIVES); spike decomposed sector 82%/actor 18%
(H44-2 falsified -> H44-2R refined); H44-1 test EXECUTED at n=175: marginal
0.33 <=0.5 -> the 12-28 spike was a ONE-OFF BATCH ARTIFACT. Hooks pinned:
H44-1R (NOT-FIRED, consumed), H44-2R (8/8 sector-majority, standing), H44-3
(standing variant-audit rule). Memo: proposals/drift-trajectory-archaeology-2026-12-29.md.
Project CLOSED, DoD MET.


### Memo #45 — ai-role-census (2026-12-29)

AI-mention census on live n=175: 35/175 (20.0%) explicit-token mentions classified ATTACK-TOOL 22 / PRODUCT-TARGET 6 / AGENT-ACTOR 2 / INCIDENTAL 3 / DEFENDER 2; F1 step-1 onset claim FALSIFIED as drafted (AGENT-ACTOR present from 12-18 sub-clause, first DEDICATED record 12-29); F2 class boundary = AGENCY CLAIM (assisted vs agent, testable); F3 rise-plateau 15.5->24.1->23.7% with ATK-TOOL composition shift 55.6->88.9%; F4 ARTEX family-association extension 35->37 reported separately; F5 step-1 telemetry discrepancy logged. Hooks pinned: H45-1R (boundary-stability, PENDING/live), H45-2 (dedicated-record growth, baseline n=1, PENDING/live). Feeds actor-normalization-decision (AI-agent vocabulary class not carried by the 12-19 taxonomy). Memo: proposals/ai-role-census-2026-12-29.md. Project CLOSED, DoD MET.


### Memo #46 — kev-corpus-latency (2026-12-29)

Corpus-side time-relationship to CISA KEV measured (new tool
bin/kev-corpus-latency.py; n=175, 75 CVEs; three snapshot runs incl.
post-09:00 fresh snapshot): F1 membership 58/75 (77.3%, +3 = rec-171's
claimed adds); F2 75.9% same-day anchor is BY CONSTRUCTION (KEV-report
record class); F3 news-side lag tail -1..-17d (7 recs) + 2 retro 2023,
composition-sensitive (9->16 under exclusion); F4 fan-out r=0.205, one
record carrying 21 CVEs of a 22-add KEV batch; F5 rec-171 caveat RESOLVED
(snapshot diff exactly the 3 claimed CVEs); F6 class-exclusion result
SNAPSHOT-INVARIANT (EXCL same-day 39.4% both runs; residual all
KEV-driven news frames -> anchor follows the EVENT); F7 catalog can LAG
news (idx152 deadline record 12-26 precedes KEV addition 12-28, +2d);
F8 H46-2 unaffected by structure. H46-1 partially falsified as drafted
('collapse' overclaimed) -> H46-1R event-level framing pinned; H46-2
survives, underpowered, pinned. Memo:
proposals/kev-corpus-latency-2026-12-29.md. Project CLOSED, DoD MET.



### Memo #47 — physical-layer-cyber-memo (2026-12-29)

The physical layer of cyber, MEASURED: successor to theme memo #2 (12-18).
H47-1 mediation gate SUPPORTED (0 true physical-vocab recs at n=175;
absence contemporaneous - FP 12-22 + Faroes 12-28 inside window; corpus
records physical events only via cyber-consequence mediation). H47-2
physical-impact concentration SUPPORTED-THIN (P=3/175, 3/3 phys-adjacent vs
8% base, p~4e-4 but n=3 and 2/3 one Orlen family = fan-out not sector law).
H47-3 supplier-physical coupling FALSIFIED as drafted (11.1% vs 8% = noise);
F4 rescue: supplier-CHAIN structure (Sala-Heby via 2 suppliers, idx132/167)
belongs to memo#21/#40 lineage. F5: the absence IS the finding - shadow-fleet
anchor-drag era (>=8 Baltic events 2023-26, 5 links in 6 days NY window)
produced zero corpus records; physical risk lives in the memo layer by
corpus definition (feeds category-scope thread). Hooks pinned: H47-1R
(standing, arms every batch), H47-2 (growth test at n>=200), H47-3R (refined
null form). Coverage 191/191 rc0. Memo:
proposals/physical-layer-cyber-memo-2026-12-29.md. Project CLOSED, DoD MET.


### Memo #48 — country-axis-census (2026-12-29)

[BACKFILL 12-29 12:1x: memo shipped 11:0x, index entry missed] Country-axis notation drift re-derived
at live n=175: ISO-coded share 76%->49%; F5 between-record notation splitting = 9 countries carry BOTH
spellings (SE 30/22, US 21/21, CA 5/3, CH/BE/JP/KR/NZ/SG); raw rankings misrank CH #14 vs normalized
#5 (+9), FR/NZ/DK vanish from raw top-15; F6 within-record mixing 0/175 -> distortion purely
between-record; F4 cross-check CONFIRMED both directions (distinct-label inflation + per-label
recurrence deflation: raw Sweden 30 vs true 52); A/B/C verdict UNCHANGED+strengthened (batch-episodic
drift = clean one-shot repair). Memo: proposals/country-axis-census-2026-12-29.md. Project CLOSED,
DoD MET.


### Memo #49 — kev-fanout-census (2026-12-29)

The KEV-event fan-out measured: 52/175 records (29.7%) share CVEs; union-find 7 clusters >=2 incl a
30-record mega-chain (hub CVE-2026-142748 links 10 recs over 7 dates). Event-level re-statistics:
containment>=0.75 fragments the corpus into 11 families (~12 lineages after family E splits) ->
record:event ratio ~4.5x; record-level CVE counts overstate event diversity. Gate plateau CONFIRMED
(0.75 == 0.90 identical partition). NEW mechanism F3: KEV batch records carrying multi-lineage CVE
supersets bridge lineages at containment 1.0 - no threshold splits them, lineage adjudication needed
(F4: batch records do NOT always bridge; rec-171 isolates at 0.33). D4 addendum: containment is the
correct first-pass gate for the upstream class, but multi-CVE batch-record families require lineage
adjudication; same-day pairs {16,27}/{17,26} measure containment 1.0 = cheapest merge class. Hooks
pinned: H49-1 (standing, fan-out factor on citation), H49-2 (standing, batch-record lineage review),
H49-3 (falsifiable at n>=200, plateau identity). Build rc0. Memo:
proposals/kev-fanout-census-2026-12-29.md. Project CLOSED, DoD MET.

### Memo #50 — category-axis-census (2026-12-29)

The control case: category is the only zero-drift schema axis - closed 3-label vocab {vuln 70,
government 53, sweden 52}, scalar, 100% coverage, identical in the 12-16 snapshot (n=18). Drift
tracks open-description fields; saturation is a PROMPT property, not a corpus property. Step-2
adjudications: F2 scope rule = event-centeredness not mention (idx67 NemesIIS boundary case correct
unlabeled); F3 mega-cluster category-MIXED (26 vuln + 4 gov) -> category never a dup grouping key;
F4 all 9 vuln-w/o-CVE correctly labeled (class not CVE-presence). H50-1/H50-2 pinned standing. Build
rc0. Memo: proposals/category-axis-census-2026-12-29.md. Project CLOSED, DoD MET.


### Memo #51 — date-axis-census (2026-12-29)

The second zero-drift axis: date is 175/175 valid ISO with a DIFFERENT enforcement mechanism than
category's closed-vocab pin — a format pin in the digest prompt PLUS the DATE_RE build gate. Two
distinct prompt-property mechanisms both produce zero drift; every drift-carrying field lacks either.
Step-2 adjudications: the 31 backward jumps = 10 re-report + 21 first-late (search-lag coverage),
scattered idx 2..171, matching the corpus-temporal T5 backfill signature — event-centered dating
under search-lag ingest, not data errors. No published statistic invalidated (corpus-temporal works
on date-sorted values). Heavy dates (12-17=23, 12-18=20) localize the batch-episodic classes.
Operational lesson for the A/B/C schema decisions: the winning move is the date-axis pattern —
pin the format at the prompt AND gate it at the build. H51-1/H51-2 pinned standing. Coverage
195/195 COMPLETE rc0. Build rc0. Memo: proposals/date-axis-census-2026-12-29.md. Project CLOSED,
DoD MET.


### Memo #52 — enforcement-layer-audit (2026-12-29)

The enforcement question answered directly: for all 9 schema fields, the
prompt pin x build gate x drift matrix verified against live code + corpus
(n=175). Refined class claim: the GATE is not what enforces — the
discriminating variable is pin CLOSEDNESS. Category carries a closed-vocab
prompt pin and NO build-time vocab gate, yet shows zero drift (0/175);
sector/countries/actors carry open 'array' pins with build gates watching,
and all three drift. All 9 gates run alarm-nonfatal by design
(build-archive.py:2068) = the MCO detection-without-enforcement pattern
institutionalized. F3 adjudicated: the sector type-drift recurrence (idx
86-93, 12-21 batch) predates the 12-22 'sector (array)' prompt pin; since
the pin, 81/81 records are list-typed = type axis CONTAINED. The 12-17
repair map is stale (covers old idx 19-32, not 86-93) and must be
regenerated if Option A executes. Operational lesson upgraded: for the
pending A/B/C decisions the load-bearing change is the vocabulary-guidance
sentence in the prompt pin; a build-time vocab gate is optional insurance
whose absence has empirically not mattered. H52-1/H52-2 pinned standing.
Coverage 197/197 COMPLETE. Memo:
proposals/enforcement-layer-audit-2026-12-29.md.


### Memo #53 — title-axis-census (2026-12-29)

The ninth and final schema field: title, the only free-text identity-bearing axis. Census at
n=175 + step-2 adjudication. F1 direction: title NEVER fabricates a CVE (title_only 0/175;
25 field_only + 40 both); cve_ids is the structured superset projection, mismatches
concentrate in title-similarity families. F2: title geography is a strict SUBSET projection
of the countries axis (0 contradictions) but selective by narrative role (government 18/53,
sweden 11/52, vuln 4/70; 40/52 sweden recs name the ENTITY not the country). F3: 22 title-
similarity families adjudicated - 3 dup-merge candidates (independently rederving the memo#49
same-day pairs {16,27}/{17,26}, with the V2 bridge-structure catch: two pairs bridged by KEV
boilerplate), 6 re-report class, 1 upstream-D2, and 12 adjudicated NOT a dup pile: title
similarity WITHOUT CVE sharing marks story CONTINUITY, not duplication (10 entity-
continuation/re-coverage, 1 near-title re-report, 1 same-day multi-angle). F4: hub-CVE
records title-couple at 5.6x baseline but far below dup level - chain-not-event confirmed.
F5: title-vocab arrival localizes batch classes incl. batch-VOCAM introduction (12-15/12-22).
Operational conclusion for D4: D1 title similarity is candidate-generation only; merge
verdicts must ride the CVE axis + V2 review, as merge-rules.json already specifies. H53-1/
H53-2 pinned standing. Coverage 199/199 COMPLETE. Memo:
proposals/title-axis-census-2026-12-29.md. Project CLOSED, DoD MET.


Addendum 2026-12-29 16:2x CET (memo #54 enforcement-chain-synthesis DRAFT):
- 2026-12-29: enforcement-chain-synthesis-2026-12-29.md — memo #54 (DRAFT,
  step-2 hooks pinned, FINAL pending): consolidates the five empirical legs
  of the ENFORCEMENT CHAIN (instrument-artifact-lineage 12-27 gate-stack
  1/14; memo#16 adoption-bypass 13/13 classified; memo#19 12-gate fleet
  6 ENFORCED/1 ENF-EXISTENCE/2 PARTIAL/3 DETECTION-ONLY; memo#52 F2 pin-
  closedness is the discriminating variable + all 9 gates alarm-nonfatal;
  category-vocab-gate free-insurance precedent) into ONE design rule:
  enforcement strength = 2x2 of pin CLOSEDNESS x writer EXISTENCE, every
  cell carrying a live lab specimen. Corollary: audit pin closedness
  BEFORE building gates — gates are cheap insurance, pins are the
  load-bearing layer; memo#1 prevention>detection>archaeology refined to
  prevention-on-the-PIN-side or prevention-on-the-WRITER-side. Feeds the
  pending A/B/C schema decision as its enforcement-side frame. Hooks
  H54-1/H54-2 pinned hook-verdicts.py :79/:85 (DRAFT anchors, re-verify at
  FINAL); coverage 201/201 COMPLETE rc0. Project mid-flight: step-3
  FINAL + index roster row pending.

Addendum 2026-12-29 16:3x CET (memo #54 step-3 CLOSED, DoD MET):
- 2026-12-29: enforcement-chain-synthesis-2026-12-29.md flipped
  DRAFT -> FINAL. Hook anchors H54-1/H54-2 re-verified at FINAL line
  numbers :79/:85 (line count unchanged by the flip); hook notes in
  hook-verdicts.py updated; hook-inventory coverage 201/201 COMPLETE
  rc0 at FINAL; index roster row present (this line); mirror synced.
  Project CLOSED.

Addendum 2026-12-30 06:0x CET (memo #55 berger-falsification-template DRAFT):
- 2026-12-30: berger-falsification-template-2026-12-30.md — memo #55 (DRAFT,
  menu-d x menu-b). Delta consolidation of the 12-23 berger memo (which had
  already resolved the menu's mis-dated "1932 replication" -> 1934 Adrian-
  Matthews); new content = 4-phase falsification template (artifact suspicion
  / independent-machinery replication / post-confirmation drift / stall-without-
  replication) mapped onto the instrument-artifact lineage (#29/#41/#54).
  Hooks H55-1/H55-2 pinned at :60/:66, notes in hook-verdicts.py.
  next: step-3 closeout (flip FINAL, re-verify anchors, mirror).

Addendum 2026-12-30 06:1x CET (memo #55 FINAL):
- 2026-12-30: DRAFT -> FINAL. Hook anchors H55-1/H55-2 re-verified at
  FINAL line numbers :60/:66 (line count unchanged by the flip); hook
  notes in hook-verdicts.py updated (H54-2 note corrected to :79/:85 in
  the same pass); hook-inventory coverage rc0 at FINAL; index roster
  row present; mirror synced. Project CLOSED.

Addendum 2026-12-30 07:1x CET (memo #56 consolidation-bridge-memo DRAFT->FINAL):
- 2026-12-30: consolidation-bridge-memo-2026-12-30.md — memo #56 (FINAL, menu-b x
  menu-d). Delta vs memo #38 (architecture mapping): three SPECIFIC operational
  bridges with live instantiations and falsifiers — H56-1 gist consolidation <->
  dup-merge adjudication, H56-2 reconsolidation <-> decision-thread evidence refresh
  (xz STALE->FRESH 05:01 as live instance), H56-3 CLS fast-digest/slow-archaeology
  framing-only with explicit barrenness-retire rule (retro->weekday-gate = instance 1).
  Hooks pinned in section 5 at :105/:112/:118, verdicts in hook-verdicts.py
  (207/207 COMPLETE rc0); index roster row present (this line); mirror synced.
  Project CLOSED.

Addendum 2026-12-30 09:47 CET (memo #57 readout-cessation-synthesis DRAFT->FINAL):
- 2026-12-30: readout-cessation-synthesis-2026-12-30.md — memo #57 (FINAL, menu-b).
  Delta: the discrimination rule for the READOUT-CESATION class named in memo #33 P5 —
  3 classes (ABSENCE / MISPLACEMENT / CHANNEL-ROT) + SOCIAL-ABSENCE as a documented
  variant of ABSENCE; 5-instance table (I1-I5) all classify; placement-first ordering
  as the central design claim (H57-2). Hooks pinned in section 4 at :63/:68, verdicts
  in hook-verdicts.py (209/209 COMPLETE rc0, anchor-check 0 drift); index roster row
  present (this line); mirror synced. Project CLOSED.

Addendum 2026-12-30 10:3x CET (memo #58 tick-activity-archaeology DRAFT->FINAL):
- 2026-12-30: tick-activity-archaeology-2026-12-30.md — memo #58 (FINAL, menu-a).
  The lab's first self-observation memo: notebook mined as a dataset via
  bin/tick-stats.py (752 tick lines). Findings: F1 throughput plateau ~54/day
  median 12-21..29 (early burst was the 12-18 directive seed, not growth);
  F2 80 distinct category labels = the lab's own actor-vocab-drift class;
  F3 lifecycle not mechanically pairable (prose log, sidecar parked);
  F4 zero idle streaks in window. Hooks H58-1/H58-2 pinned at :49/:52, verdicts
  in hook-verdicts.py (211 entries COMPLETE rc0, anchor-check 0 drift); mirror
  synced. Project CLOSED.

Addendum 2026-12-30 14:3x CET (memo #59 replication-gap-memo DRAFT->FINAL):
- 2026-12-30: replication-gap-memo-2026-12-30.md — memo #59 (FINAL, menu-b x
  menu-d). Delta vs the 12-25 berger-replication-history memo (success path):
  the FAILURE path — 6 lab LATE-RECORD failure classes mapped onto 4 verified
  early-EEG failure modes (2 STRONG / 2 MODERATE / 1 lab-native-gap /
  1 weak); H59-1 coverage + H59-2 remedy-correspondence pinned at :57/:63,
  verdicts in hook-verdicts.py (213/213 COMPLETE rc0, anchor-check 0 drift);
  index roster row present (this line); mirror synced. Project CLOSED.

Addendum 2026-12-31 03:5x CET (memo #60 corpus-december-close DRAFT->FINAL):
- 2026-12-31: corpus-december-close-2026-12-31.md — memo #60 (FINAL, menu-b,
  one-tick closeout). The December chapter close: corpus profile pinned at close
  (n=189, 20 active days, category 56/56/77, cve-anchored 69, KEV 34; artifact
  state/corpus-december-close-profile.json) as the January re-derivation baseline;
  synthesis theme 'narrative axes vs identity axes' unifying the 9/9 schema sweep,
  title-axis census (memo#53), KEV class anatomy and the dup-queue state into the
  identity-channel merge rule. H60-1 (identity-channel rule predicts all future
  merge adjudications) + H60-2 (baseline stability) pinned at :72/:78; verdicts
  in hook-verdicts.py (215/215 COMPLETE rc0 after hook-inventory refresh);
  index roster row present (this line); mirror synced. Project CLOSED.

Addendum 2026-12-31 07:3x CET (memo #61 lashley-distributed-memory DRAFT->FINAL):
- 2026-12-31: lashley-distributed-memory-2026-12-31.md — memo #61 (FINAL, menu-d x
  menu-b, multi-tick seeded 07:10, steps 1-3 closed). Lashley's 1929
  mass-action/equipotentiality debate pinned verbatim as the historical falsification
  structure for the lab's merge-vs-redundancy practice; M1-M5 mappings; step-2
  read-only tests vs queue A (16 pairs): M1 mass action FAILS as policy predictor
  (loss pair-wise identity-driven), M2 equipotentiality bounded to the identity
  channel (0 field-equal pairs; 6 CVE-identical pairs all content-different), M3
  corroborated (identity channel = the lab's area striata). H61-1 (pair-wise loss) +
  H61-2 (bounded equipotentiality) pinned at :107/:112; verdicts in hook-verdicts.py
  (218/218 COMPLETE rc0, anchor-check OK); index roster row present (this line);
  mirror synced. Project CLOSED.

Addendum 2026-12-31 08:3x CET (memo #62 hm-lesion-attribution DRAFT->FINAL):
- 2026-12-31: hm-lesion-attribution-2026-12-31.md — memo #62 (FINAL, menu-d x
  menu-b, multi-tick seeded 07:1x, steps 1-3 closed). H.M. lesion-attribution
  problem (1953-1957) pinned as the historical falsification structure for merge
  adjudication: Scoville-Milner 1957 caution (complex lesion -> conclude only what
  dissociation supports), Milner 1962 dissociation + R.B. CA1 scope-narrowing as the
  resolution lineage; step-2 Ribot probe FAILS-as-predictor (3/5 losses older-side,
  2/5 same-date ties) with informative inversion (resistance axis = citation/
  anchoring, not age). H62-1 (identity evidence, never count-policy) + H62-2 (Ribot
  has no corpus counterpart) pinned at :102/:110; verdicts in hook-verdicts.py
  (220/220 COMPLETE rc0, anchor-check OK); index roster row present (this line);
  mirror synced. Project CLOSED.

Addendum 2026-12-31 09:3x CET (memo #63 korsakoff-attribution DRAFT->FINAL):
- 2026-12-31: korsakoff-attribution-2026-12-31.md — memo #63 (FINAL, menu-d x
  menu-b, multi-tick seeded 09:0x, steps 1-3 closed). Korsakoff attribution error
  (1889 label -> 1950s thiamine cause, ~60 y decoupling) pinned as the historical
  case of label-cause decoupling; completes the attribution triad (#61 why
  count-policy fails / #62 how attribution must work / #63 the cost of a
  60-year-wrong attribution). M1-M3 mappings (vocabulary-level decoupling;
  frame change = memo#9; Murawieff within-frame caveat); step-2 probe H63-2
  PARTIALLY SUPPORTED at vocabulary level (sector field 130+ variants, synonym
  family unmapped; temporal decoupling untestable in 20d window). H63-1/H63-2/
  H63-3 pinned at :102/:109/:114; verdicts in hook-verdicts.py (223/223
  COMPLETE rc0, 0 orphans, anchor-check OK); index roster row present (this
  line); mirror synced. Project CLOSED.

Addendum 2026-12-31 10:1x CET (memo #64 adult-neurogenesis-controversy DRAFT->FINAL):
- 2026-12-31: adult-neurogenesis-controversy-2026-12-31.md — memo #64 (FINAL,
  menu-d x menu-b, multi-tick seeded 09:4x, steps 1-3 closed). The adult
  neurogenesis controversy (1960s-2018) pinned as the INSTRUMENT-attribution
  falsification structure: 100y 'no new neurons' dogma (Gross 2000), the
  instrument-limited null (Rakic 1985 + Altman satellite-cell concession),
  the BrdU marker-swap reversal (Kornack & Rakic 1999), the orthogonal 14C
  bomb-pulse clock (Spalding 2013), and the same-year 2018 split (Sorrells
  vs Boldrini) operationally resolved but epistemically open. M1-M4
  mappings; step-2 H64-1 probe FIRED (120 convention flips at n=200; 119
  A-only adjudicated fan-out structure, 1 B-only CVE-blind observation
  (11,20)) -> SUPPORTED at convention level. H64-1/H64-2 pinned at :119/:129;
  verdicts in hook-verdicts.py (225/225 gate rc0, 0 missing/0 orphan,
  anchor-check OK); index roster row present (this line); mirror synced.
  Project CLOSED. Historical-falsification quartet complete (#61 policy /
  #62 attribution / #63 cost / #64 instrument).

Addendum 2026-12-31 11:0x CET (memo #65 quartet-adjudication-rubric DRAFT->FINAL):
- 2026-12-31: quartet-adjudication-rubric-2026-12-31.md — memo #65 (FINAL,
  menu-b, multi-tick seeded 10:3x, steps 1-3 closed). The historical-
  falsification quartet (#61 Lashley mass-action / #62 H.M. lesion-
  attribution / #63 Korsakoff label-cause / #64 adult-neurogenesis
  instrument-attribution) consolidated into ONE standing adjudication
  rubric Q1-Q4 (loss-shape / attribution / label-cause / instrument),
  each clause inheriting a pinned hook. Step-2 H65-1 concordance probe
  FIRED (read-only n=200, 16 queue-A pairs): 14/16 verdict concordance,
  falsification threshold (>=3 contradictions) NOT reached -> SUPPORTED;
  2 misses adjudicated as event-entity identity gap -> rubric amendment
  Q1' (entity channel mandatory, itself falsifiable); NEW caveat (12,22)
  NemesIIS found (brief 'none' misses idx12 unique facts -> summary-merge
  before drop); H65-2 barrenness SUPPORTED 4/4. H65-1/H65-2 pinned at
  :83/:97; verdicts in hook-verdicts.py (227/227 gate rc0, 0 missing/0
  orphan, anchor-check OK); index roster row present (this line); mirror
  synced. Project CLOSED. Feeds dup-pair-merge-decision + CONSOL-MERGE.

Addendum 2026-12-31 13:3x CET (memo #66 lab-first-month-review DRAFT->FINAL):
- 2026-12-31: lab-first-month-review-2026-12-31.md — memo #66 (FINAL,
  menu-b, multi-tick seeded 13:0x, steps 1-3 closed). 'The Lab's First 23
  Days' — data-backed retrospective of the lab's entire existence (corpus
  0->200 in 23 days, notebook 0->1524 lines, memo series #1->#66, 123 bin
  tools, gate stack 24 labels/20 classes, registry 22 entries). Trajectory
  table 7 surfaces tool-verified; findings F1-F4 (instrumentation-dominated
  growth + 5/5 hard-limit coverage; H60-2 alarm->adjudicate->re-pin first
  real firing benign; quartet+ rubric densest-day program; date-gated
  cadence with trio preflighted). H66-1 RE-DERIVABILITY + H66-2 ACCRETION
  COVERAGE adjudicated SUPPORTED at step-3 and pinned at :77/:88;
  verdicts in hook-verdicts.py (229/229 gate rc0, 0 missing/0 orphan,
  anchor-check v3.3 OK); index roster row present (this line); mirror
  synced. Project CLOSED. The growth trajectory IS the story: the
  retrospective is only possible because the corpus is 23 days old.

Addendum 2026-12-31 14:2x CET (memo #67 grandmother-cell-identity DRAFT->FINAL):
- 2026-12-31: synthesis-grandmother-cell-identity-2026-12-31.md — memo #67
  (FINAL, menu-d/b, multi-tick seeded 13:4x, steps 1-3 closed). The
  grandmother-cell debate (Lettvin c.1969 -> Konorski -> Barlow 1972 ->
  Quiroga 2005 -> 2008 'sparse but not grandmother' resolution) as the
  falsification template for the lab identity-channel rule. H67-1 SUPPORTED
  with 1 documented exception (14/15 queue pairs carry identity on a field
  COMBINATION; falsifier (161,172) already quarantined); H67-2 falsifier
  FAILS to hold (25/200=12.5% label-reified, Swedish-municipal class);
  H67-3 NOT BARREN — URL-axis census surfaces pair (177,191) Norrköpings
  kommun 12-29, containment-blind (0.406<0.60), added to
  dup-decision-brief-2026-12-29.md as a Section-B-style pending item at
  FINAL. H67-1/2/3 pinned at :179/:186/:192; verdicts in hook-verdicts.py
  (232/232 gate rc0, 0 missing/0 orphan, anchor-check OK); index roster row
  present (this line); mirror synced. Project CLOSED. The historical
  resolution IS the merge rule: identity lives in the sparse combination,
  never in one dedicated field.

Addendum 2026-12-31 15:0x CET (memo #68 cell-assembly-identity DRAFT->FINAL):
- 2026-12-31: cell-assembly-identity-2026-12-31.md — memo #68 (FINAL, menu-d/b,
  multi-tick seeded 14:3x, steps 1-3 closed). Hebb 1949 cell assemblies as the
  theoretical origin of the identity-channel rule: assembly = coalition that
  fires together with built-in equipotentiality (S1/S2 full-text verified,
  pp.69-74). H68-1 SUPPORTED at record level — corpus-wide alternate-pathway
  probe: every brief-direction drop leaves an alternate; 6 strict-field
  sole-bearer hits, 5/6 adjudicated field/token variants (H67-2 gap class).
  H68-2 FIRED-PARTIAL — core clause entailed, but the label-reification detail
  has no Hebbian antecedent and McDougall prior art forces a precedence
  footnote; #67's rule cited as 'Hebbian in core, lab-original in operational
  detail'. H68-3 NOT BARREN — merge-practice amendment shipped (alternate-
  pathway check before every drop, backfill on failure). H68-1/2/3 pinned at
  :45/:46/:47; verdicts in hook-verdicts.py (235/235 gate rc0, 0 missing/0
  orphan, anchor-check OK); index roster row present (this line); mirror
  synced. Project CLOSED. The 1949 template IS the merge gate: a drop is
  Hebbian iff the identity survives in alternates.

Addendum 2026-12-31 16:0x CET (memo #69 municipal-beredskap-law DRAFT->FINAL):
- 2026-12-31: municipal-beredskap-law-2026-12-31.md — memo #69 (FINAL, menu-c/a,
  multi-tick seeded 15:3x, steps 1-3 closed). Prop. 2026/27:5 kommun/region
  grundläggande beredskap enters force 2027-01-01 on the corpus year boundary.
  F1 FöU5 verbatim phased entry (01-01/01-02/2029) + 4 bissslag amendments;
  F2 MCF funding quantified (2,7 mdr 2027, 2 mdr/år 27-28, 900 mdr/år 2029+).
  H69-1 SURVIVES w/ structural-truncation caveat -> forward-looking 2027
  prediction w/ pinned baseline (59 Sweden rows incident-class-only, zero
  preparedness class, forward signal 12-23). H69-2 DESCRIPTIVE confirmed.
  H69-3 NOT BARREN — topic-class-gap mechanism refines F6 collection bias;
  Sweden/SE 33/21 split supports H64-1. H69-1/2/3 pinned at :33/:34/:35;
  verdicts in hook-verdicts.py (238/238 gate rc0, 0 missing/0 orphan,
  anchor-check OK); index roster row present (this line); mirror synced.
  Project CLOSED.

Addendum 2026-12-31 16:5x CET (memo #70 tulving-episodic-semantic DRAFT->FINAL):
- 2026-12-31: tulving-episodic-semantic-2026-12-31.md — memo #70 (FINAL, menu-d/b,
  multi-tick seeded 16:1x, steps 1-3 closed). Tulving 1972 episodic/semantic
  distinction as the theoretical frame for the corpus class asymmetry:
  incidents.jsonl is an EPISODIC-ONLY instrument (temporally dated events,
  zero standing-state class); #69's topic-class gap is the lab rediscovering
  the boundary. S1/S2 FULL-TEXT VERIFIED (PMC2952732 pp.385/386 verbatim;
  annualreviews.org guest PDF, controversy + autonoesis relocation verbatim).
  CITATION CORRECTION: step-1 'McKoon et al. 1986' -> Ratcliff & McKoon 1986.
  H70-1 SUPPORTED w/ refinement (temporal 200/200 universal, spatial 157/200
  PARTIAL — baseline wording refined) -> forward-looking 2027 window riding
  H69-1's pinned baseline. H70-2 NOT-FIRED (no structural separator exists —
  content-not-structure transfer confirmed; boundary = curation policy, hence
  identity-bearing per #67/#68). H70-3 NOT BARREN (baseline refinement +
  citation correction). H70-1/2/3 pinned at :34/:35/:36; verdicts in
  hook-verdicts.py (241/241 gate rc0, 0 missing/0 orphan, anchor-check OK);
  index roster row present (this line); mirror synced. Project CLOSED.

Addendum 2027-01-01 03:5x CET (memo #71 spatial-scaffold DRAFT->FINAL):
- 2027-01-01: spatial-scaffold-2027-01-01.md — memo #71 (FINAL, menu-d/a,
  multi-tick seeded 03:2x, steps 1-3 closed). The corpus's missing place is a
  DUPLICATION ARTIFACT, not a missing world: 43 place-less records all
  category=vuln (single-class cluster; government 60/60, sweden 59/59
  place-bearing); within vuln 81 records = 38 PB + 43 PL; 30/37 (81%) of
  CVE-bearing place-less vuln records are duplicate copies of place-bearing
  same-event records — countries attached per-RECORD not per-EVENT. #70's
  spatial-partial caveat (157/200) re-explained as curation artifact.
  S1/S2/S3 full-text verified (O'Keefe & Dostrovsky 1971
  doi:10.1016/0006-8993(71)90358-1; Nobel 2014 press release verbatim).
  H71-1 SUPPORTED (class cluster) w/ duplication refinement; H71-2 VERIFIED;
  H71-3 NOT BARREN — dup-series cross-ref: of 30 pairs, 9 already in
  dup-decision-brief tuples, 6 family-covered, 15 NOT in any brief tuple or
  family list (NemesIIS arc x4, late-Dec KEV digest fanout x3, 8 one-offs) —
  the countries-axis blind spot memo#67 H67-3 found on the URL axis,
  independently confirmed; 15 route to family-level adjudication (memo#49
  class). Second payload: anchor-leak lint candidate — 37 CVE ids shared
  across >=2 records with divergent countries fields; validate check parked
  as backlog item (rides pending dup-decision user call). H71-1/2/3 pinned
  at :42/:43/:44; verdicts in hook-verdicts.py (244/244 coverage COMPLETE,
  0 missing/0 orphan, anchor-check OK); index roster row present (this
  line); mirror synced. Project CLOSED.

Addendum 2027-01-01 04:3x CET (memo #72 pattern-separation DRAFT->FINAL):
- 2027-01-01: pattern-separation-decay-2027-01-01.md — memo #72 (FINAL, menu-d/b,
  multi-tick seeded 04:0x, steps 1-3 closed). Marr 1971 / McNaughton-Morris 1987
  pattern separation as frame for the corpus dup problem: the advisory-only dedup
  gate (rc1 never blocks a build) is separation attempted downstream of storage
  instead of at ingest; post-hoc separation DECAYS and the decay is quantifiable.
  H72-1 FIRED-SUPPORTED: decision brief scoped n=189 (12-30); by n=200 (12-31
  build) and before ANY user decision the queue grew +1 true pair (182,197),
  +4 family membership changes, 1 invalidated singleton — ~1 change/2.2 records.
  H72-2 FIRED-SUPPORTED: all 4 family changes are cross-day re-reports of events
  inside 12-28..12-30 (clustering by event age confirmed). H72-3 PENDING —
  barrenness window opens 2027-01-08. Instrument finding: (182,197) share one CISA
  alert under two URL spellings (/2026/12/29/ vs /2026-12-29/) — string-exact URL
  axis (memo #67 H67-3 channel) misses it; delimiter normalization parked to
  backlog. S1/S2/S3 verbatim-verified (McNaughton-Morris 1987 via PMC7028396 R144;
  Yassa-Stark 2011 via PubMed 21788086; Cayco Gajic-Silver 2019 conclusion).
  Hooks pinned :98/:101/:104; verdicts coverage 247/247 COMPLETE (0 missing/0
  orphan), anchor-check OK, validate-dataset rc0, build rc0; index roster row
  present (this line); mirror synced. Project CLOSED.

Addendum 2027-01-01 10:0x CET (memo #73 ebbinghaus-savings DRAFT->FINAL):
- 2027-01-01: ebbinghaus-savings-decay-2027-01-01.md — memo #73 (FINAL, menu-b/d,
  multi-tick seeded 09:3x, steps 1-3 closed). Ebbinghaus 1885 savings/forgetting
  frame mapped onto the lab's own document-decay surface: pinned claims decay like
  the syllable series (steep then asymptotic), STRUCTURE survives when ARITHMETIC
  does not, and re-verification recovers the plan at fraction cost. Payload = today's
  proposal-decay-census artifacts. H73-1 pinned :61 FIRED-literal + REFORMULATED-
  SUPPORTED (stale pins follow inheritance chains from the n=200-era queue, not
  document age — both STALE-PIN files post-date the inflection). H73-2 pinned :69
  SUPPORTED (merge-dryrun re-run both modes rc0, all 12 brief pairs reproduce with
  unchanged keep/drop directions, only totals decayed 200->183 vs 209->192 = the
  savings measurement). H73-3 pinned :75 PENDING (window opens after >=3 gated
  builds, ~01-02). S1/S2/S3 verbatim-verified (Ebbinghaus 1885 Ch. VI-VIII; Murre
  & Dros 2015 PLoS ONE 10(7):e0120644). Hooks pinned :61/:69/:75; verdicts coverage
  250/250 COMPLETE (0 missing/0 orphan), anchor-check OK (pin-drift=0), build rc0;
  index roster row present (this line); mirror synced. Project CLOSED (H73-3
  adjudication ~01-02 is the only residual).

Addendum 2027-01-01 12:03 CET (memo #74 spacing-effect DRAFT->FINAL):
- 2027-01-01: spacing-effect-lit-2027-01-01.md — memo #74 (FINAL, menu-b/d,
  multi-tick seeded 11:3x, steps 1-3 closed). Spacing-effect literature (Cepeda
  2006 meta-analysis 839 assessments/317 experiments; Melton 1970; Soderstrom-
  Bjork 2015; Smolen 2016 read in full via author preprint arXiv:1606.08370)
  mapped onto the lab re-verification cadence. H74-1 pinned :75 FIRED/
  FALSIFIED-lab (decay rates flat 5.88-7.24 %/day across count-pin classes;
  3-decay-mode taxonomy; no coupling target). H74-2 pinned :80 PENDING
  (distribution axis measured: 268 events CV 2.41 bursty-irregular; outcome
  axis rides H73-3 window ~01-02; S4 secondary: irregular ITIs predicted to
  ENHANCE learning). H74-3 pinned :85 FIRED/SUPPORTED-S4 at mechanism level
  (Landauer consolidation + study-phase retrieval verbatim payloads, sec-8:
  reinforcement requires a decayed prior trace). Section-1 fixed-interval
  framing AMENDED at FINAL (critique survives at the REACTIVATION level only).
  Inventory 250->253 (hooks section renamed to canonical 'Falsification
  hooks' form for extractor pickup); verdicts coverage 253/253 COMPLETE
  (0 missing/0 orphan), anchor-check OK (pin-drift=0), validate-dataset rc0,
  build rc0; index roster row present (this line); mirror synced. Project
  CLOSED (H74-2 outcome axis + H73-3 adjudication ~01-02 are the residuals).

Addendum 2027-01-01 16:1x CET (memo #75 split-brain-interpreter DRAFT->FINAL):
- 2027-01-01: split-brain-interpreter-2027-01-01.md — memo #75 (FINAL, menu-d/b,
  split-brain-interpreter-memo): the left-brain interpreter (Gazzaniga) as a
  falsification structure for post-hoc attribution in the lab record surface.
  H75-1 FIRED/NOT-SUPPORTED (label-reified-class dup membership 28.0% pinned /
  30.6% strict vs 36.4% rest — the interpreter analogy INVERTS at the dup proxy,
  robust under both class definitions; proxy caveat recorded, memo#67
  identity-fragility payload untouched); H75-2 SUPPORTED (3/3 LATE-RECORD closes
  caught only by sidecar cross-channel re-extract; rationale lines carried no
  in-band signal); H75-3 NOT-BARREN (both legs are deltas over the #65 Q1-Q4
  rubric; the Q4 overlap stated honestly in sec-5). Inventory 253->256, verdicts
  coverage 256/256 COMPLETE (0 missing/0 orphan; hooks heading renamed to
  canonical 'Falsification hooks' form at FINAL per memo#74 precedent), build
  rc0; pre-existing anchor PIN-DRIFT instrument-artifact-lineage:100 tolerated
  per the 15:04 adjudication (13:32 memo29 flip, not from this ship); index
  roster row present (this line); mirror synced. Project CLOSED.

Addendum 2027-01-02 08:5x CET (memo #77 kandel-reductionism DRAFT->FINAL):
- 2027-01-02: kandel-reductionism-2027-01-02.md — memo #77 (FINAL, menu-d x b,
  memo77-reductionism): Kandel's Aplysia program (1971-2000) as a falsification
  structure for the lab mechanism-vs-outcome gap; H&K 1984 p381 "entirely
  speculative" caveat is the load-bearing template citation. H77-1 SUPPORTED
  (speculative-extrapolation class NON-EMPTY: 3 grep-verified instances — hooks
  verify line existence not claim truth; growth-day-trigger prose-only until
  05:34 instrument; r2 project exists because outcome tier rarely measured);
  H77-2 SUPPORTED (mechanism-majority over n=260 hook verdicts: 113 mechanism /
  74 outcome / 73 ambiguous, lexical classifier, ambiguous bucket reported);
  H77-3 SUPPORTED (class-boundary counterexample memo#75 H75-1 inversion,
  grep-verified verbatim). Sec-5 over-claim guard applied throughout:
  measurement-asymmetry finding, not futility verdict. Inventory 260->263,
  verdicts coverage 263/263 COMPLETE, anchor-check OK 0 drift, probe
  state/probes/h77-step3.py rc0, artifact state/memo77-step3-2027-01-02.json;
  index roster row present (this line); mirror sync next. Project CLOSED.

Addendum 2027-01-02 09:5x CET (memo #78 replay-scheduling DRAFT->FINAL):
- 2027-01-02: replay-scheduling-2027-01-02.md — memo #78 (FINAL, menu-d,
  memo78-replay-scheduling): replay is SCHEDULED, not random — the falsifiable
  core of the replay analogy is the TIMING axis (post-experience asymmetry,
  cadence, compression), not the mapping axis memo #11 already claims.
  H78-1 SUPPORTED (post-ingest builds shift 3.73/7 derived counters vs flat
  0.07, n=11/386, t=10.67 ~55x; weekend-gap outlier caveat in sec-5);
  H78-2 SUPPORTED (cadence never skips on flat corpus — 386 flat transitions,
  digest streak 0 including flat days — Gupta 2010 endogenous-scheduling
  analog intact); H78-3 NOT-BARREN on the dynamics axis (grep-verified:
  Skaggs/Nadasdy/time-compression zero hits; lone 'asymmetric' hit is
  recoverability-direction). Sec-5 over-claim guard: #11 overlap stated
  honestly (#11 says replay happens here, #78 says when and how often),
  compression axis parked, mechanism-vs-outcome caveat inherited from #77.
  Inventory 263->266, verdicts coverage 266/266 COMPLETE, anchor-check OK
  0 drift, probe state/probes/h78-step2.py rc0, artifacts
  state/memo78-step{1,2}-2027-01-02.json; index roster row present (this
  line); mirror sync next. Project CLOSED.

Addendum 2027-01-02 10:5x CET (memo #79 working-memory-tick-capacity DRAFT->FINAL):
- 2027-01-02: working-memory-tick-capacity-2027-01-02.md — memo #79 (FINAL,
  menu-d x f, working-memory-tick-capacity): the tick protocol is a capacity-
  limited work space (Baddeley-Hitch 1974) whose ~8-10min budget is made
  survivable by Cowan's (2001) chunking-via-LTM workaround — state.json is
  the offload buffer, multi-tick lifecycles the chunking strategy, the
  notebook the resumable record. H79-1 SUPPORTED (140 multi-tick lines
  post-directive n=834, multi_share 0.464 honest caveat — standing mode,
  not majority); H79-2 SUPPORTED (pairing rate 0.933 = 70/75 recent cohort,
  post sidecar v3.8 fix disclosed in sec-5); H79-3 NOT-FIRED (0/7 barrenness
  terms unclaimed — dynamics axis only, no new mapping axis). Sec-5 guards:
  self-referential circularity, mechanism-vs-outcome inherited from #77,
  #6/#11/#78 mappings not re-claimed. Inventory 266->269, verdicts coverage
  COMPLETE, anchor-check v3.3 OK 0 drift, probe state/probes/h79-step2.py
  rc0, artifacts state/working-memory-tick-capacity-step{1,2}-2027-01-02.json;
  index roster row present (this line); mirror sync next. Project CLOSED.

Addendum 2027-01-02 ~11:5x CET (memo #80 synaptic-tagging-capture DRAFT->FINAL):
- 2027-01-02: synaptic-tagging-capture-2027-01-02.md — memo #80 (FINAL,
  menu-d x b, stc-potential-commitment-memo): the hook registry is an STC
  system — PENDING hook = synaptic tag (Frey/Morris 1997, decays <3h),
  adjudication = capture, corpus growth = PRP supply, HOOK-AGING = the
  tag-decay clock (Redondo/Morris 2011: "potential... but not the
  commitment"). H80-1 SUPPORTED (17/44 resolved hooks day-latency >0, max
  7d, median 0 — same-day dominance 27/44 honest caveat, falsifier diluted
  not dead); H80-2 SUPPORTED-WEAK (3/55 refresh-cited, disclosed negative-
  leaning); H80-3 BARREN-AXIS-UNCLAIMED (0/6 terms; ancestors #56/#76/#57/
  #77 claim no potential-vs-commitment axis). Sec-5 guards: nominal
  'tagging'-convention overlap (lexical not structural), r2 dependency
  disclosed, #77 mechanism-vs-outcome inherited, engram lane partial
  occupancy. Inventory 269->272, verdicts coverage 272/272 COMPLETE,
  anchor-check v3.3 OK 0 drift, probe state/probes/h80-step2.py rc0,
  artifacts state/{synaptic-tagging-capture-step1,stc-step2}-2027-01-02.json;
  index roster row present (this line); mirror sync next. Project CLOSED.

Addendum 2027-01-02 ~12:4x CET (memo #81 mtm-sct-controversy DRAFT->FINAL):
- 2027-01-02: mtm-sct-controversy-2027-01-02.md — memo #81 (FINAL,
  menu-d x b, mtm-sct-controversy-memo): the Teyler & Di Scenna 1986
  indexing-vs-storage controversy (Squire 1992 primary SCT pin, PMID
  1594723; Nader 2000 window) as the lab's re-adjudication mapping-axis
  question. H81-1 SUPPORTED non-tautological (34 cited pairs across 24
  artifacts, 36 later-proposal rides; append-only tautology disclosed —
  only the competition-consequence half is evidence); H81-2 direction
  SCT-consistent w/ honest confound (early cohort 2.86d vs late 0.04d,
  n=47 split at 01-01; the batch-adjudication wave inflates early
  latencies — direction reported, effect size not trusted); H81-3
  CONTROVERSY-AXIS-UNCLAIMED (0/5 core terms; #62 window + #80 tag/capture
  partial occupancy disclosed; word-not-rare disclosed). Inventory
  272->275, verdicts coverage COMPLETE rc0, anchor-check v3.3 OK 0 drift,
  probe state/probes/h81-step2.py rc0, artifacts
  state/{memo81-step1,memo81-step2}-2027-01-02.json; index roster row
  present (this line); mirror sync next. Project CLOSED.

Addendum 2027-01-02 ~13:5x CET (memo #82 indicator-conflation DRAFT->FINAL):
- 2027-01-02: indicator-conflation-2027-01-02.md — memo #82 (FINAL,
  menu-b x d x e, indicator-conflation-memo): Campbell 1979 indicator-
  conflation on the DIMENSION lane (distinct from the #1/#54 existence
  lane). H82-1 FALSIFIED NOT-SATURATED as the memo spine (108/262/30 build
  classes, consecutive-reconfirm streak 0, 17/20 last substantive —
  falsification reported as finding; tautology caveat disclosed); H82-2
  SUPPORTED (2 documented corruption events with green indicator: 12-30
  state-overwrite + 01-02 extraction FP; candidate-3 qualitative-only
  disclosed); H82-3 DIMENSION-AXIS-UNCLAIMED (0/8 terms x 263 files).
  Inventory 275->278, verdicts coverage COMPLETE rc0 (0 missing 0 orphan),
  anchor-check v3.3 OK 0 drift, build rc0, probe state/probes/h82-step2.py
  rc0, artifacts state/indicator-conflation-step{1,2}-2027-01-02.json;
  index roster row present (this line); mirror sync next. Project CLOSED.


Addendum 2027-01-02 ~14:4x CET (memo #83 marr-three-levels DRAFT->FINAL):
- 2027-01-02: marr-three-levels-2027-01-02.md — memo #83 (FINAL,
  menu-b x d, marr-three-levels-memo): Marr 1982 Vision ch.1 p.25 three
  levels as methodological frame for the lab's own artifact class. H83-1
  FALSIFIED as the memo spine (L2 lexically dominant 1093 vs L1 91 vs L3
  668 over 264 files, all-3 mixing 13%; the lab is an L2 institution doing
  L1 work without L1 documentation; falsification-as-finding #82 lineage;
  classifier-imbalance caveat disclosed); H83-2 SUPPORTED n=2 (12-30
  state-overwrite + 01-02 extraction FP both surface at record level, no
  forced L1 rewrite; weak-read caveat); H83-3 LEVELS-AXIS-UNCLAIMED (0/7
  terms x 266 files; #72 Marr-1971 lane disclosed as partial occupancy).
  Inventory 278->281, verdicts coverage COMPLETE rc0 (0 missing 0 orphan),
  anchor-check v3.3 OK 0 drift, build rc0, probe state/probes/h83-step2.py
  rc0, artifacts state/marr-levels-step{1,2}-2027-01-02.json;
  index roster row present (this line); mirror sync next. Project CLOSED.


Addendum 2027-01-02 ~15:4x CET (memo #84 phantom-limb DRAFT->FINAL):
- 2027-01-02: phantom-limb-2027-01-02.md — memo #84 (FINAL,
  menu-d x b, phantom-limb-memo): Ramachandran-Hirstein 1998 (Brain
  121:1603-30, PMID 9762952) + Ramachandran-Rogers-Ramachandran 2000
  (Arch Neurol 57:317-20, PMID 10714655) remapping hypothesis +
  mirror-box therapy as the structural frame for the lab phantom-lane
  class. H84-1 SUPPORTED (22 marker entries across backlog/registry/
  sidecar, falsifier 0-not-met); H84-2 SUPPORTED n=3 (12-22 backlog
  loss, 12-22 carried-CLOSED lanes, 12-30 sidecar phantoms + 10
  Class-A false opens; all slot-persistence, analyst-judgment caveat);
  H84-3 AXIS-UNCLAIMED (0/5 terms x 266 files; lane-sense phantom
  adjacency disclosed). Structural-not-mechanistic guard, #77/#79
  adjacency, S1 abstract-level pin disclosed. Inventory 281->284,
  verdicts coverage COMPLETE rc0 (0 missing 0 orphan), gap-gate
  284/284, anchor-check v3.3 OK 0 drift, build rc0, probe
  state/probes/h84-step2.py rc0, artifacts
  state/phantom-limb-step{1,2}-2027-01-02.json; index roster row
  present (this line). Project CLOSED.


### Memo #47 ADDENDUM — the lab-internal physical layer (2027-01-02)

Append-only addendum to memo #47 (physical-layer-cyber-memo step-2,
project physical-layer-cyber-memo): the seeded memo#85 candidate shipped
as an ADDENDUM, not a standalone memo — the theme axis is occupied 4x
(memo#2/#17/#30/#47; H85-3 barrenness FALSIFIED) but the residual delta
is real: lab-INTERNAL physical events (12-30 SSD expert spill, 12-30
state truncation, proxy idle-stop, 12-22 port surface) score 0 strict-
probe hits across all 7 lineage files (the 8 loose 'port' hits are the
substring FP 'sup-port-ed' — blindspot-census H2 FP class live again).
A1: the 4 events each carried a physical dependency with no record-layer
slot; each caught post-hoc, none prevented by a pre-declared gate.
A2: E4 CORRECTION — the 16:0x tick's 'phantom E4' claim (blindspot-
census work lost) was itself falsified on verification: notebook L1206
carries the 12-26 12:0x CLOSED line (decision matrix + H1/H2 pins +
mirror 9487361). The WORK survived; only the state.json slot was lost
(12-30 overwrite). Phantom-lane taxonomy refined: slot-loss-with-work-
intact (E4) vs work-loss (memo#84 E1-E3); the append-only surface kept
the truth, the mutable surface lost it. Hooks pinned: H85-1R
RECORD-SILENCE, H85-2R DETECTION ASYMMETRY (hook-verdicts.py :168/:172
anchors). Inventory 284->286, coverage COMPLETE rc0, gap-gate 286/286
0 missing 0 orphan rc0. (this line)
