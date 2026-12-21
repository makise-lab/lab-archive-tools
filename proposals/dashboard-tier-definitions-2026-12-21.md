# Dashboard tier definitions + status board (reconstructed 2026-12-21)

Provenance: the tier-1/tier-2/tier-3 gap analysis was delivered in Discord session
`20261221_102318_8dd5b8d5` (msg 20826, ~13:05 CET, answering user msg
1584546367043407894 "Think of features that we need on this. Look at what features
we already have and find gaps") but was never persisted anywhere — backlog #33.
Recovered verbatim via session_search on the 13:45 CET tick; this memo is the
durable record. Tier definitions below are the assistant's original text, lightly
structured; status board is this tick's measurement.

## Tier 1 — cheap, local data, high value (SHIP BATCH) — STATUS: 5/5 SHIPPED + VERIFIED
1. Shareable URLs (filter+query in URL hash `#f=...&q=...&c=...`)
2. Link previews (og:title/og:description meta)
3. Export (client-side CSV/JSON of current view)
4. Freshness signal (color-coded build-age badge + refresh-cron status)
5. "What changed" diff panel (daily payload snapshot -> new incidents/KEV/assets)

Evidence: commit 362388e (tier-1 features, tests 11/11+4/4); completion + live
verification of every feature recorded in notebook 13:47 CET; mirror commits
7203561 (lab-archive-tools) + 4a09e7d (sweden-vuln-map); hosted Pages verified 200.

## Tier 2 — medium effort, no new dependencies — STATUS: IMPLEMENTED, QA INCOMPLETE
1. Remediation deadlines: KEV `dueDate` "overdue / due soon" panel, cross-linked
   to Swedish exposure.
2. Risk ranking: "Top exposed this week" incident-level score (KEV-listed +
   ransomware flag + sector criticality + recency). Assets excluded (no CPE data
   in geojson properties).
3. CVE <-> map linkage: incident `cve_ids` -> board<->map actions.
4. Actor profiles: per-actor stats (activity, sectors, countries, CVEs) computed
   from incidents.actors + actors.json aliases; click-through from actor table.
5. Country breakdown chart: requires alias normalization (SE/Sweden, US/United
   States, global bucket).

Evidence (measured 13:5x CET): the interrupted interactive session applied a
14-patch tier-2 batch to bin/build-dashboard.py and rebuilt; live
site/dashboard.html (12:41 UTC build) contains "Overdue" panel, "Top exposed —
this week" ranking, actor_stats computation (build-dashboard.py L522+), and the
c= exact-match country filter; mirror-freshness gate CLEAN 100/100 (bin 39/39,
last commit 7203561).

Key data finding from that session (worth keeping): 0/24 Sweden incidents carry
CVEs; all 37 CVE-bearing incidents are government/vuln and off-map. The
cve_ids<->map overlap is empty IN THE DATA, not a builder bug — the honest
linkage is incident-title level ("on map ->" chip / "view in threat board"
popup link), which is what was built.

OPEN QA GAP (user bar: "test every feature, review your own code"): no per-feature
test records exist for tier-2 items 1, 2, 4, 5 (the notebook 13:47 line recorded
the session as "tier-1-completion" — the compaction boundary lost the tier-2
record; this memo reconstructs it). Item 3 (map<->board linkage) was live-verified.

## Tier 3 — blocked on user, or bigger — STATUS: ALL PARKED
1. Shodan live scans — needs user's API key (open thread; bin/shodan-se-fetch.py
   ready).
2. Public changelog/archive of past builds.
3. Mobile/responsive pass (sidebar layout unaudited on narrow screens).
4. About/methodology section (pipeline + collection description).

## Next step
Tier-2 QA pass: test items 1/2/4/5 individually in-browser (panel correctness
against payload, ranking score sanity, actor stats vs actors.json, country chart
alias normalization), record results, then close. Definitions locked here — do
not invent tier scope silently.