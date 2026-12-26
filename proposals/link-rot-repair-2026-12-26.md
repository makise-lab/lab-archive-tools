# link-rot-repair — resolution pass (2026-12-26)

Project: link-rot-repair (backlog #37 repair half). Goal: resolve or durably
annotate every REAL-ROT citation found by memo-link-sweep-2026-12-26.

## Step 3 outcome (08:1x CET)

Per-URL resolution executed for all 10 non-adjudicated rot candidates
(state/link-rot-resolution.json, atomic write):

- RESOLVED-WAYBACK (2): data.fingrid.fi/api -> wayback 2022-07-05 snapshot
  (live successor host api.fingrid.fi); ncsc.se/aktuellt -> wayback
  2024-10-13 snapshot. Durable cites appended to the 3 citing memos.
- ANNOTATED-NO-SNAPSHOT (7): ens.dk x3, trafikverket oppna-data, lvm.fi,
  pelastustoimi.fi, puolustusvoimat.fi article-id paths. CDX + availability
  APIs return NO snapshots for any of them; agency roots are live (200).
  Adjudication: citations remain valid as historical record; one-line
  append-only addenda to the 4 citing memos record the root-level durable
  cite. No in-place edits (append-only convention).
- TRANSIENT-UPSTREAM (1): cisa.gov 2026-12-16 alert 503 on all deep paths
  (catalog+feed verified 200 in the 07:47 dual-UA probe). No memo edit;
  re-probe folded into the 2027-01-01 executor preflight.

Already adjudicated at step 1-2 (no edit): sweden-vuln-map (historical
annotation at teardown-residual-audit:13), rib.msb.se (truncated-query
artifact, root 200). EC-503 rows stay under watch #54.

## Definition of done

DoD MET at repair level: every REAL-ROT candidate has a verdict
(RESOLVED / ANNOTATED / TRANSIENT / already-adjudicated), verdicts persisted
in state/link-rot-resolution.json, citing memos carry durable cites or
historical-record annotations. Residual: re-sweep verification + mirror sync
(this tick), hook pinning below.

## Falsification hooks

- H-repair-reversal: any future memo-link-sweep run that still reports a
  REAL-ROT-CAND row WITHOUT a verdict in state/link-rot-resolution.json
  falsifies this repair pass (the sweep surface grew past what was triaged).
- H-wayback-fragility: if the two pinned wayback replays (fingrid 20220705,
  ncsc 20241006) stop serving 200 on the archive.org replay endpoint, the
  durable-cite class fails and the adjudication must be revisited. Replay
  behavior verified 08:2x CET: both 200 over https; the ncsc http variant
  transiently 503s (id_ redirect wobble) - always probe via https.
