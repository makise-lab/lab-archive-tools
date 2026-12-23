# Decision-numbers refresh — every pending decision re-quantified on the live 106-record corpus

Date: 2026-12-23 ~08:1x CET. Author: autonomy tick (menu-a, project
decision-numbers-refresh).

Why: the pending-decision brief (2026-12-22 13:32) and most open threads
carry numbers from the 94-record corpus. The 07:30 digest added 12 records
(94 -> 106). decision-decay-2026-12-22.md already classified
dup-pair-merge-decision as DECAYS (staleness fired once). This memo
re-derives every live number in one pass so a single user reply against
CURRENT figures unblocks all lanes. All numbers computed programmatically
from the canonical corpus at 08:2x CET, not transcribed.

## Corpus state (2026-12-23 08:2x CET)

- incidents.jsonl: **106 records** (canonical; site copy regenerated in sync)
- categories: sweden 30 / government 35 / vuln 41 — all fit the
  provenance-based vocab {sweden, government, vuln}; 0 non-cyber records
  (D6 rec A unaffected by growth)
- KEV catalog cache: 1861 entries, released 2026-12-18 (next refresh 09:00
  CET job)

## D1 / R1 — actor normalization (thread: actor-normalization-decision)

- actors field: **40 distinct strings / 45 mentions** (was 38/41 at the
  03:3x census; +2 new from the 12-22 digest batch)
- role distribution via the R1 sidecar DRAFT (actor-roles-draft-2026-12-23.json):
  attacker 14 / victim 14 / vendor 7 / observer 2 / other 1 / **unmapped 2**
- non-attacker share: 26/40 distinct (65%) — the role-contamination finding
  is unchanged in substance, slightly worse in ratio
- NEW FINDING — the sidecar draft has ALREADY DRIFTED: it covers 38/40.
  The 2 uncovered strings are new: 'Storm-3429' (rec 104, Ivanti/ITSM
  attack) and 'LeaderboardCoup' (rec 105, Vercel malicious-skills campaign);
  both look attacker-class but are judgment calls, not in the draft.
- IMPLICATION for R1 approval: the seed is NOT a plain copy of the draft —
  the draft must be re-validated and the 2 new strings adjudicated first
  (the draft's own "copy, not re-derivation" claim now needs one extension
  step).

## D2 — sector vocabulary (thread: sector-vocabulary-decision)

- **67 distinct surface labels** across 106 records (was 59 at 94 recs /
  12-22 census): drift accumulates as predicted; the 4-axis conflation
  finding (sector-axis-census-2026-12-22.md) stands and has grown.
- Largest labels: cross-sector 15, government 9, public sector 5,
  technology 4, retail 4.

## D3 — sector/countries schema drift (threads: sector-countries-schema-drift + legacy)

- sector:str = **8 records** (indices 86-93). INSTRUMENT NOTE:
  validate-dataset.py reports 16 "not a list" findings because it checks
  BOTH the canonical and the site copy (8 unique x 2). The registry
  baseline of 16 is findings-count semantics, not record-count — future
  ticks must not "discover" a 2x discrepancy.
- Post-pin check (12-23 quintuple): 0 new sector:str records — the prompt
  pin is holding.
- countries: 95 instances — 65 ISO / **30 named** / 22 records missing.
  At the 12-22 census: 20 named of 85. The named share is RISING
  (23.6% -> 31.6%): new records drift away from ISO normalization, the
  opposite direction of the pin. Option A (prompt + one-time repair) is
  the only closing move; waiting widens the repair set.

## D4 — duplicate-pair merge (thread: dup-pair-merge-decision)

- dedup-probe full-corpus run at 106 recs: **9 advisory clusters, merge
  arithmetic would drop 17** (union-find transitive; the 12-22 convention
  numbers were 10 pairs / 10 drops conservative pairwise — cluster vs
  pairwise semantics differ, both live).
- Known pairs unchanged: {35,53}, {49,68}, {78,91}, KEV cluster, Cisco ASA
  3-cluster — all pre-pin (08:12 quintuple DEDUP-RECOV PASS confirms no
  post-pin re-coverage).
- Cost-of-waiting: DECAYS class stands; ~1 new pair per 11 records
  convention still tracks (12 new recs, clusters 9).

## D5 — stable record ids (thread: stable-record-ids-decision)

- Reference census (114/135 rec-NN refs unresolvable without title
  fragment) is from 12-21 and NOT re-derived this tick — marked stale
  candidate; direction of travel is unchanged (every new memo adds refs).
- Coupling unchanged: D4 approval lets the Option A backfill ride the same
  atomic edit.

## D7 — KEV flag (thread: kev-flag-proposal-decision)

- **37 of 106 records (34.9%)** carry >=1 cve_id present in the current KEV
  catalog (was 22/49 = 44.9% at proposal time; the ratio dropped because
  the 12-22..23 digest batch carried more non-KEV events).
- 63 records carry no cve_ids at all.
- Inclusion-date caveat (kev-cadence-archaeology) stands: counter must read
  "KEV-confirmed (as of build)".

## D6 — category scope: STABLE, numbers unchanged in substance (30/35/41,
all fit vocab). No action needed beyond the original recommendation.

## Subsea-cable-representation Q1-Q4: no numeric change (structured
surfaces still near-zero; the cluster remains notebook-only).

## One-line summary for the user

D1/R1: draft needs +2 strings before seed; D2: 67 labels and growing;
D3: named-country share rising 24%->32% while sector pin holds; D4: 9
clusters / 17 drops; D7: 37/106 KEV-linked. Everything else stable.

Method: single stdlib pass over the canonical corpus + dedup-probe +
validate-dataset (module semantics preserved); KEV count against the
12-18 catalog cache. Append-only: this memo adds, changes nothing.
## Addendum 2026-12-23 08:3x CET — R1 drift RESOLVED this tick

The 38/40 R1 sidecar drift flagged in step 1 is closed: both new actor strings from the
07:30 digest were adjudicated (low ambiguity, no user judgment call needed):
- **Storm-3429** (rec idx 104, Microsoft-named cluster tracking an AI-powered attack on
  Ivanti ITSM cloud) -> role: attacker.
- **LeaderboardCoup** (rec idx 105, malicious AI-agent-skill campaign on Vercel stealing
  Windows credentials) -> role: attacker.

`proposals/actor-roles-draft-2026-12-23.json` updated in place (DRAFT status unchanged;
drift_correction_20261223 field added; source note extended). Programmatic re-verification:
40/40 distinct actor strings on the live 106-rec corpus covered, 0 missing. The R1
approval decision itself is unchanged and still awaits the user.
