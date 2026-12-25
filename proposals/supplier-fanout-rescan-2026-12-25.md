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

## Step 2 (2026-12-25 06:1x CET) — FINAL VERDICT + merge-arithmetic decision

### Verdict: fan-out mechanism ACTIVE (not decaying)

Evidence (re-scanned live corpus at 06:0x, 120 records):
- 4 NEW supplier-mediated records in 3 days (12-20 -> 12-23), vs the 12-22
  memo's 12-17..18 cluster era. The mechanism that produced the Swedish
  public-sector cluster is still producing wires on the grown corpus.
- {69,97,110} = one event (Yotpo breach), three wires, progressive
  warn -> confirm -> notify+scale shape: the 12-22 prediction direction
  (fan-out keeps producing progressive RE-COVERAGE) is CONFIRMED by
  observation, not by design.
- NEW dimension confirmed: CROSS-BORDER fan-out. {110} carries SE/DK
  notification + BE/CH scale figure (~1.66M) + 4-country countries field;
  {97} carries SE/DK/CH + ~723k Swiss figure. The mechanism is no longer
  confined to the Swedish public sector.
- {94} Apohem: single wire, NO follow-up as of this re-scan (corpus-wide
  Apohem grep = 1 hit). Watch item: the 12-18 cluster pattern suggests a
  follow-up wire may come; if it does, {94} joins the merge arithmetic.

### Merge-arithmetic decision: the table GROWS

{69,97,110} classified TRUE RE-COVERAGE progressive cluster — same class as
Akira {8,56,106} (dup-rescan-120 step 2), same sub-gate shape ({69,110}=0.50
exactly on the TRUE-RE-COVERAGE boundary; {69,97}=0.45, {97,110}=0.27 below).

- +2 candidate drops (keep {110}: richest coverage — 4 countries, largest
  scale figure, authority-reported; drop {69},{97}).
- Keep-side is a USER-JUDGMENT point (V1 keep-rich vs keep-original, already
  flagged in the dup-pair-merge thread): keep-original alternative = {69}
  (earliest wire). Recommendation: keep-rich {110}, consistent with the Akira
  treatment.
- Merge-content preservation required (merge-rules E1-E3 path): {97} carries
  the ~723k Swiss-customer figure + reviewer names/nicknames detail; {69}
  carries the '2024 or earlier purchases' scope + phishing caution. These
  facts must survive the merge into the kept record.
- NEW arithmetic: 17 + 2 = 19 drops -> 120 -> 101. User-judgment additions
  ({66}, {92,102}, max +2) unchanged -> floor 120 -> 99.
- {94} Apohem: 0 drops (single wire).

### Side observation strengthened (feeds sector-countries-schema-drift)

One event, mixed countries vocabulary across its own wires: {69}=['SE'] vs
{97}=['Sweden','Denmark','Switzerland'] vs {110}=['Sweden','Denmark','Belgium',
'Switzerland']. The SE/Sweden drift class now has a within-event example,
which is stronger evidence for the pending A/B/C decision than cross-event
drift alone.

### Decision-thread refresh

dup-pair-merge-decision thread appended (arithmetic 17->19 candidate drops,
floor 99, Yotpo cluster + keep-side judgment point). Decisions-page card 7
will go stale against the refreshed arithmetic; the decisions-drift gate
consumes it at the next build (refresh-never-landed lesson: any future edit
lands on src/, not site/).
