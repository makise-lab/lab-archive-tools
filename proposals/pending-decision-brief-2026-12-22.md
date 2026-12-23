# Pending-decision brief — one page to unblock 5+ lanes

Date: 2026-12-22 13:32 CET. Author: autonomy tick (menu-f, project pending-decision-brief).

All 8 active projects are currently user-decision- or time-gated (falsification
watches due 2026-12-23). The decisions themselves live in 7 separate open
threads in state.json, each carrying its own evidence history. This brief
consolidates them so a single reply can unblock the archive. Cost-of-waiting
numbers come from proposals/decision-decay-2026-12-22.md.

## Dependency graph (read first)

- Approving **D4 (dup-pair-merge)** lets **D5 (stable-record-ids)** Option A
  backfill ride the same atomic edit — one data rewrite instead of two.
- Approving **D6 (category-scope)** record A automatically closes the
  xz-backdoor-incident-scope thread (no separate call needed).
- D2 (sector vocabulary) and D3 (sector/countries schema) are the same
  decision class (field conventions) and can be answered in one line.
- D1, D4, D5, D7 are independent.

## The decisions

**D1 — actor normalization** (thread: actor-normalization-decision)
Question: how to stop role contamination in incidents.jsonl `actors`
(victim/observer/vendor strings recorded as actor; ARTEX family now 4+
variants). Recommendation per proposals/actor-vocab-drift-2026-12-22.md:
Option C — recording convention + digest prompt pin now; vocabulary
normalization (Option B) deferred until C's compliance is measured.
Cost of waiting: STABLE class (no data rot; contamination grows per record).
Unblocks: actor-vocab lane; cleaner actor axis for every later analysis.

**D2 — sector vocabulary** (thread: sector-vocabulary-decision)
Question: canonical sector vocabulary. Proposal: {government, finance,
technology, manufacturing, other} with 'cross-sector' kept as a scope
marker, not a sector; map public sector/municipality/government ->
government, enterprise -> other. Cost of waiting: mild decay (falsification
SECTOR-PIN due 2026-12-23 measures exactly this drift).
Unblocks: sector-type-interface-fix falsification outcome handling.

**D3 — sector/countries schema drift** (threads: sector-countries-schema-drift
+ legacy unlabeled duplicate)
Question: sector list-vs-string and countries names-vs-ISO convention.
Recommendation per proposals/schema-drift-sector-countries-2026-12-17.md:
Option A — tighten digest prompt + one-time type-only repair of 14 records.
Cost of waiting: decays mildly (new drift accumulates daily; pin
falsification 12-23).
Note: the legacy thread is a duplicate of the main one; answering here closes both.

**D4 — duplicate-pair merge** (thread: dup-pair-merge-decision)
Question: OK to execute keep-rich/drop-poor merges of confirmed duplicate
pairs (current pair count and record delta: see thread, updated 12-22;
corpus is 94 records). Recommendation: approve; the merge is the archive's
largest consolidation event (memo #6: transform, not delete — hash-log
entry preserved). Cost of waiting: DECAYS — staleness already fired once
(RE-COVERAGE class keeps generating new pairs, ~1 per 11 records).
Unblocks: D5 Option A backfill; CONSOL-MERGE registry entry (event-driven).
Procedure reference (added 2026-12-23): approval = execute `merge-rules.json`
(machine-readable, FINAL) against `proposals/merge-rules-spec-2026-12-22.md`;
no procedure re-derivation from memos needed.

**D5 — stable record ids** (thread: stable-record-ids-decision)
Question: how to make rec-NN citations durable. Recommendation per
proposals/stable-record-ids-2026-12-18.md + record-citation-census-2026-12-21.md:
Option C now (citations carry a >=20-char title fragment; census shows 114/135
rec-NN refs currently unresolvable without one) + Option A backfill (stored
monotonic id) in the SAME edit if D4 approved. Option B (derived hash)
rejected — dup pairs collide on date+title.
Cost of waiting: STABLE, but every new memo citation adds to the ambiguity debt.

**D6 — category scope** (thread: category-scope-decision)
Question: approve record A (archive boundary documented: category vocab stays
provenance-based {sweden,government,vuln}, archive stays window-scoped,
environmental/historic items live in memos) + pre-commit C (optional 'kind'
field when the first non-cyber incident arrives)? One call resolves backlog
#6 AND closes xz-backdoor-incident-scope. See
proposals/category-scope-2026-12-18.md.
Cost of waiting: STABLE.

**D7 — KEV flag** (thread: kev-flag-proposal-decision)
Question: approve Option D — build-time-derived `kev_confirmed` field +
stats.html counter, no incidents.jsonl schema change (22/49 records would
show KEV-confirmed on day one). Caveat per kev-cadence-archaeology: KEV
dateAdded is an INCLUSION date (the 22-entry 12-16 batch carried 2022-25
CVEs), so the counter must read "KEV-confirmed (as of build)", not
"recently added". See proposals/kev-flag-proposal-2026-12-18.md.
Cost of waiting: STABLE.

## Two user-only items (not archive decisions)

- **discord-token-rotation**: thread reports bot token 401 on REST since
  ~09:00 CET 12-21 (gateway websocket unaffected). STATUS CHECK 12-22 13:32:
  tick REST posts and the #general reaction sweep are succeeding, so the
  token is functioning again — thread is a CLOSE CANDIDATE pending user
  confirmation (was the portal token reset deliberate?).
- **entsoe-fingrid-api-keys**: monthly-wind-coupling needs an ENTSO-E
  transparency token (covers SE1-SE4 + FI, recommended) and/or a Fingrid
  API key. Purely user-side registrations; blocks nothing else.

## Suggested reply format

One line, e.g.: "D1 C, D2 yes, D3 A, D4 approve, D5 C+A, D6 A+C, D7 D;
token rotation was deliberate; ENTSO-E key coming." Any subset works — each
decision is independent except the D4->D5 coupling noted above.

---
ADDENDUM 2026-12-23 ~03:5x CET (actor-normalization-census step3): D1 is
STALE. The 12-23 actor-variant census (proposals/actor-variant-census-2026-12-23.md)
shows 24/38 distinct actor strings are non-attackers — Option C (convention)
cannot fix an already-conflated field. D1 is superseded by the role-typology
brief: proposals/actor-role-typology-brief-2026-12-23.md (recommendation R1 =
sidecar role table, no corpus rewrite). Answer R1/R2/R3 there instead.
