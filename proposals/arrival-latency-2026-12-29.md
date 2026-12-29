# Memo #39 — Arrival latency of the incident corpus: classes, sensor implications, and the H-ITS-1 tie-in

Date: 2026-12-29 04:0x CET. Sources: state/arrival-latency-census.json (step-1, build-history increments, clean n=54), bin/inclusion-lag.py P-GAP re-check run same tick (full corpus, n=149 lagged records), registry entry P-GAP.

## 1. Method and cross-instrument agreement

Two independent instruments measure the same quantity (incident date -> first corpus inclusion):

- **Census instrument** (build-history.jsonl n_incidents increments): clean window only (dead build-history writer 12-22..12-25 excluded), n=54. Median lag 1d, mean 1.19d, range 0-3d, no negative lags.
- **Inclusion-lag instrument** (bin/inclusion-lag.py, P-GAP check): full corpus, n=149 lagged. Median 1d, mean 1.45d, p90 3d, <=2d 89.3% (P-GAP PASS, baseline was 80.3% at n=76).

The mean discrepancy (1.19 vs 1.45d) is explained, not contradictory: inclusion-lag covers the full corpus including outage-adjacent records (21 recs ingested the day after a failed run) and the late-tail classes the census window excludes. Both instruments agree on the median (1d) and on the shape (sharp next-day mode).

## 2. Latency classes

| Class | Share (clean n=54) | Character |
|---|---|---|
| Same-day (lag 0) | 1/54 (1.9%) | Record dated on the arrival morning itself; only possible if the source published before the 06:30Z digest cut |
| Next-day (lag 1) | 43/54 (79.6%) | The structural mode: digest at 06:30Z, first hourly build 06:45-07:05 UTC captures it |
| Multi-day (lag 2-3) | 10/54 (18.5%) | Source-side lateness or missed digest cycles |
| Tail (lag 4-5, full corpus) | 9/149 (6%) | Classified by inclusion-lag: OPERATIONAL-GAP 9, STRUCTURAL-FIRST-RUN 2, LATE-SOURCE-BOUNDED 5 (overlapping classes) |

All clean arrivals cluster 06:45-07:05 UTC. Ingestion is **digest-scheduled, not continuous**: the corpus is a batch sensor with a ~1-day median exposure latency, not a stream.

## 3. Sensor-latency implication for current-window claims

The corpus behaves as a sensor with known latency characteristics. Consequences:

1. **Any claim about the most recent 24-48h is provisional.** A "this week" or "current window" statistic undercounts by roughly one digest cycle at the tail; the last day of any window is structurally incomplete until the next digest lands.
2. **Recurrence tracking carries a second undercount factor.** corpus-temporal F4 already showed recurrence is only meaningful after actor normalization; latency adds an independent undercount (a recurring actor's second sighting may simply not have arrived yet).
3. **Window-scope decisions** (xz-backdoor open thread) are unaffected in substance — the window-scoped corpus was always a batch artifact — but the batch nature is now quantified rather than assumed.

## 4. H-ITS-1 tie-in (arrival-fragility hook, actor-vocab-drift-2026-12-26.md:74)

The hook asks whether the arrival-order axis is fragile: if a >=172-record re-run fails to reproduce the 49-distinct baseline on the first 142 records, every number in that memo must be re-derived.

This census supplies the **mechanism**: arrivals are digest-batched, so within-batch order is digest order, not event order. The step-1 finding that sequential-idx assignment leaks at batch edges (span-window records dated 12-25/12-26 inside a span ending 12-25 04:32 UTC) is the concrete fragility class. Prediction, falsifiable at the 172 recheck: **if the baseline fails to reproduce, the mismatch should concentrate at batch-boundary records** (records whose sequential idx was assigned by arrival batch, not event date). A baseline failure scattered uniformly across records would instead point to extraction drift, not arrival-order fragility — two different repairs from one hook verdict.

## 5. Falsification hook

- **H39-1 (digest-scheduled model):** a lag-0 record whose incident date is AFTER the 06:30Z digest start of its arrival day falsifies the digest-scheduled ingestion model (it could not have been in that day's digest), implying continuous or pre-digest ingestion exists. Current evidence: the single lag-0 record is dated on the arrival morning before the cut — model holds. Re-test on every future corpus growth batch; any violation flips the model to "hybrid ingestion" and reopens the batch-boundary prediction in section 4.

## 6. Honesty notes

- The dead-writer span (12-22..12-25, 26 records) bounds lag at 1-3d but exact arrival is unobservable there; the clean-window statistics exclude it deliberately.
- The sequential-idx leak class is flagged, not resolved (step-1 finding 4); the batch-boundary prediction in section 4 is the cheapest future test of it.
- n=54 clean is small; the 79.6% next-day mode is robust but the 18.5% multi-day share has +-7pp uncertainty at this n.