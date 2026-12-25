# supplier-fanout-rescan — 2026-12-25

Status: MULTI-TICK, step 1 shipped. Goal: re-run the 12-22 supplier-breach-clustering
census on the grown corpus (94 -> 120 records), classify every new supplier-mediated
record, and test whether the fan-out mechanism still produces progressive RE-COVERAGE
clusters (the 12-22 memo's falsifiable prediction direction: CONFIRM-vs-falsify by
observation, not by design).

Definition of done: step 1 classification memo appended below; step 2 final verdict
(mechanism still active or decaying) + decision-thread refresh if new dup pairs found.

## Step 1 (2026-12-25 05:5x CET) — re-scan on 120-record corpus

Method: stdlib keyword census (supplier/third-party/external-IT tokens over title+summary),
manual read of every hit. Indices 0-based over the live 120-record file. No files modified.

Result: 12 supplier-mediated hits total. The 12-22 memo covered the 12-17..18 Swedish
cluster (records 18, 43, 49, 50, 52, 53, 55, 68 era). NEW since that memo (4 records):

- {69} 2026-12-20 IKEA warns customers after Yotpo review-supplier breach (retail)
- {97} 2026-12-22 IKEA data breach via third-party reviews provider Yotpo (retail)
- {110} 2026-12-23 IKEA Sweden/Denmark customers notified of Yotpo data leak;
  ~1.66M affected in Belgium and Switzerland too (cross-border fan-out)
- {94} 2026-12-21 Apohem data leak via external IT supplier (retail+healthcare)

Classification:
1. {69,97,110} = PROGRESSIVE 3-MEMBER RE-COVERAGE CLUSTER on one supplier event
   (Yotpo). Same mechanism the 12-22 memo named: warn -> confirm -> notify+scale,
   each stage a separate wire, each a separate record. This is the fan-out mechanism
   STILL ACTIVE on the grown corpus — the 12-22 prediction direction is CONFIRMED by
   observation (three wires, one event, zero actor fields on {69,97}).
2. {110} adds a new dimension the 12-22 memo did not cover: CROSS-BORDER fan-out
   (SE/DK notification + BE/CH scale figure). The mechanism is not confined to the
   Swedish public sector; the same supplier breach produces country-stratified records.
3. {94} Apohem = single-wire supplier breach, no re-coverage yet; watch for a follow-up
   wire (the 12-18 cluster pattern suggests one may come).
4. Gate arithmetic measured live (min-containment, title+summary tokens):
   {69,97}=0.45, {69,110}=0.50, {97,110}=0.27 — all BELOW the primary gate, and
   {69,110}=0.50 sits exactly on the {56,106}=0.50 boundary that dup-rescan-120
   (12-25 03:4x) classified TRUE RE-COVERAGE. So the Yotpo cluster is the same
   sub-gate progressive shape as Akira {8,56,106}: real re-coverage that the
   pairwise gate undercounts, catchable only by cluster review or --cve-style
   independent channels. {69,97,110} is NOT yet in the adjudicated 17-drop table
   (that table predates the 12-20..23 wires) — step-2 must decide whether the
   merge arithmetic grows.

Side observation (feeds sector-countries-schema-drift thread, NOT a new project):
the countries field carries mixed vocabulary — 'SE' and 'Sweden' both appear
(SE 19 / Sweden 17; US 18 / United States 15). Record {110} makes this concrete:
one breach, multiple country labels in two vocabularies at once.

Step 2 plan: final verdict on mechanism activity (decay vs still-active), check whether
{69,97,110} or {94} belong in the dup-pair-merge adjudicated table (17 drops, 120->103
floor 101 — a 3-member progressive cluster may change the arithmetic), refresh the
dup-pair-merge-decision thread if so.
