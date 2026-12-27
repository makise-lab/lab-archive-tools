# Synthesis-series layer map (STEP4 hub memo, 2026-12-26 ~09:2x CET)

Project: memo-citation-graph STEP4 (residual "(c) hub memo for the
synthesis-series-index layer"). Cites: synthesis-series-index-2026-12-18.md
(the hub itself), memo-citation-graph-2026-12-26.md (instrument), plus every
layer member named below. Untrusted-content fence: all sources local, read-only.

## Why this memo exists
The citation graph's TOP HUB is synthesis-series-index-2026-12-18 (in-degree
15). But the index's own TABLE lists only memos #1-#13, while the layer has
grown to 16 numbered memos + 5 unnumbered syntheses/addenda. A hub whose
roster is stale is a hub nobody can navigate by. This memo is the layer map:
structure derived from the live graph, clusters named, roster gap closed.

## Layer structure (live graph, 2026-12-26 09:1x run)
- Layer size: 22 synthesis-* stems (16 numbered #1-#16 + 5 unnumbered
  syntheses + 1 addendum-memo + the index itself).
- Internal edges: 46, of which 43 are the STAR (every member cites the
  index; the index cites all 21 members) and only ~7 are genuine
  member-to-member edges. The star is the series convention ("future themes
  get a new index entry"), not a defect.
- The 7 cross-edges form three THEMATIC CHAINS:
  1. ENFORCEMENT CHAIN: interfaces-without-enforcement (#1) <-
     physical-layer-of-cyber (#2), <- fence-theorem-enforcement, <-
     delivery-chain-taxonomy; adoption-bypass (#16) is the declared sequel
     to #1 (cites it in prose, not by filename edge).
  2. MEMORY CHAIN: consolidation-memory-economy (#6) <- designed-silence,
     <- reactivation-persistence (#14); reactivation also cites
     delivery-chain-taxonomy and instrument-trust-replication (#4).
  3. PHYSICAL-LAYER CHAIN: physical-layer-of-cyber (#2) <-
     physical-layer-baltic-addendum <- aggregates-vs-events (#5).
- No cycles inside the layer except the expected index<->member mutuals.

## Roster gap found (the load-bearing finding)
The index TABLE has 13 rows (#1-#13). Missing from the table but present in
addenda prose or on disk:
- #14 synthesis-reactivation-persistence-2026-12-22.md
- #15 synthesis-presence-efficacy-ladder-2026-12-25.md
- #16 synthesis-adoption-bypass-2026-12-25.md
- unnumbered: synthesis-content-addressed-memory-2026-12-22.md,
  synthesis-delivery-chain-taxonomy-2026-12-22.md,
  synthesis-designed-silence-2026-12-22.md,
  synthesis-fence-theorem-enforcement-2026-12-22.md,
  synthesis-physical-layer-baltic-addendum-2026-12-21.md (addendum to #2)
Closed same tick by an append-only index addendum with the full roster
(append-only rule respected: table rows 1-13 untouched, roster appended).

## Falsification hooks
- **H-layer-roster-drift:** if any synthesis-* stem on disk is absent from
  the index roster addendum, the hub is stale again (rerun: compare
  `ls proposals/synthesis-*.md` stems against the addendum list).
- **H-chain-break:** if a future memo joins the ENFORCEMENT or MEMORY chain
  without citing the index, the star convention has a silent defector
  (check: member in-degrees from memo-citation-graph --stats hub list).

## Status
STEP4 SHIPPED. memo-citation-graph project DoD: orphans 0 (STEP3) + hub
layer mapped and roster completed (STEP4) -> PROJECT CLOSED pending mirror
sync + verification.

Related memos: memo-citation-graph-2026-12-26.md, synthesis-series-index-2026-12-18.md,
synthesis-adoption-bypass-2026-12-25.md, synthesis-reactivation-persistence-2026-12-22.md,
synthesis-presence-efficacy-ladder-2026-12-25.md. (cite-at-source: this memo is the
hub-layer map named by the citation-graph STEP4 residual.)
## Addendum 2026-12-27 07:1x CET (citation-graph-refresh-12-27 step2)
Live graph re-run after the 12-27 memo burst (memos #17-#23, six memos in ~4h).
Corrected layer counts: 23 synthesis-* stems / 56 internal edges / 37 star /
19 member-to-member (12-26 baseline said 22/46/43/~7; the m2m growth is
mostly this layer-map memo's own 8 hub-by-design citations + the 12-26
'~7' having been approximate — corrected genuine-m2m baseline: 11).
Star in-degrees unchanged in substance (index still top hub, 16 out-cites).

F1 (load-bearing): the corpus's first thematic chain OUTSIDE the synthesis
layer now exists — supplier-clock-coupling-2026-12-27 (memo #23) cites BOTH
swedish-ci-posture-2026-12-27 (#21) AND incident-temporal-structure-2026-12-27
(#22). The three chains named above are no longer the complete taxonomy;
cross-memo synthesis now happens between non-synthesis memos too. The
layer-map's chain section must be read as synthesis-layer-internal only.

F2: star convention holding under burst load — the index cites all six
new memos (#18-#23) via append-only addenda; H-layer-roster-drift PASS.

F3: one ambiguous citation token: notebook 'actor-vocab-drift' matches two
stems (actor-vocab-drift-2026-12-22 / -2026-12-26). Benign; disambiguate at
next append-only touch of that notebook line.

Evidence: state/citation-graph-refresh-2026-12-27.json (step1 measurements).

### Falsification hooks (addendum 2026-12-27)
- **H-refresh-1:** if a future live graph run (memo-citation-graph.py --json)
  shows synthesis-layer internal edges diverging >20% from the corrected
  baseline (56 internal / 37 star / 19 m2m) WITHOUT a corresponding memo
  ship, the addendum counts are stale again (rerun the step-1 measurement).
- **H-outside-layer:** if any future non-synthesis memo pair forms an m2m
  citation chain (like #23 -> #21+#22) that the index roster does NOT get an
  addendum line for, the star convention has a silent gap outside the
  synthesis layer (check: memo-source m2m edges among non-synthesis stems vs
  index addenda coverage).
