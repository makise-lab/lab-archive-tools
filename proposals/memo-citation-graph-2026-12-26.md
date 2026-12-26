# memo-citation-graph — STEP 1 (2026-12-26 ~08:4x CET)

## Goal
Map the INTERNAL citation surface of the memo corpus: which memos are
load-bearing (cited by many), which are orphans, which citations dangle,
whether cycles exist. citation-index.py covers rec-NN references and
note-citation-index.py covers content-based note citations; neither mapped
memo -> memo FILENAME edges (~196 such tokens across 177 proposals).

## Instrument
bin/memo-citation-graph.py (stdlib, read-only corpora: proposals/*.md +
lab-notebook.md). Nodes = proposals stems. Resolution ladder: exact stem
match -> prefix match (short-form 'name:LINE' refs) -> suffix match (wrap
fragments) -> external-exists check (~/, ~/.hermes/cache/autonomy/work/,
~/lab-archive/) -> classify (true-dangling-cand / external-ref).
Output: state/memo-citation-graph.json (atomic) + stdout summary.

## Step-1 findings (live run rc0)
- nodes=176, edges=374 (memo->memo 198, notebook->memo 176)
- TOP HUB: synthesis-series-index-2026-12-18 cited 15x; then
  nordic-ci-comparison (7), coverage-inclusion-lag (7), trio-preflight-0101
  (6), synthesis-consolidation-memory-economy (6)
- ORPHANS 7: canary-state-isolation, corpus-temporal-archaeology,
  ei-pre2024-backfill, ledger-census-build-wiring, memo-link-sweep,
  notebook-lint-approx-time-class, supplier-fanout-132 (never cited by
  filename from any memo or the notebook)
- TRUE DANGLING 0 after classification: the first pass's 6 candidates all
  resolved — 3 wrap-fragment cites (convention-2026-12-24 ->
  registry-independence-convention-2026-12-24; persistence-2026-12-22 ->
  synthesis-reactivation-persistence-2026-12-22; layer-2026-12-18 ->
  title-anchor-layer-2026-12-18) and 3 external-path cites that exist
  outside the corpus (swedish-ci-seed in the work cache x2,
  design-ux-research in ~). Remaining 54 dangling rows: 37 external-exists
  (mostly lab-notebook.md, a real file), 17 external-ref (FINDINGS.md,
  dated daily notes — not rot).
- CYCLES 24: mutual-cite pairs/triples between memos (e.g. baltic-ci-
  comparison <-> baltic-ci-posture); normal inter-memo referencing, not a
  defect class. One self-loop observed pre-classification.
- The memo citation surface is CLEAN: no true rot at the filename layer,
  complementing memo-link-sweep (URL layer) + link-rot-repair (closed).

## Falsification hooks
- H-graph-parser-miss: after any new memo ships, re-running the tool with
  n_nodes != count of proposals/*.md falsifies the node-set parser.
- H-resolver-regression: a future re-run reporting true-dangling-cand > 0
  with no newly-added dangling citations falsifies the classification
  ladder (wrap-fragment/external-exists branches broken).

## Status / next
STEP 1 SHIPPED. Step-2 candidates (park): (a) non-fatal build-wiring info
line (notebook-index pattern) making hub/orphan drift hourly-visible;
(b) orphan-memo closure pass (7 memos: cite-at-source or annotate);
(c) hub memo for the synthesis-series-index layer. Project multi-tick.
## Addendum — STEP 2 build-wiring (2026-12-26 ~08:5x CET)
STEP 2 SHIPPED: memo-citation-graph --summary wired into build-archive.py as a
non-fatal informational line (ledger-census/notebook-index pattern, 60s timeout,
placed after the notebook-index block). Manual build rc0 prints:
'memo-citation-graph: nodes=177 edges=374 (memo=198 notebook=176)' — hub/orphan
drift now hourly-visible without a tick.
Residual parked: (b) orphan-memo closure pass (8 orphans incl. the +1 since
STEP1); (c) hub memo for synthesis-series-index layer. Project stays open
pending orphan closure.

## Falsification hooks (addendum)
- **H-build-warn-while-grown:** if the hourly build prints
  'memo-citation-graph: WARN' while the memo/notebook corpus has grown since
  the last OK build, the wiring or the graph tool regressed (the tool must
  degrade gracefully on a growing corpus).
- **H-summary-silence:** if a build prints no memo-citation-graph line at all
  (neither summary nor WARN) while ledger-census and notebook-index lines are
  present, the wiring block was dropped or short-circuited.


## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: memo-link-sweep-2026-12-26.md, notebook-index-2026-12-26.md. complementary instruments: memo-link-sweep audits the URL layer of the same citation surface, notebook-index indexes the notebook layer; this graph is the filename-layer map joining both.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)

## STEP3 addendum (2026-12-26 09:0x CET): orphan closure SHIPPED
All 8 orphans closed via cite-at-source GRAPH addenda (append-only, one block per memo):
canary-state-isolation->gate-canary-suite/notebook-lint-gate; corpus-temporal-archaeology->coverage-inclusion-lag/vocab-drift-quantification; ei-pre2024-backfill->swedish-ci-coverage/nordic-ci-comparison; ledger-census-build-wiring->alarm-ledger-instrument/alarm-ledger-census; memo-citation-graph->memo-link-sweep/notebook-index; memo-link-sweep->memo-citation-graph/site-link-audit; notebook-lint-approx-time-class->notebook-lint-gate/notebook-append-guard; supplier-fanout-132->supplier-fanout-rescan/dup-pair-merge-consolidated.
Verified: orphans 8->0, edges 374->390, true-dangling still 0, cycles 25->26 (the memo-citation-graph<->memo-link-sweep mutual cite, expected). DoD first half MET (zero orphans). Residual: hub memo for the synthesis-series-index layer (STEP4, next tick).
