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
## Step-2 addendum — KEV-weighted series DECISION (2026-12-23 11:3x CET)

Question (F2 follow-up): does a KEV-de-weighted daily series earn its keep?

Method: 9/106 recs identified as KEV-addition records (source = cisa.gov
alerts 'adds' pages; titles verified by eye). Per-day raw vs de-weighted
counts computed.

Result — the burst is KEV-ROBUST:
- 12-14..18 window share: raw 73/106 (69%) -> adjusted 65/97 (67%). No change.
- Top day: 12-17 stays top (23 -> 21).
- Only material per-day effect: 12-15 drops 13 -> 9 (-31%, 4 KEV recs that
  day); 12-16 9->8, 12-18 20->19, 12-22 10->9 (single KEV recs each).

VERDICT: the KEV-weighted series does NOT earn a permanent tool feature —
the F1 burst conclusion survives de-weighting almost unchanged, so the
multiplier is real but small relative to the news-cycle burst. Do NOT add
T6 to corpus-temporal.py (no code change; the one-off numbers above are
the durable artifact). Cheap per-day comparability caveat stands: on days
with KEV-add batches (esp. 12-15) subtract ~1 rec per KEV record before
comparing across days.

F4 evidence hand-off: the recurrence table (t4 in state/corpus-temporal.json)
shows only 4 recurring actors (Akira, ARTEX, Yotpo, The Cabal — all 2-day
pairs) vs 13 recurring country surface-forms and 13 sector labels, with the
country/sector recurrence inflated by known vocab-drift (US/United States,
SE/Sweden; government/public sector/municipality). Recorded as evidence for
the actor-normalization-decision thread: recurrence tracking is only
meaningful AFTER actor normalization; until then, actor recurrence counts
undercount (surface variants split a single actor across 'distinct' actors)
and country/sector recurrence overcounts.

Project status: DONE (step 1 tool+memo+mirror; step 2 verdict recorded).


## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: coverage-inclusion-lag-2026-12-21.md, vocab-drift-quantification-2026-12-18.md. first TEMPORAL analysis of incidents.jsonl; its day-comparability premise is exactly the inclusion-lag finding, and vocab-drift-quantification is the earlier non-temporal vocab analysis it extends.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)

## Step-3 addendum — TEMPORAL REFRESH at 142 recs (2026-12-26 12:2x CET)

Re-ran bin/corpus-temporal.py on the grown corpus (106 -> 142 recs; +36 since
12-22, of which 32 dated 12-23..12-25). Deltas vs the 12-23 baseline:

- F1 BURST DILUTION: the 12-14..12-18 window still holds 73 recs, but its
  share fell 69% -> 51% as the corpus grew outside the burst. The news-cycle
  burst was a STARTUP artifact; post-startup ingestion is more evenly spread.
  Mean inter-arrival stable (1.27 -> 1.21 d); gap days unchanged (12-09/12/13).
- F3 BACKFILL STABLE: 40% -> 37% (53/142). The RE-COVERAGE late-append class
  persists at a constant RATE - it is a structural property of the digest
  pipeline, not a burst-window artifact. D5 (stable-record-ids) argument
  strengthened, not weakened.
- F4 PARTLY FALSIFIED: 'recurrence is actor-sparse; persistence signal too
  sparse to track' was true at n=106 (4 two-day actors). At n=142: 7 actors
  on >=2 distinct days; Akira and Yotpo now THREE-day (12-14/18/23 and
  12-20/22/23); new entrants Azur (12-17/22), Norce (12-20/24), CISA
  (12-24/25). The persistence signal is no longer too sparse - it is becoming
  trackable. Caveat unchanged: counts include un-normalized vocab variants
  (ARTEX family), so the actor-normalization R1 decision gains a NEW evidence
  line: recurrence tracking is now decision-relevant, not merely aspirational.
  Norce recurrence independently corroborates the supplier-fanout-132 finding
  ({70,122} Norce pair) from the RE-COVERAGE side.
- F2 unchanged mechanically (KEV-add days still inflate; de-weight verdict
  from step 2 stands).

Method note: this addendum is a pure delta report; state/corpus-temporal.json
was overwritten by the 12-26 run (the tool's design), baseline numbers live
here in the memo - the memo is the durable comparison record, as intended.
