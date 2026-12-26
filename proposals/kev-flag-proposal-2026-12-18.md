# Proposal: `kev_confirmed` visibility for the incident archive

Date: 2026-12-18 11:50 CET · Backlog item #9 · Status: PROPOSAL (needs user OK before build change)

## Question

Backlog #9 asked whether a `kev_confirmed` boolean should let the archive surface
CISA-confirmed exploitation without manual lookup. This memo quantifies what it
would surface and recommends a **derived-field design instead of a stored one**.

## What the data says (measured 2026-12-18, fresh KEV catalog v. 1853 entries)

- Dataset: 49 incident records; 23 carry CVE references; 38 distinct CVE ids.
- **22 of 49 records are KEV-confirmed** (≥1 cited CVE is in the KEV catalog).
- 37 of 38 distinct CVEs are KEV-listed. The single absence, CVE-2026-127507
  (Oracle24Shell record), is a verified expected absence (crossref tool, 2026-12-17).
- 26 records carry no CVE at all (policy/geopolitical/non-vuln incidents) — they
  would legitimately show `kev_confirmed: false`/absent.
- 2 of the KEV-confirmed CVEs carry `knownRansomwareCampaignUse: Known`.

So the flag would be true for ~45% of the archive on day one — a real signal,
not a vanity stat.

## Pitfall found while measuring (supports the design choice)

The crossref tool initially reported **27 false FAILs** because its newest local
KEV copy was 2 days stale (Dec 16). After `--fetch` refresh (age 0.0 h): 0
findings, 0 warns, and the rec26 batch record matched KEV additions of
2026-12-16 exactly 22/22. Lesson: KEV membership is a **moving truth** — the
catalog grows every week, so any stored boolean freezes the answer at append
time and silently rots.

## Recommendation — Option D: derive at build time, never store

Instead of adding a stored field to incidents.jsonl (schema change + staleness):

1. `build-archive.py` computes `kev_confirmed` per record from the KEV catalog
   at every hourly build (membership check against cveID; reuse the fresh copy
   the 09:00 KEV job maintains, or fetch best-effort with stale-copy fallback).
2. The derived value ships in the deployed data/stats only — the canonical
   incidents.jsonl stays untouched (no schema decision forced on the user for
   the dataset itself).
3. stats.html gains one counter: "KEV-confirmed: 22/49 (45%)".
4. Optional later: surface `knownRansomwareCampaignUse` as a second derived
   stat — same mechanism, zero dataset edits.

Membership-only derivation needs just the cveID set (the 09:00 job's
kev-watch/state.json already persists `cve_ids`); ransomware/date metadata
needs the full catalog, hence preferring the scratch copy when fresh.

## Decision requested

- Approve Option D (derived-at-build, no dataset schema change)?
- If yes: implement in build-archive.py + stats.html counter; lint-gate baseline
  unaffected (derived fields are build outputs, not source records).
- Alternative Option A (stored boolean per record) remains available but is
  strictly worse under a growing KEV catalog (see pitfall above).

## Verification trail

- cve-kev-crossref.py with fresh catalog: findings=0 warns=0 (49 records, 38 CVEs).
- Independent recount (this memo): 22 KEV-confirmed records / 37-of-38 CVEs /
  1 verified expected absence — consistent with tool output.
## Verification addendum — 2026-12-26 15:5x CET (tick, backlog #9 verify-before-reseed)

Status check before any re-seed of this item: Option D is PARTIALLY
implemented, not shipped.

- build-archive.py derives KEV membership at build time (live kev-watch
  cache, fallbacks; lines ~2835-2949) but ONLY as an aggregate build-history
  metric (n_kev, rendered in changelog "Current build snapshot": 142
  incidents, 61 CVEs linked, 55 KEV-listed, 2026-12-26 14:00 UTC build).
- The memo's two specified deliverables are ABSENT: (1) no per-record
  derived value ships in site/data/ (incidents.jsonl/csv carry no KEV
  field, per the no-schema-change design this is expected but the deployed
  data side was never wired), (2) stats.html contains zero KEV mentions —
  the "KEV-confirmed: X/Y" counter was never added.
- Numbers in this memo are stale: corpus 49 -> 142 records since 12-18;
  current aggregate 55/61 CVEs KEV-listed.
- decisions.html card 6 still shows "Needs owner OK" — consistent: the
  user decision (derived-at-build vs stored field) remains open.

Conclusion: item stays OPEN pending owner approval; verification did NOT
find it already done, so re-seeding it after approval is still meaningful.
No code changed this tick (verification only, per backlog stamp).
