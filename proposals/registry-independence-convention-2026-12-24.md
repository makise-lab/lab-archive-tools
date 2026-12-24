# Registry independence convention — auditing every pending check's machinery (Adrian pattern)

Date: 2026-12-24 06:4x CET | Lane: menu-e (instrument convention) | Status: SHIPPED (one-tick)
Origin: backlog #38 (2026-12-23 13:3x tick, berger-replication-instrument-artifacts memo residue),
parked for "the next runbook edit window" — this is that window.
Companion: proposals/berger-replication-instrument-artifacts-2026-12-23.md §2b.

## 1. The convention

Adrian & Matthews confirmed Berger's alpha rhythm through their OWN amplifier chain
(independently designed instrument), not by calibrating against Berger's apparatus.
Mapped onto the falsification registry:

- An entry whose check RE-DERIVES the claim through independent machinery
  (fresh raw-data fetch and/or a fresh implementation) is STRONG.
- An entry whose check merely RE-RUNS the original extractor on the same data path
  is WEAK — it is Berger-calibrating-his-own-apparatus: a bug or bias in the original
  code path reproduces the original verdict mechanically, confirming nothing.

Lab precedents for the strong form: the rec-26 VM-edge-404 lesson (one vantage is not
proof; check-source-links.py second-vantage class), and the 2026-12-23 13:19 SvK CKAN
datastore re-probe (publication-lag claim re-derived from raw rows instead of the
earlier availability inference).

## 2. Two-axis audit of every PENDING/BLOCKED entry (2026-12-24, live registry)

Axis D (data freshness): does the check read freshly fetched raw data?
Axis E (extractor independence): is the computing tool a fresh implementation,
or the same tool that produced the original claim?

| Entry | Check | D | E | Verdict |
|---|---|---|---|---|
| WIND-P1 | bin/wind-coupling.py --p1 after prerequisite re-fetch | FRESH (ci-aggregates-fetch + svk-frr-backfill re-run pulls raw rows) | FRESH (wind-coupling.py built 12-24, regression-verified 16/16 vs 12-21 memo table — calibrated to old numbers, independent code path) | STRONG |
| WIND-P2 | bin/wind-coupling.py --p2p3 | FRESH (same prerequisite pass covers pinned window) | FRESH (same tool) | STRONG |
| WIND-P3 | bin/wind-coupling.py --p2p3 | FRESH | FRESH | STRONG |
| KEV-DEC | bin/kev-cadence.py | FRESH (kev.json cache refreshed daily by 09:00 job from CISA catalog) | SHARED (same extractor family as the 12-19 claim) | ACCEPTABLE — metric is a monotonic count of dateAdded against the authoritative catalog; extractor bias cannot manufacture the verdict; claim already mechanically pre-resolved (count 51 at 12-22) |
| FRR-RERUN | bin/svk-frr-backfill.py && bin/frr-trend.py | FRESH (backfill pulls SvK datastore raw rows, idempotent rc0 verified 12-23) | FRESH (frr-trend.py built 12-23, reproduces all 12-19 memo numbers incl. hidden slope convention) | STRONG |
| P-GAP | bin/inclusion-lag.py | FRESH (reads live incidents.jsonl, which grows) | SHARED (same tool as the 12-21 baseline) | ACCEPTABLE — metric is a date-difference percentile; simple computation, low extractor-bias surface; baseline recorded (80.3%, n=76) |
| SC-CONC | bin/source-concentration.py --recent-days 14 | FRESH (live corpus window) | SHARED (same tool as the 12-21 audit) | ACCEPTABLE — HHI is a mechanical sum-of-squares; the rehearsal baseline (0.0264 n=105) pins the null |
| NORD-DK-AAR | manual web survey (Energinet/Energistyrelsen) | FRESH (human vantage, new sources) | FRESH (no extractor) | STRONG (gold standard: independent vantage by construction) |
| BALT-NBCC-SE | manual web survey (RIA/CERT.LV/MCF/NBCC) | FRESH | FRESH | STRONG |
| CONSOL-MERGE | build line 'citation-index: ...' | FRESH (post-merge corpus) | SHARED (citation-index.py is both claim-producer and checker) | WEAK-ACCEPTABLE — event-driven and blocked on dup-pair-merge-decision anyway; when executed, the merged records' citations should be spot-verified by hand (the merge itself is the hand-verified edit) |

Result: 5 STRONG, 4 ACCEPTABLE (shared extractor, mechanical metric), 1 WEAK-ACCEPTABLE
(blocked; hand spot-check clause added). No entry needs a check-line rewrite; the
ACCEPTABLE class is acceptable because each shared-extractor metric is simple enough
that an extractor bug would have to be exotic to flip the verdict.

## 3. Convention (stamped into prediction-registry.py docstring, additive)

When writing or revising a registry entry's check line:
1. Prefer fresh raw-data re-fetch + fresh implementation (the Adrian pattern).
2. If the check must reuse the original extractor, the metric must be mechanical
   (count, percentile, sum-of-squares) and the memo must say why extractor bias
   cannot flip the verdict.
3. Manual source surveys are the strongest form — prefer them when the claim is
   about published documents.
4. Never stamp a check that re-runs the claim-producing tool on unchanged data
   (pure tautology class — no entry currently in this class).

## 4. Definition of done

- [x] Audit every PENDING/BLOCKED entry on both axes (table above, live registry 12-24).
- [x] Convention note appended additively to bin/prediction-registry.py docstring.
- [x] Mirror lab-archive-tools synced + pushed + gh-api verified.
- [x] Notebook line + state.json.

No data change, no registry status change, no user decision required. Backlog #38
consumed.