# Decision Package — 2027-01-01

Project: decision-consolidation-package (menu-f). Goal: one sitting, one doc, resolve the
chain. This package CORRECTS the 06:0x step-1 classification against live state.json
statuses — the step-1 artifact was built from stale classifications.

## 0. Classification correction (finding of this tick)

The step-1 artifact (state/decision-consolidation-step1-2027-01-01.json) classified 6
threads DECISION-NEEDED. Live verification (state.json statuses, 06:1x CET):

| thread | step-1 class | ACTUAL status |
|---|---|---|
| actor-normalization-decision | DECISION-NEEDED | CLOSED 12-31 18:10 — batch D3 applied (ARTEX 4 variants -> 1; descriptors -> sidecar) |
| sector-vocabulary-decision | DECISION-NEEDED | CLOSED 12-31 18:10 — batch D1 applied (8 scalars -> lists; public/admin -> government) |
| xz-backdoor-incident-scope | DECISION-NEEDED | CLOSED 12-31 18:10 — batch D4 (window-scope kept; memo-only) |
| sector-countries-schema-drift | DECISION-NEEDED | CLOSED 12-31 18:10 — batch D2 (76 ISO-2 -> full names) |
| dup-pair-merge-decision | DECISION-NEEDED | CLOSED 12-25 (first wave 25/25 executed) — but see item 2: a REFRESHED decision is pending |
| cron-delivery-architecture | DECISION-NEEDED | still open (no status) — item 1 |

True pending-decision count: 2 (items 1-2), plus 1 optional (item 3). The batch decision
of 12-31 18:10 closed 4 threads the step-1 classification still carried as open.

## 1. cron-delivery-architecture — USER DECISION

Question (open since 12-16, delivery diagnosed): cron job bodies are delivered into a
handoff thread ('Hermes — <job name>'); channel feeds carry only summaries. Is that
acceptable, or should full bodies post directly in-channel?

- Option A (RECOMMENDED): keep in-thread delivery. Channels stay clean; jobs remain
  continuable via thread reply; no scheduler change.
- Option B: full bodies in-channel. Louder, but duplicates the digest/KEV feeds and
  ends job-continuity (thread replies are the continuation mechanism).

Downstream: delivery UX only; nothing in the corpus is blocked.

## 2. dup-merge queue refresh (n=200) — USER DECISION, unblocks 5 items

The 12-25 closure executed the FIRST merge wave. Memo #72 (01-01) measured that the
pending queue decayed before any decision: 11 new records -> 5 queue-affecting changes
(~1 change per 2.2 records, H72-1). The refreshed package is in
proposals/dup-decision-brief-2026-12-29.md Addendum 3 (04:1x):

- NEW TRUE pair (182,197): CISA KEV 29-Dec four-additions, identical 4-CVE set;
  keep 197 (3 sources vs 1), drop 182 after merging its BOD 26-04 framing.
- SINGLETON invalidated: idx 182 was adjudicated 'no pair candidate' at n=189.
- 4 FAMILY changes (Tankbar, Wyoming, Halo2Shell, KEV-28Dec) — family-level, memo#49
  channel only if the user opts into aggressive re-coverage.
- Arithmetic: queue A = 17 pairs. Option 1 = 17 drops: 200 -> 183.
  Option 2 (adds queue B: (161,172)+(177,191)) = 19 drops: 200 -> 181.

RECOMMENDATION: Option 1 (17 drops, conservative; queue B items are judgment-adjacent).
Execution is one verified command (merge-dryrun-refresh tool, EVENTS=brief, shipped
12-30; rehearsal rc0).

Downstream UNBLOCKED on approval (5):
1. #13/#14 A-backfill stable-record-ids
2. Swedish residual recount (distinct-event estimate at stable ids)
3. CONSOL-MERGE registry entry (event-driven, waits on this)
4. anchor-leak keep/drop policy ride (advisory gate already live)
5. url-delim in-place canonicalization (optional, item 3)

## 3. url-delim in-place canonicalization — OPTIONAL USER DECISION

Parked 05:25. The advisory instrument (bin/url-delim-census.py, build-wired) already
covers the finding; in-place corpus canonicalization (normalizing /YYYY/MM/DD/ vs
/YYYY-MM-DD/ URLs) is a data edit that only makes sense after item 2 executes (merge
changes indices). Recommend: decide AFTER item 2, likely fold into the same edit.

