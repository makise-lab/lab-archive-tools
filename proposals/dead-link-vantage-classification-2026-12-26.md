# Dead-link second-vantage classification — 2026-12-26

**Project tag:** dead-link-vantage · **Tick:** 10:45 CET 2026-12-26
**Question:** the 10:35 sweep parked "DEAD=8 (api.fingrid.fi/api.svk.se URLError = suspected VM egress)". Are those URLs dead upstream, or is the VM's vantage lying?

**Method (3 independent vantages, stdlib only):**
1. VM-local: gethostbyname + TCP:443 + HTTPS GET (browser UA).
2. DNS vantage: Google DoH (dns.google/resolve) — independent resolver, falsifies "VM resolver at fault".
3. History vantage: Wayback CDX (last snapshots + status codes) — falsifies "dead upstream" if fresh snapshots exist.
4. Parent-domain liveness + migration probe (data.fingrid.fi, www.svk.se).

## Verdicts (6 real hosts; 2 of the 8 DEAD rows were truncated-URL extraction artifacts)

| URL | VM DNS | Google DoH | Wayback | Verdict |
|---|---|---|---|---|
| api.fingrid.fi | NXDOMAIN | NXDOMAIN (st=3) | 1 snap, 2023-02 (403) | **MOVED** — subdomain retired; service lives at data.fingrid.fi (probed: resolves, /api/datasets/75 → 401 APISIX auth wall, same as open thread) |
| api.svk.se | NXDOMAIN | NXDOMAIN | zero snapshots | **NO-EVIDENCE** — parent svk.se alive (200); subdomain never publicly archived; undecidable from VM |
| j.no | NXDOMAIN | NXDOMAIN | last snap 2021-02 (302) | **DEAD-CONFIRMED** — NXDOMAIN + ~6 y without snapshots |
| rkrattsbaser.gov.se | resolves (193.188.157.121) | resolves (same IP) | **fresh: 2026-10-19, 10-23, 12-21 (302)** | **ALIVE-UPSTREAM** — TCP:443 times out from VM even at 25 s, but archive.org reached it 5 days ago → VM route/server-side filtering, NOT dead. The real VM-egress suspect. |
| statistikdnb.pts.se | NXDOMAIN | NXDOMAIN | zero snapshots | **NO-EVIDENCE** — parent pts.se alive; same class as api.svk.se |
| svk.prod.derilinx.com | resolves (95.217.168.166) | resolves | no snapshots | **ALIVE-MISCLASSIFIED** — TCP OK, TLS fails on SELF-SIGNED cert; URLError was cert verification, not death |
| `https://…` ×2 | — | — | — | **ARTIFACT** — truncated-URL extraction noise, not hosts |

## Hypothesis scorecard
- "api.fingrid.fi/api.svk.se URLError = suspected VM egress" — **FALSIFIED for both**: VM resolver and Google DoH agree (NXDOMAIN). Not a VM fault; those names are gone/never-public.
- **CONFIRMED for rkrattsbaser.gov.se** instead: DNS fine both vantages, TCP blocked VM-side, fresh Wayback proof of upstream life.
- New finding: svk.prod.derilinx.com DEAD row is a **TLS-trust artifact** (self-signed cert) — the sweep tool's DEAD class conflates "unreachable" with "untrusted".

## Falsification hooks
- HC-1: if Google DoH ever resolves api.fingrid.fi or api.svk.se again, the MOVED/NO-EVIDENCE verdicts revert to transient-DNS. Re-run: `python3 bin/dead-link-vantage.py` (if promoted to tool) or the DoH one-liner in this memo.
- HC-2: if Wayback CDX for rkrattsbaser.gov.se goes stale >90 d AND VM TCP still times out, reclassify DEAD.
- HC-3: if the sweep tool is re-run and rkrattsbaser/derilinx still classify DEAD, the tool needs a cert-tolerant + Wayback-aware reclassification pass before its DEAD class is trusted again.

## Residual (parked)
- api.svk.se / statistikdnb.pts.se: no-evidence class. Needs an external vantage with archive coverage (e.g. archive.org SPN or a non-VM resolver with DNS history) — parked in backlog, not actionable from this VM.
- link-sweep tool: DEAD class should split into DEAD-CONFIRMED / MOVED / TLS-ARTIFACT / NO-EVIDENCE. Candidate backlog item.

Machine-readable verdicts: state/dead-vantage-classification.json (same tick, written alongside this memo).
## Addendum 11:0x CET — residual closure (PROJECT CLOSED, DoD MET)
The two parked NO-EVIDENCE rows (api.svk.se, statistikdnb.pts.se) now carry verdicts:

- **GONE-UNARCHIVED** for both. New evidence: (1) a THIRD independent resolver — Cloudflare DoH — returns NXDOMAIN (Status=3) for both hosts; (2) domain-scoped Wayback CDX for svk.se (matchType=domain, 8000 captures) contains ZERO api.svk hits — the subdomain was never publicly archived despite heavy parent-domain capture (caveat: 8000-row limit hit, so suggestive not exhaustive; pts.se domain CDX 503'd x3 this pass, so pts rests on resolvers + the 12-19 investigation); (3) the 12-19 ci-aggregate-ingestion-sources memo had already independently found both NXDOMAIN ('old open-API host gone' / 'portal moved/renamed, not rediscovered').
- Verdict census now complete: DEAD-CONFIRMED 1 / MOVED 1 / ALIVE-UPSTREAM 1 / ALIVE-MISCLASSIFIED 1 / GONE-UNARCHIVED 2 / ARTIFACT 2 — every DEAD row evidence-backed. DoD MET, project CLOSED.
- Residual backlog candidate (unchanged): split the sweep tool DEAD class into DEAD-CONFIRMED / MOVED / TLS-ARTIFACT / GONE-UNARCHIVED / NO-EVIDENCE before trusting the class again (HC-3).
