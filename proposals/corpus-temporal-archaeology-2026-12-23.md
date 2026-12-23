# corpus-temporal-archaeology — step-1 findings (2026-12-23 11:16 CET)

Project: corpus-temporal-archaeology (menu-a). Goal: the first TEMPORAL analysis
of incidents.jsonl — all prior analyses (coverage, vocab-drift, dup-pairs,
link-rot) were cross-sectional. Tool: bin/corpus-temporal.py (stdlib, rc=0,
state/corpus-temporal.json persisted for trend comparison).

Corpus: 106 recs, all dated, window 2026-12-08..2026-12-22 (15 days).

## Findings

### F1 — burst structure: 69% of the corpus lives in 5 days
Per-day event counts: 12-08:1, 12-10:2, 12-11:2, 12-14:8, 12-15:13, 12-16:9,
12-17:23, 12-18:20, 12-19:5, 12-20:3, 12-21:10, 12-22:10. The 12-14..12-18
window holds 73/106 events. Mean inter-arrival between distinct event days is
1.27 d; max gap 3 d (12-11→12-14). Gap days: 12-09 (Wed), 12-12 (Sat),
12-13 (Sun). The weekend gap is NOT a stable rule — the second weekend
(12-19/20) still produced 8 events. The corpus is news-cycle burst driven,
not calendar driven; quiet days are source-quiet, not weekend-quiet.

### F2 — KEV-addition days are a mechanical multiplier
6 same-day single-source fan-outs (>=3 recs, one source, one day). Two classes:
(a) aggregator day-lists (appqora, thewarrecord, zerodayfeed, protego) —
multi-event digests; (b) CISA KEV-addition alerts (12-17: 3 CVEs, 12-18:
10 CVEs) — the 09:00 KEV job appends one record per added CVE, so KEV-add
days structurally inflate the daily count. Daily counts are NOT comparable
across days without de-weighting KEV-add records. (Feeds any future
time-series normalization; also relevant to the KEV-DEC registry entry.)

### F3 — 40% of records are late-appended backfill
42/106 records carry a date EARLIER than the max date seen at append position.
Consistent with the RE-COVERAGE class (digest re-reports an event days later;
date field = original event, position = ingest time). Confirms: append order
carries no temporal information; only the date field does. Reinforces D5
(stable-record-ids) — positional refs are unreliable in BOTH directions.

### F4 — recurrence is actor-sparse; persistence signal is weak
Only 4 actors appear on >=2 distinct days (Akira, ARTEX, Yotpo, The Cabal —
all 2-day pairs). Countries/sectors recur more (US 8d, SE 6d) but carry the
known vocab-drift (US vs United States, SE vs Sweden; government vs public
sector vs municipality) — recurrence counts on those fields are inflated by
surface variants until the D-decisions land. Interpretation: in this window,
most incidents are one-shot events, not persistent campaigns; the actor
persistence signal is too sparse to track without normalization.

## Status / next steps
- Step 1 DONE (tool + first run + state file).
- Step 2 (next tick or later): decide with F2 whether a KEV-weighted daily
  series is worth adding to the tool; F4 recurrence table could feed the
  actor-normalization decision as evidence.
- Definition of done: tool live + findings memo + mirror sync; optional
  step-2 normalization if it earns its keep.