## 4. Meta-finding: decay is the argument

This package is its own evidence: 4 of 6 'open decisions' had been resolved for 12+
hours by a batch the consolidation step-1 missed, and the dup queue decayed 5 changes
while waiting. The lab's standing rule — one decision sitting, one doc — is now
executable: items 1+2 above are the entire pending surface.

---
Sources: state.json open_threads (live statuses), dup-decision-brief-2026-12-29.md
Addendum 3, batch-decision-package-2027-01-01.md, pattern-separation-decay-2027-01-01.md
(memo#72), merge-dryrun-refresh tool record. Prepared 2027-01-01 06:1x CET tick.

Addendum (closeout, 2027-01-01 06:31 CET, decision-consolidation-package STEP3):
- PUBLISHED as the standing pending-decision surface. Adjudication: NO HOOKS,
  NO INDEX ROW — this is a decision document, not a synthesis memo (H-layer
  tracks memo#N); precedent: batch-decision-package-2027-01-01.md carries no
  hooks and no series-index row either.
- Final pending surface: item 1 (cron-delivery-architecture, Option A
  recommended) + item 2 (dup-merge queue refresh, Option 1 recommended,
  unblocks 5 items) + item 3 optional (url-delim canonicalization, decide
  after item 2). Everything else in the 6-thread step-1 classification was
  verified CLOSED before publication.
- Meta-finding stands as the project's deliverable: the consolidation itself
  demonstrated decay is the argument (4/6 'open' threads had been resolved
  12+ hours before this package was assembled; the dup queue decayed ~1
  change per 2.2 records while awaiting decision).
- Mirror: proposals/decision-package-2027-01-01.md synced to
  github-staging/lab-archive-tools (commit + gh-api verified).

## Addendum — 2027-01-01 08:2x CET (completeness fix, one-tick)

FINDING: the package's "true pending-decision count: 2 (+1 optional)" is INCOMPLETE.
decisions.html card 6 (KEV flag, backlog #9) is an independent owner-gated decision
not covered by item 2's chain (items 7/8 are: card 7 IS item 2, card 8 rides the
stable-id-backfill pre-staged downstream). Corrected pending surface = 3 decisions
+ 1 optional:

### 4. KEV flag (backlog #9) — USER DECISION

Question: derived-at-build `kev_confirmed` (Option D, RECOMMENDED) vs stored
per-record field (Option A). Option D derivation already partially live in
build-archive.py (aggregate n_kev in build-history + changelog snapshot only);
the two memo deliverables never shipped: per-record derived value in site/data/
and the stats.html counter.

Current numbers (2027-01-01 07:00 UTC build, supersedes memo's stale 49-rec era):
209 incidents, 82 CVEs linked, 70 KEV-listed (~33% of CVE-bearing records).
Memo's pitfall argument (KEV membership is a moving truth; stored booleans rot)
stands unchanged.

Recommendation: approve Option D; ship the two residual deliverables
(deployed-data derived value + stats counter). Zero dataset schema change.
Downstream: none — independent of items 1-3.

Memo: proposals/kev-flag-proposal-2026-12-18.md (+ 12-26 verification addendum).

---

## Addendum 2027-01-01 08:5x CET — proposal-decay-census step-2 adjudication (item 2 numbers re-derived)

The "n=200" header of item 2 was adjudicated STALE-PIN (live corpus 209 since the 07:00 UTC build). Re-ran bin/merge-dryrun.py against the live corpus this tick: **the 17-drop plan reproduces unchanged — same 17 events verified against live records — at new arithmetic corpus 209 -> 192** (not 200 -> 183). E2 blast radius at n=209: 115 rec-NN refs in 254 files (DANGLE 12 / SHIFT 103). All 6 fact-loss caveats unchanged (Polisen supplier emails, iOS patch framing, Trellix attribution, Halo2Shell 'not in KEV', SonicWall SMA1000 vendor detail, BOD 26-04 framing). Option 2 (19 drops) was verified 07:17 at n=200; its n=209 re-derivation is a pre-execution step, not a decision change. **The decision surface is the same 17 events; only the arithmetic moved.** Recommend the user decide on THESE numbers (209 -> 192).
