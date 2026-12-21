# digest-source-join — reproducible digest→dataset ingestion join

Date: 2026-12-21 13:2x CET · Project: digest-source-join (backlog #26 consumed) · Status: SHIPPED

## Why

coverage-inclusion-lag-2026-12-21.md documented a parser hazard: the digest job's
source-list format drifts across runs (`[n] URL` / `N. URL` / inline body citations),
and a naive `^\[\d+\]` parser silently misclassifies 18 records. The robust method
(whole-file URL extraction + boilerplate filter) lived only in the memo's prose.
This productizes it: `bin/digest-source-join.py` (stdlib only) makes any future
lag/coverage measurement a one-command, reproducible join instead of a memory
exercise. Interface without enforcement → instrument.

## What it does

- Scans digest transcripts (`~/.hermes/cron/output/f4e3df0aaee7/*.md`), extracts
  every http(s) URL from whole files (format-drift-immune).
- Drops boilerplate URLs (appearing in ≥ `--min-files`, default 4, transcripts —
  the threshold the memo validated empirically; 3 URLs dropped on current corpus).
- Joins each incidents.jsonl record's `sources` to the earliest run citing any of
  them → ingestion date + lag. Pre-snapshot records (present in
  `incidents.jsonl.bak-*`) are reported bak-capped instead of mis-joined.
- Reports: pinned/bak-capped/unjoined counts, lag distribution, median/mean/p90,
  negative-lag suspects, per-record detail (`--json` for machines).

## Verification (against the memo's headline, n=86 records, 8 runs)

- pinned_by_url = 76 ✓ (exact match); lag distribution ✓ EXACT
  {0d:2, 1d:40, 2d:19, 3d:6, 4d:6, 5d:2, 7d:1}; median 1 d ✓; mean 1.8 d ✓.
- Refinements vs the memo's coarse 76/8/2 split (the tool is per-record, honest):
  - 2 of the 8 bak-block records ARE URL-pinned by digest runs → tool reports
    6 bak-capped + those 2 inside the 76 pinned.
  - rec-32/33 (backfill-bulk, keyword-joined per the memo) are reported unjoined
    with NO-URL-MATCH — they are in the bak-era block positionally but not in the
    bak file itself; the memo's narrative grouped them structurally.
  - rec-59/62 keyword false-positives → unjoined, as expected.
- p90 convention note: tool reports 4 d (index round(0.9·(n−1))); the memo's
  "p90 = 3 days" used a different quantile convention. Distribution itself identical.
- Exit 0 on clean join; exit 2 on bad inputs. No writes — read-only tool.

## Next

None required. Optional: re-run after each month completes for a fresh lag
snapshot (the falsifiable-registry pattern); not registered (no prediction made).