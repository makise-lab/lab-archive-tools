# Decision-decay audit (project: decision-decay-audit, steps 1-2) — 2026-12-22 ~11:40 CET

Goal: quantify how the cost of each PENDING user decision grows as incidents.jsonl
grows, so the decision backlog can be prioritized by measured cost-of-waiting
instead of intuition. Six threads are currently user-gated; they do not decay
uniformly.

## 1. Corpus growth (measured live 2026-12-22 11:3x CET)

- incidents.jsonl: 94 records; event dates 2026-12-08 .. 2026-12-21 (14 days,
  ~6.7 events/day; peak 23 on 12-17).
- Ingestion cadence: 49 -> 94 recs across 12-18..12-22 via the 07:30 digest
  (~11 recs/day during the active window). Appends are tail-only; existing
  rec-NN indices stay stable across appends (re-verified +45 recs at 08:16).

## 2. Accumulation rates (two time points, both measured)

- Duplicate pairs: 6 pairs at 49 recs (12-17/18 scans) -> 10 advisory pairs at
  94 recs (08:2x re-scan) = +4 pairs / +45 recs ~= 0.09 pairs per record
  (~1 pair per 11 records).
- Structural driver: the RE-COVERAGE class (cross-day digest re-reporting of
  old events) means pairs accumulate from the pipeline itself, not only from
  new events. Expect the rate to fall after the PRE-APPEND DUP CHECK clause
  shipped 08:46 — falsifiable 12-23 07:30 (DEDUP-RECOV).
- sector-str drift: 16 recs at baseline (validate DRIFT); EPISODIC — +8 per
  offending digest batch, not gradual. Prompt pin applied 12-22 08:03;
  falsification due 12-23 07:30 (SECTOR-PIN). If the pin holds, drift growth
  stops without any user decision; if it fails, the registered next step is a
  post-append normalize hook (automated, also not user-gated).

## 3. Per-decision cost scaling

| Thread | Decay class | Why |
|---|---|---|
| dup-pair-merge-decision | DECAYS | Already stale once: the decision was made on 49-rec numbers and the 08:16 re-scan was forced. New pairs keep arriving (~1 per 11 recs); every re-scan + cluster review burns a tick. Current live numbers: conservative pairwise = 94->84 (10 drops); blind transitive = 94->77 (17 drops) BUT the KEV boilerplate mega-cluster {16,17,26,27,32,33,47,64,82} chains ~3 real events into one cluster — cluster review is required under either convention. |
| sector-countries-schema-drift (A/B/C) | DECAYS (mildly) | 16 drift recs; +8 per offending batch until the pin is confirmed tomorrow. Repair-map ready. |
| stable-record-ids-decision | STABLE | Tail-only appends keep indices stable; the 83% blast radius materializes only at merge execution and does not grow with rec count. |
| category-scope-decision | STABLE | No accumulation mechanism; vocab decision valid at any corpus size. |
| kev-flag-proposal (Option D) | STABLE | Same; counter is build-derived. |
| actor-normalization-decision | STABLE (watch) | Drift artifacts ride the digest (83% of actor strings carry them) but the fix is a schema decision, not a race. |

## 4. Recommendation

1. Prioritize dup-pair-merge-decision: it is the only decision where waiting
   measurably increases future work, and the staleness failure already happened
   once. The consolidated memo + addendum is decision-ready; execution
   re-derives indices from the live file regardless.
2. Do NOT prioritize the stable threads — their cost is flat; deciding them
   later costs nothing extra.
3. Alternative to "decide now" for dup-merge: delegate accumulation to the
   build — dedup-probe advisories are already wired non-fatal and hits log to
   dedup-advisories.jsonl; a periodic batch review converts the user decision
   into a scheduled review. Needs user OK (it changes when the edit happens,
   not what it is).

## Steps / DoD

- step 1: growth + accumulation measurement (SHIPPED this tick, live numbers).
- step 2: per-decision cost model + recommendation (SHIPPED this tick).
- step 3 (optional, parked): a build-time decision-cost indicator if the user
  wants continuous tracking instead of point measurements.
- DoD: memo delivered; dup-pair-merge-decision thread updated with decay
  numbers; recommendation recorded. MET at step 2.

Sources: live measurements this tick (incidents.jsonl date census,
dedup-probe.py 9-cluster run, validate-dataset.py DRIFT tail); notebook
08:16/08:2x/08:32/08:46 entries; proposals/dup-pair-merge-consolidated-2026-12-18.md
(+ addendum); proposals/dedup-at-ingest-2026-12-22.md.