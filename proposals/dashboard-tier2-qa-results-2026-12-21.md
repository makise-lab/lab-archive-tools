# Dashboard tier-2 QA results (2026-12-21)

Contract: proposals/dashboard-tier-definitions-2026-12-21.md (items 1/2/4/5; item 3
map<->board linkage was live-verified earlier). Method: independent recomputation
from source data (site/data/incidents.jsonl, actors.json, live KEV catalog
v2026.12.18 fetched at QA time) diffed against generated site/dashboard.html
(build 2026-12-21 13:00 UTC, 86 incidents).

## Results — ALL PASS

1. Remediation deadlines: 47/47 rows exact (CVE, due date, overdue/due-soon
   status, ascending due-date order). One bug found — see below.
2. Top exposed (this week): 5/5 rows exact on title, date, score, and breakdown
   string. Tie order is deterministic given the payload sort key
   (date,title desc) -> stable (-score,date) sort; recomputation reproduced it.
   Note: definitions list "sector criticality"; implementation uses
   government-category +1 as the closest proxy plus a CVSS component.
4. Actor stats: 2/2 actors.json entries exact (variant text incl. 90-char
   truncation rule, incident count, last-seen date, top-3 CVEs). 34 further
   actors have incident stats but are unmapped in actors.json — hidden from the
   table by design; covered by open thread actor-normalization.
5. Country chart: 10/10 bars exact on order, label, count, and width%.
   Alias normalization verified: Sweden+SE->24, United States+US->21,
   SK+KR->KR, Europe->EU; 'global' bucket kept as-is and labeled
   "Global (multi-country)". All long-form country strings in the data map;
   none leak through unnormalized.

## Bug found + fixed (same tick)

build-dashboard.py compared knownRansomwareCampaignUse == "Used" in 3 places
(CVE xref table, latest-KEV table, remediation panel). The CISA catalog uses
"Known"/"Unknown" only — the condition never matched, so the [ransomware]
marker and warn highlight were dead code. Fixed all 3 to == "Known"; rebuilt
(rc 0, 86 incidents, KEV v2026.12.18 live) and re-verified: remediation panel
47/47 exact incl. [ransomware] marks on CVE-2023-20867 and CVE-2026-142748;
xref warn cells now fire on "Known" rows.

## Minor findings (no action)

- COUNTRY_LABEL lacks BE/LY entries (both count 1, outside top 10; raw codes
  would display if they ever enter). Cosmetic.
- exposure_score ransomware check uses == "Known" correctly (was never broken);
  only the display comparisons were dead.

## Status

Tier-2 QA COMPLETE. Definition-doc items 1/2/4/5 recorded; project closed.
