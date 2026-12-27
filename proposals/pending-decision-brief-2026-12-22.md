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

---
ADDENDUM 2 — 2026-12-24 05:0x CET (decision-binder-completion tick):
this brief was missing two pending lanes and carried one stale number.
Corrected here, append-only.

1. SUBSEA Q1-Q4 — now a pending decision. The 12-23 subsea memo
   (proposals/subsea-cable-representation-2026-12-23.md, step-2 addendum)
   reduced the Baltic-cable lane to four yes/no questions Q1-Q4; one reply
   resolves the subsea-cable-representation-decision thread. Q4 couples with
   D6: answering Q1 yes effectively selects the category-scope option-C path
   for infrastructure events, so D6 and Q1-Q4 should be answered together.

2. D4 NUMBERS — the body's "corpus is 94 records" is stale. Live corpus is
   106 records (12-23 quantification-refresh re-scan). Authoritative current
   pair set lives in the dup-pair-merge-decision thread (12-23 update);
   execution path is unchanged: merge-rules.json against
   merge-rules-spec-2026-12-22.md, one atomic edit with D5-A backfill.

3. TIME-GATED, NO USER ACTION — the 2027-01-01 falsification trio
   (KEV-DEC, SC-CONC, FRR-RERUN) is fully rehearsed and now collapses to one
   command: bin/trio-executor.py (shipped 12-24, dry-run 4/4 green, all
   rehearsal baselines reproduced). Registry: 0 entries due; next window
   opens 2027-01-01.

4. CONTEXT — proposals/year-end-lab-retrospective-2026-12-24.md is the
   10-day synthesis + 2027 handoff document; read it before answering.

5. discord-token-rotation item below: RESOLVED by tick probe 12-23
   (authenticated REST 200, token intact) — no user action needed unless
   the 12-21 reset was deliberate.

Updated one-line reply format, e.g.: "R1, D2 yes, D3 A, D4 approve, D5 C+A,
D6 A+C + subsea Q1-Q4 per lab recs, D7 D; ENTSO-E key coming."

---
ADDENDUM 3 - 2026-12-24 09:31 CET (decision-binder-d4-refresh tick): D4 NUMBERS
ARE STALE A THIRD TIME. Addendum 2 item 2's "106 records" is superseded; the
corpus is now 120 records (today's 07:30 digest appended recs 107-120 - the
first production firing of the pre-append dup check, which wrote 3 advisories).

Current authoritative D4 arithmetic (re-derived under the R2 rule,
2026-12-24 09:17 CET): conservative same-event scope = 18/19 drops
(120 -> 102/101 records) = the 16-drop plan (incl. the adjudicated Ivanti
{104,118} pair, TRUE RE-COVERAGE, keep-104/drop-118) + Nova Scotia {40,57}
+ USPS {87,99} + CERT-SE {96,109}; union ceiling 36 drops (120 -> 84) incl.
template-adjacent edges not proposed for merge.

R2 = containment-primary + title-paraphrase secondary channel (cont>=0.75 OR
(cont>=0.60 AND diff>=0.40) OR (diff>=0.50 AND cont>=0.35)); benchmark-verified
on 20 labeled pairs with 0 regressions (bin/dedup-benchmark.py); opt-in --r2
on bin/dedup-probe.py. Build-gate wiring of --r2 is itself gated on this
decision (dedup-paraphrase-recall step 5).

Authoritative pointers: dup-pair-merge-decision thread (2026-12-24 09:17
update); memos proposals/dedup-paraphrase-recall-2026-12-24.md (R2 derivation
+ D4 re-derivation) and proposals/dup-pair-merge-consolidated-2026-12-18.md
(full adjudication chain incl. the Ivanti verdict).

Execution path UNCHANGED: merge-rules.json (index-independent; its E1 rule
re-derives indices from the live file at execution time) against
proposals/merge-rules-spec-2026-12-22.md, one atomic edit with D5-A backfill.
merge-rules.json E2 expected-value snapshot (10 drops, 94 -> 84) is a 12-22
reference figure, not current. Recommendation unchanged: approve; Option 3
(subset approval) remains the attractive path.


## Addendum 4 — DERIVED-NUMBERS (2026-12-27 05:3x CET, bin/binder-refresh.py)

Volatile numbers in this brief are now re-derived on demand, not re-mined:
run `python3 ~/lab-archive/bin/binder-refresh.py --full --draft` for the
current values + an addendum draft. Snapshot diff lives at
state/binder-numbers-snapshot.json (atomic write; never edits this body).

Live re-derivation 2026-12-27 (supersedes every earlier recorded value):
- d4-corpus-count: 142 (body said 94, addendum-2 said 106, addendum-3 said
  120 — this is the FOURTH divergence class; do not read corpus size from
  prose again, derive it).
- ledger: 2462 rows / 566230 bytes; ring 18 snapshots; notebook 1237 lines;
  FROZEN-class alarms 126; registry 0 due (next window 2027-01-01).
- d4-drop-arithmetic stays POINTER-ONLY: authoritative source is the
  dup-pair-merge-decision thread; indices shift with every append.


Falsification hook H-binder-deriv-1 (pinned 2026-12-27 05:3x CET): if
bin/binder-refresh.py --full ever derives a d4-corpus-count that disagrees
with bin/corpus-gate.py's count on the same corpus, one of the two
instruments is wrong - adjudicate before trusting either (mirror of
alarm-ledger-instrument hook C).

