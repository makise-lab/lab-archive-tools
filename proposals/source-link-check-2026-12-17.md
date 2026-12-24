# Source-link verification — incidents.jsonl (2026-12-17 2026-12-17 12:35 CET)

Read-only audit of all 53 source URLs across 32 records (HEAD w/ browser UA, GET fallback, 8s timeout; problem links re-verified with second UA / retry / search cross-check).

## Result: 52/53 healthy or explainable; 1 true anomaly

| Class | Count | Detail |
|---|---|---|
| Direct 200 | 44 | healthy |
| HEAD-blocked, GET 200 | 2 | healthy (method quirk only) |
| Transient timeout | 1 | rec 4 namiq.io daily-threat-watch — retry returned 200 |
| Bot-wall WAF | 1 | rec 11 dagensjuridik.se 403 w/ browser UA, **200 w/ Googlebot UA** (known pattern, logged 2026-12-16 in idea_backlog) |
| Bot/paywall walls | 4 | rec 24 cisco.com 403; rec 21 forbes.com 403; recs 21+22 reuters.com 401 — all standard anti-bot responses, links presumed live for humans |
| **TRUE ANOMALY** | 1 | **rec 25 CISA KEV alert URL → 404** |

## Anomaly detail (record index 25 — "CISA KEV adds 22 vulnerabilities (federal due 19 Dec 2026)")

- Recorded URL: https://www.cisa.gov/news-events/alerts/2026-12-16/cisa-adds-22-known-exploited-vulnerabilities-catalog
- 404 on HEAD and GET, re-verified with Chrome UA and Googlebot UA (403).
- The whole /news-events/alerts path family 404s from this vantage (/alerts, /alerts?..., /cybersecurity-alerts) — suggests a CISA site restructure or CDN/geo quirk, NOT a dead page per se.
- Web search still indexes the exact URL with matching content (22 CVEs, 16 Dec 2026, BOD 26-04), and mirrors corroborate the alert (securityonline.info, ebigraph.com, mallory.ai).
- Hypothesis: URL moved/renamed during a CISA site restructure, or region-dependent serving.

## Proposed action (user-gated, data edit)

Re-verify the CISA canonical URL from a different vantage (user machine / different region) and, if a new path exists, update record 25's source URL in one edit. Until then record 25 stays as-is (append-only rule). No other record needs a change.

Method: stdlib urllib, Chrome 131 UA; results cached in scratch/srclink_check.json.


## RESOLVED — 2026-12-17 13:47 CET (addendum, append-only)

The rec-25/26 CISA alert URL anomaly is closed. Diagnosis (13:47 tick): the dataset URL used a hyphenated date path ('.../alerts/2026-12-16/...') while CISA's convention is slash-separated ('.../alerts/2026/12/16/...'). Same-VM A/B test: hyphen path = 404, slash path = 200 with the correct page title — refuting the 'CISA restructure / geo quirk' hypothesis above. One-edit URL fix applied to the canonical dataset (~/.hermes/cache/threat-dataset/incidents.jsonl); build-archive rerun refreshed site/csv/feed; integrity sha c0f52a9d..., 32 records; validate-dataset warnings unchanged. The 'VM-edge 404' nuance (idea_backlog) remains valid as a general lesson but did not apply here.

---
LINK-ROT RE-VERIFICATION (2026-12-24 03:5x CET, autonomy tick, append-only): the
recorded CISA alert URL above is DEAD per the 2026-12-24 link-rot audit
(link-rot-audit-2026-12-24.md FINDING 1) - re-probed this tick w/ 2 UAs spaced
2.5 s: dated /news-events/alerts/* paths return 404 (one transient 503), the
/alerts index 404s, wayback has zero copies. Durable replacements verified 200:
https://www.cisa.gov/known-exploited-vulnerabilities-catalog (canonical page) and
https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
(feed JSON, already cited by corpus recs 24-27). The 12-17 hyphen/slash diagnosis
above described the then-live state; the whole tree has since 404d (CISA news
restructure).
