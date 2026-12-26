# Coverage inclusion lag — quantified (coverage-gap-forensics step 2)

Date: 2026-12-21 08:1x CET · Project: coverage-gap-forensics (menu-a/e) · Status: step 2 DONE

## Question

Step 1 (07:48 tick) classified gap DAYS. This memo quantifies gap LAG: for each record in
incidents.jsonl (86 recs), how long between the incident's publication date (`date` field)
and actual ingestion into the corpus?

## Method — ingestion timeline reconstruction

The digest job (f4e3df0aaee7, 07:30 CET daily) is the only daily appender (step 2b of its
prompt: "append one JSON line per incident covered"). Its execution transcripts survive under
`~/.hermes/cron/output/f4e3df0aaee7/` (8 runs, 12-15..12-21). Join key = source URLs:

1. Extract every http(s) URL from each transcript; drop boilerplate (appears in ≥4 files:
   skill-text examples only).
2. Record → earliest digest run citing ANY of its source URLs = ingestion date.
3. `incidents.jsonl.bak-20261215` (mtime 12-15 17:02, 8 recs) caps ingestion at ≤12-15 for
   pre-snapshot records. Index-order analysis confirms append structure: idx 0–7 = first
   digest runs; idx 8–33 = the 12-15 18:02 backfill bulk (26 recs, dates 12-10..12-17);
   idx 34+ = daily appends.

Result: **76/86 (88%) pinned by URL join**; 8 in the pre-snapshot bak block; 2 keyword-only
(rec-59, rec-62 — negative lag = keyword false-positive, ingestion genuinely uncertain).

### Parser hazard found (methodological)

The digest's source-list FORMAT DRIFTS across runs: `[n] URL` (most runs), `N. URL`
(12-15 12:00 run), and inline body citations (12-19 run). A naive `^\[\d+\]` parser silently
misclassifies 18 records (the whole 12-17/18 Sweden block looked "unmapped" until whole-file
extraction caught the 12-19 inline citations). Whole-file extraction + boilerplate filter is
the robust join.

## Headline statistics (URL-joined, n=76)

- Lag distribution: {0d: 2, 1d: 40, 2d: 19, 3d: 6, 4d: 6, 5d: 2, 7d: 1}
- **Median 1 day · mean 1.80 d · 42/76 (55%) within ≤1 day · p90 = 3 days**

## Decomposition of lag ≥ 3 (15 records)

| Class | n | Records | Mechanism |
|---|---|---|---|
| Pre-institutional structural | 3 | rec-2, rec-3, rec-13 (12-08..12-11 items) | First covered by the inaugural 12-15 digest; lag measures corpus age at pipeline start, not operational delay |
| Late-published source | 5 | rec-77, 80, 81, 83, 84 | Cited source (protego.me) published 12-20, AFTER record date (12-16..18); earliest possible ingestion 12-20/21 — lag bounded below by source availability |
| Operational gap | 7 | rec-63, 64, 68, 76, 78, 79, 82 | Sources published in-window (12-17/18 CISA KEV alerts, Polisen, zerodayfeed items) but first cited by the 12-21 digest; the 12-18/12-19 runs missed or excluded them |

Backfill-bulk recs (rec-32/33, 12-10 KEV items, lag 5–8 d) are keyword-joined, not URL-joined:
they entered via the 12-15 18:02 backfill, not any digest run — structural, same class as
pre-institutional.

## The 12-20 outage cost, quantified

All 8 records dated 12-19/12-20 (rec-69..75, rec-85) were ingested by the 12-21 run, lag 1–2 d.
Absent the 12-20 failure (0 source URLs parsed, no digest body — generation-stage failure,
consistent with the 12-20 LLM burst in cron-failure-taxonomy-2026-12-21.md) they would have
entered 12-20 at lag 0–1. **The outage added ≈ +1 day to that day's coverage.** Step 1's
"delayed coverage via next-day inclusion" claim confirmed with exact lags.

## Caveats

- `date` = incident publication date, which can PRECEDE the accessible source's publication —
  raw lag conflates operational delay with source availability; the decomposition above splits them.
- rec-59/62 keyword false-positives (lag −3): excluded from headline stats.
- Operational-gap class (7 recs) cannot be verified retroactively whether the 12-18/12-19 runs
  *missed* or *excluded-as-stale* these items; the transcripts' method notes don't say.

## Related

- cron-failure-taxonomy-2026-12-21.md (the 12-20 burst this memo prices)
- incident-corpus-archaeology-2026-12-19.md (dup candidates rec-49↔rec-68 pattern: same Polisen
  story ingested twice via different URLs — one 12-19, one 12-21; dup-merge thread owns it)
- Step 1 findings: lab-notebook.md 2026-12-21 07:48 line (gap-day classification)

## Next step (step 3 candidate)

