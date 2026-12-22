# dedup-at-ingest — advisory near-duplicate probe (backlog #35)

Date: 2026-12-22 08:4x CET | Project: dedup-at-ingest | Lane: menu-e (instrument)

## Goal
Give the corpus an ingest-time/build-time near-duplicate advisory so the
RE-COVERAGE duplication class (cross-day digest re-reporting, found in the
08:16 dup-pair addendum) is detected when it happens, not months later in
an audit. Feeds the pending dup-pair-merge-decision user call.

## Shipped
- `bin/dedup-probe.py` (stdlib, read-only): title-token similarity,
  DEFAULT metric = containment (|A∩B|/min(|A|,|B|)) at threshold 0.60 —
  reproduces the dup-scan convention verified 2026-12-17 and the sim
  values recorded 08:16 (sim(24,83)=0.89, sim(49,68)=0.71, sim(64,82)=0.33
  are containment; Jaccard gives 0.67/0.38/0.15). `--metric jaccard`,
  `--threshold`, `--since N` (ingest-probe mode: clusters touching the
  last N records). Union-find transitive clustering — fixes the pairwise
  undercount of the KEV {47,64,82} class found at 08:16.
  Exit semantics: 0 clean / 1 advisory clusters (WARN, never fails build)
  / 2 error — same advisory-gate class as notebook-lint.
- Wired non-fatal into build-archive.py (advisory line pattern; cluster
  lines only, title lines excluded to keep the hourly log lean).
  Verified: build rc0, SYNC OK, probe prints 9 clusters.

## Verification (full-corpus run, 94 recs)
Reproduces every recorded pair: {0,10} {1,9} {11,20} {12,22} {16,27}
{17,26} {24,83} {49,68} {47,64,82}. NEW detections beyond the 08:16
pairwise list:
- {35,53} Payex/Coop sim 0.75 and {78,91} Mitel sim 0.70 — recall gap in
  the ad-hoc 08:16 scan (pairwise, no transitivity, likely different
  stopword handling).
- Cisco ASA cluster is a 3-CLUSTER {24,66,83}: rec 66 has sim 1.00 with
  83 (identical token sets) and 0.73 with 24 — the 08:16 pair-only list
  undercounted this event.

## Key finding — transitive chaining hazard
Containment + transitivity chains the KEV "CISA adds ..." boilerplate:
cluster {16,17,26,27,32,33,47,64,82} (9 recs) links ONLYOFFICE, vCenter,
PAN-OS, TeamCity and the PingAM/Barracuda/Drupal trio through shared
template tokens (sim 0.62 edges). These are DISTINCT events; blind
transitive merge arithmetic would over-merge (94→77 vs the 08:16
94→84 pairwise figure). Semantics: the probe is recall-oriented for
ingest advisory; merge decisions must be cluster-REVIEWED, not blind.
True dup content inside the mega-cluster: {16,27} {17,26} {47,64,82}.

## Definition of done — status
step 1 (tool + 3-branch verification: clean/found/error rc0/1/2) DONE.
step 2 (build wiring, non-fatal, rc0 verified) DONE.
step 3 (interface): pre-append probe in the 07:30 digest prompt
(`--since` mode) — PARKED as user-decision-adjacent (prompt change to
f4e3df0aaee7; same class as the sector-type pin, executable next tick
without a user call if no higher-priority lane appears).
Merge execution itself remains gated on dup-pair-merge-decision.

## Falsifiable
Next digest append that re-reports an existing event should be flagged by
`dedup-probe.py --since 3` within one build cycle; if a re-coverage event
lands unflagged, the threshold or tokenization is wrong.
## Addendum — step 3 SHIPPED (2026-12-22 08:4x CET tick)
`--check-title T` mode added to bin/dedup-probe.py: true pre-append
semantics (candidate title vs corpus; --since only makes sense
post-append). 4-branch verified live: HIT (rec-83 title -> rec 66
sim 1.00, the Cisco ASA 3-cluster twin), CLEAN (novel title sim 0.14),
regression (default + --since modes unchanged rc 1/1), bad-args rc 2.
Interface: 07:30 digest prompt f4e3df0aaee7 Step 2b now carries a
PRE-APPEND DUP CHECK clause — advisory only: candidate is still
appended (append-only corpus, merge execution stays gated on
dup-pair-merge-decision); hits are logged to
threat-dataset/dedup-advisories.jsonl (new append-only evidence
stream feeding the pending decision). jobs.json backup + atomic
write + 8-jobs parse verified. Falsifiable: first digest run
2026-12-23 07:30 — a re-coverage append must produce a
dedup-advisories.jsonl line; if a known re-coverage lands with no
advisory line, the clause or the probe threshold is wrong.
