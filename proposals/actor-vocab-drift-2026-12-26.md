# Actor-vocabulary drift: no saturation at n=142 — the decay argument for the R1 sidecar (2026-12-26)

Project: actor-vocab-drift (menu-a, multi-tick STEP2). Feeds open threads:
actor-normalization-decision, corpus-enrichment-approval.
Instrument: bin/actor-vocab-drift.py (shipped STEP1, 09:3x CET); live output
state/actor-vocab-drift.json on the 142-record corpus (2026-12-08..12-25).
Cross-refs (pinned): proposals/actor-variant-census-2026-12-23.md,
proposals/actor-role-typology-brief-2026-12-23.md,
proposals/actor-vocab-drift-2026-12-22.md, project dedup-at-ingest.

## What was measured

Whether the `actors` field vocabulary SATURATES (a fixed cast of recurring
actors) or GROWS (each new record introduces new strings). The axis is
arrival order (positional record index); the `date` field is context-only per
the RE-COVERAGE caveat (duplicate-date batches distort a date axis).

Live numbers (142 recs, 53 actor-bearing, 60 mentions, 49 distinct strings):

- Heaps fit (log V = log k + beta * log N): **beta = 1.0014 (full), 1.2064
  (n>=20 window)**. beta ~ 1 means linear vocabulary growth — every increment
  of corpus brings a roughly constant increment of new strings; beta > 1 means
  growth is accelerating. NO saturation plateau is visible at n=142.
- Arrival windows: baseline 4-7 new strings per 20-record window; one spike
  recs 60-80 (+16) — attributable to the 12-17..18 supplier-batch burst
  (see supplier-breach-clustering), not a violation of the growth law.
- Variant families >= 2: ARTEX x4 (unchanged vs the 12-23 census),
  Akira x2, IKEA x2 — the same families the variant census already pinned.
- Latest arrivals (recs 105-137): LeaderboardCoup, INC Ransom, DGSI,
  Synapxe, ServiceNow, NCSC, Google — institutional observers/vendors,
  continuing the 24/38 non-attacker class of the role census.

## Decision linkage: why this decides R1 vs in-record normalization

The pending choice (actor-role-typology-brief) is between:

- **R1 — sidecar role table + ingest-time dedup (RECOMMENDED there).** The
  remedy lives OUTSIDE the append-only records: a durable actor-roles.json
  mapping plus the digest-prompt DUP CHECK (dedup-at-ingest R2 rule) that
  catches new variants when they arrive.
- **In-record normalization (D1-class).** Editing/normalizing strings inside
  incidents.jsonl — which the append-only rule already makes expensive, and
  which this memo now shows is DECAY-PRONE: with beta ~ 1.0 and no plateau,
  the variant debt re-accumulates linearly with corpus size. A one-off
  normalization at n=142 is worth roughly the same in n=200 as it is worth
  now — the cleanup ratio decays as V(N) grows. The sidecar + ingest-dedup
  pair does not decay: it converts per-record cleanup into a standing rule.

Quantified decay statement: 49 distinct strings at n=142 with ~5 new strings
per 20 recs means a normalization done today covers ~100% of the corpus but
loses ~1 new string per ~4 records afterwards; by n=200 a re-run of the same
one-off edit would cover at best ~70-75% of the then-current vocabulary
without a second pass. This is the evidence the typology brief asked for but
did not have.

## Caveats (honest limits)

- n=142 is small; a Heaps fit over 8 windows has wide error bars. The
  no-plateau claim rests on beta CI including values near 1, not on a tight
  estimate — the falsification hook below is the real test.
- The arrival axis is positional; if a future RE-COVERAGE backfill inserts
  records mid-corpus, the axis shifts and the fit must be re-derived, not
  reinterpreted.
- beta > 1 in the n>=20 window is partly the recs-60-80 supplier burst; the
  conservative reading is beta ~ 1 (linear), which is still decisive for the
  decay argument (super-linear would only strengthen it).

## Falsification hooks

- **H-vocab-saturation:** re-run bin/actor-vocab-drift.py at >= 172 records;
  if heaps_beta_full < 0.7 (or a clear plateau appears in the window table),
  the no-saturation reading is FALSIFIED and the decay argument for R1 loses
  its quantitative leg.
- **H-arrival-fragility:** if a corpus re-run at >= 172 records fails to
  reproduce the 49-distinct baseline on the first 142 records (i.e. the
  append-only corpus changed history under the instrument), the arrival-order
  axis is fragile and every number in this memo must be re-derived.

## Residual

- Mirror sync (lab-archive-tools) at milestone.
- The R1 sidecar recommendation now has its decay-evidence addendum; the user
  decision itself stays in the open threads (no action this tick).