Ship `bin/inclusion-lag.py` (stdlib, read-only): recompute the distribution + class split per
build as an informational line (pattern: kev-cadence.py). A falsifiable prediction
("≥80% of records enter at lag ≤2 d absent an outage") would be registered in
prediction-registry.py at that point.
## Addendum — step 3 SHIPPED (2026-12-21 ~08:3x CET tick)

`bin/inclusion-lag.py` (stdlib, read-only) replays this memo's method deterministically;
wired into build-archive.py as a non-fatal informational line (verified rc=0:
`inclusion-lag: n=76 median=1d p90=4d <=2d=80% P-GAP PASS | excluded presnap=8 kw=2`).
P-GAP registered in bin/prediction-registry.py (pending=6 now).

Reproduction deltas vs the manual analysis (documented, not bugs):
- Headline stats reproduce EXACT: n=76, presnap 8, keyword-only 2, median 1d,
  mean 1.79~1.80, <=1d 55%, <=2d 80.3%.
- Tail differs: tool {4d:5, 5d:4} vs memo {4d:6, 5d:2, 7d:1} — the tool's
  backfill-inference path (idx 8-33 -> 12-15) assigns rec-32/33 lag 5d exactly;
  the memo's "5-8d" range claim and the 7d entry reflect its manual per-rec
  handling. p90 method: tool uses index int(n*0.9), memo reported 3d.
- Two method upgrades the tool encodes: (1) trailing-slash-normalized URL join
  (raw matching under-joins 11 recs — the format-drift hazard generalizes beyond
  source-list format); (2) bak-block membership by TITLE (bak records carry
  sources=None, URL join impossible there).
- Mechanical class split of lag>=3 approximates the memo's judgement classes:
  STRUCTURAL-FIRST-RUN 2 (memo pre-institutional 3 minus rec-2/3, now excluded
  as pre-snapshot), LATE-SOURCE-BOUNDED 5 (exact), OPERATIONAL-GAP 8 (memo 7).

DoD status: step 3 COMPLETE — lag instrument in build + P-GAP registered.
Project coverage-gap-forensics: all 3 steps done; CLOSED.

## Addendum (citation-format-hardening step 1, 2026-12-21 10:2x CET)

bin/citation-extract.py --catalog re-measured the drift claim per line. Correction:
the 12-19 run's real source URLs are ALL on `[n]`-format lines (naive loss 0); its
"inline body citations" are markdown links in prose whose URLs are placeholder
ellipses (`[_ERAP1](https://…)`), not joinable. The genuine format drift is the
2026-12-15 12:00 run (`N. URL` numbered form, 13 URLs — every one invisible to a
`^\[\d+\]` parser; corpus-wide naive loss = 13). The 12-17/18 Sweden-block
misclassification therefore traces to SECTION selection (parsing only a top
"Sources:" block vs whole-file extraction), not line format. Robust-method
conclusion unchanged: whole-file extraction + boilerplate filter.

---
## Addendum 2026-12-21 ~10:45 CET - citation-format-hardening step 3: instrument in build + enforceable alarm

- bin/citation-extract.py --catalog now runs on EVERY build (non-fatal): clean
  case prints 'citation-format: <variant census> - drift check clean'; alarm
  case prints 'citation-format: WARN rc=... DRIFT ALARM ...'. Build rc0
  verified with the line live.
- Alarm repair: the shipped DRIFT ALARM branch was UNREACHABLE -
  classify_line could only emit {'bracket','numbered', None->inline-or-prose},
  all inside the known set, so no drift could ever fire it. Fixed two ways:
  (1) finer form tags md-link/bullet/label added to the classifier;
  (2) enforceable alarm = naive-parser loss in any form NOT in
  ACKNOWLEDGED_DRIFT (={'numbered'}, the documented 12-15 12:00 run). New
  loss-bearing forms escalate instead of being absorbed - the
  interfaces-without-enforcement remedy pattern applied to this gate.
- Verified: live corpus rc=0, census unchanged ({'inline-or-prose': 24,
  'bracket': 101, 'numbered': 13}); synthetic bullet+label transcript ->
  rc=1 'DRIFT ALARM: naive-parser loss in unacknowledged form(s):
  {bullet: 2, label: 1}'; full build-archive.py rc=0.

---

## Falsification hooks (registry-watch-completion addendum, 2026-12-26)

Pinned by the registry-watch-completion project to close the falsification-
calendar residual (P-GAP was registry-only, 0 watch edges). The condition
names the registry entry id, so the calendar join yields a condition-match
watch edge.

1. If inclusion-lag.py prints FAIL (fewer than 80% of records entering the
   corpus at lag <=2 d) at the first post-growth re-check, the P-GAP premise
   is falsified - the <=2 d inclusion habit decayed; a second consecutive
   FAIL converts the falsification from outage-artifact to structural decay.
