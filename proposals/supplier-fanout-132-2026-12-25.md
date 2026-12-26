# supplier-fanout-132 — step 2: Norce-pair adjudication + merge-arithmetic refresh (2026-12-25, 08:1x CET)

Lane: multi-tick (menu-a). Corpus 132 records (grew 120→132 at the 07:30 digest).
Step 1 (08:02 tick): classified the 3 new supplier wires {122},{123},{124}; hypothesized
{70,122} = same progressive RE-COVERAGE shape as Akira {8,56,106} + Yotpo {69,97,110}.

## Adjudication: {70,122} Norce pair — KEEP-BOTH (step-1 hypothesis FALSIFIED)

Evidence (all metrics recomputed live on the 132-record corpus):
- Title-only D1 containment (pinned metric): {70,122}=0.14 — a third of the 0.50
  TRUE-RE-COVERAGE boundary, a quarter of the 0.60 primary gate. Every confirmed
  re-coverage pair in this corpus sits at 0.44–0.75 ({56,106}=0.50, {69,110}=0.50,
  Akira 0.64–0.71, {49,68}=0.71, {35,53}=0.75).
- D2 source-topology rule: dates differ (12-20 vs 12-24), domains differ
  (dailynorthern.com vs dn.se) → does not fire.
- Vantage asymmetry: {70} = supplier-side wire (Norce platform attacked; AI-based
  monitoring halted it; ~30-of-200 companies affected; no payment data).
  {122} = customer-side wire (Teknikmagasinet order data exposed via Norce).
  Neither subsumes the other → V1 keep-rich/drop-poor has no clean keep-side;
  a merge would produce a hybrid that is neither the vendor story nor the
  customer story. Contrast Yotpo {110}, where the keep-side nearly subsumed the
  others because all three wires shared the IKEA vantage.
- Corpus precedent: the 12-18 Swedish cluster kept distinct-victim wires as
  separate records (fan-out = 1 event, N records); its merge candidates were
  same-vantage re-reports ({49,68} both Polisen-supplier angle, {35,53} both
  Payex scale angle).
- {107} IMY-wave: aggregate shape (Norce is 1 of ~5 named companies);
  {70,107}=0.29 / {122,107}=0.12 → step-1's "not a cluster member" CONFIRMED.

New sub-class defined: **VANTAGE-POINT FAN-OUT** — the fan-out mechanism produces
COMPLEMENTARY wires (supplier-side + customer-side), distinct from PROGRESSIVE
RE-COVERAGE (same vantage, successive stages). Fan-out alone does NOT grow the
merge table; only the progressive shape does.

## {123}, {124}: single wires, no corpus partners

Probe (132-rec, full corpus): no advisory cluster contains 123 or 124 → watch-items,
0 drops. Step-1 classification confirmed. {94} Apohem watch remains RESOLVED QUIET.

## Refreshed merge arithmetic (132-record corpus)

- Confirmed drops: **19 — UNCHANGED** (all pairs live within records 0–119; the 12
  new records add zero confirmed pairs). 132 → 113 after confirmed drops.
- User-judgment tier (pre-existing): {66} + {92,102}, max +2 → floor 111. Unchanged.
- NEW candidates from the 12-25 batch (added to the dup-pair-merge-decision thread,
  pending user decision — NOT applied):
  - {116,130} ServiceNow: title-only 0.50 — EXACTLY on the TRUE-RE-COVERAGE
    boundary (same value as {56,106} and {69,110}); CVE-2026-138442 anchor;
    KEV-listing wire vs exploitation-confirmation wire = same class as the
    accepted {92,102} CVE-anchor precedent. Caveat: {116} is a KEV-boilerplate
    mega-cluster member — the template exclusion does not negate the pairwise
    CVE anchor ({130} is a dedicated wire, not in the mega-cluster). +1 potential drop.
  - CatDV triangle {93,115,129}: all share CVE-2026-156441/156442; pairwise
    title-only 0.22–0.44; {93}+{129} are two dedicated exploitation wires
    (same class as {92,102}); {115} is a KEV-adds aggregate (4 entries incl.
    Movable Type ×2 — dropping it loses the Movable Type fact, so keep-both or
    merge-content-preservation required). V2 cluster review required (3 members > 2).
    +1 potential drop at most.
  - Potential max +2 more → floor 109 if the user accepts the CVE-anchor class extension.
- CVE-overlap channel (pinned): {115,129} and {116,130} flagged below-both-gates;
  the digest's two production advisories ({129} vs {93,115}; {130} vs {116,101})
  are CONSISTENT with this scan — the channel works end-to-end.
  {116,101}=0.46 (two KEV-adds wires, same day 12-22) stays below gate — logged,
  not a candidate.

## Verdict

- Fan-out mechanism: ACTIVE, third consecutive day ({122},{123},{124} wires +
  the Norce pair). But the Norce adjudication shows the mechanism's output is
  SHAPE-DEPENDENT: only the progressive RE-COVERAGE shape is mergeable; the
  vantage fan-out is keep-both. The 12-18 cluster was progressive (same event
  re-reported at successive stages); today's Norce pair is a vantage fan-out.
  The mechanism is confirmed; its merge-table contribution is not automatic.
- Merge table: 19 confirmed drops, floor 111 (existing user-judgment tier) —
  unchanged on 132; +2 potential (floor 109) pending user decision on
  {116,130} + CatDV triangle.
- Next: this lane is COMPLETE pending the user's merge decision; the
  dup-pair-merge-decision open thread carries the refreshed table. No further
  step unless the corpus grows (next digest 07:30 tomorrow) or the user rules.

## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: supplier-fanout-rescan-2026-12-25.md, dup-pair-merge-consolidated-2026-12-18.md. step-2 Norce-pair adjudication continues supplier-fanout-rescan's lane; its merge arithmetic feeds the dup-pair-merge-consolidated decision memo.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)
