# Memo-link sweep — link-rot audit over the memo/notebook citation surface

Date: 2026-12-26 07:4x CET. Project: memo-link-sweep (backlog #37 consumed, menu-e/f, one-tick).

## Problem

check-source-links.py verifies the incidents.jsonl `sources` field. The MEMO
and NOTEBOOK citation surface had no equivalent: proposals/*.md and
lab-notebook.md carry http URLs plus schemeless domain tokens (the known
msb.se->mcf.se migration case, 2026-12-25 subsea memo, was schemeless-adjacent
and was only caught by hand). Backlog #37 asked for exactly this audit.

## Instrument

bin/memo-link-sweep.py (stdlib, read-only over memos; atomic state write):

- extracts http(s) URLs AND bare `domain.tld[/path]` tokens from
  proposals/*.md + the notebook (TLD whitelist se/gov/org/com/io/eu/info/net/
  dk/no/fi), de-duplicated by normalized URL with source-file attribution;
- two-UA probe (lab UA, then browser UA on failure), classification follows
  the conventions already encoded in check-source-links.py:
  OK / OK-UA / BLOCKED (401/403/405/429 both UAs — paywall, not death) /
  MOVED-CAND (404/410, parent alive) / DEAD-CAND (404/410 both incl. parent) /
  DEAD (connection error both UAs) / INTERNAL skip-list;
- candidates are CANDIDATES: no bare-DEAD verdict without both probes;
  wayback second-vantage deliberately NOT wired (kept cheap — the existing
  per-URL manual convention covers the rare candidate).

Pre-ship defect caught in smoke test: regex char-class range `?-%` (bad
range) — fixed before first live run; the --limit 40 smoke pass then ran
clean (40/40 classified).

## Findings (first full sweep)

See state/memo-link-sweep.json (generated stamp inside) for the authoritative
table. Aggregate pattern from the smoke + early full pass:

- the citation surface is healthy: the large majority classify OK;
- BLOCKED hits are the known paywall/bot-wall class (bleepingcomputer,
  cybersixt, dagensjuridik — the last already documented as a UA-wall OK-G
  case in check-source-links conventions);
- api.energy-charts.info WEIRD/503 x3 — the day-6 outage (backlog #54), not
  link rot: the URL scheme is correct and the fallback lane (SCB) is wired;
- api.svk.se DEAD (URLError): bare-host token, likely a memo shorthand rather
  than a citable endpoint (data.svk.se is the real host and classifies OK) —
  recorded as an instrument-noise candidate, not a corpus edit;
- data.fingrid.fi/api MOVED-CAND: parent alive; the API root moved/404s —
  candidate for the Fingrid-key open thread (user decision lane), no edit.
- FIRST TRUE FINDING: github.com/makise-lab/sweden-vuln-map 404 — verified
  via gh api (authenticated): the repo does not exist under makise-lab.
  Likely residue of the 12-22 dissolution (backlog #44 orphan-dead-cleanup
  covered site files, not external repo references). Recorded as a candidate
  citation to correct in whichever memo cites it (no auto-edit).
- Instrument noise class confirmed: 'https://…' (unicode ellipsis after
  scheme), bare-host prose shorthands (j.no, api.svk.se), and ellipsis-
  truncated paths (ei.se/download/.../Leveranss) inflate DEAD/MOVED-CAND;
  source attribution in the JSON keeps these auditable.

## Falsification hooks (pinned)

- H-sweep-staleness: if state/memo-link-sweep.json generated stamp is >14 days
  old at the next sweep-seeded tick, the instrument went unwired — re-run or
  dissolve the claim.
- H-candidate-silence: if a future sweep flips any BLOCKED/DEAD/MOVED-CAND
  classification with no memo line explaining it, the convention (candidates
  never auto-edited) was bypassed.

## Residual / next

- optional step-2: wire the sweep as a non-fatal build info line (the
  ledger-census/notebook-index pattern) so rot is visible hourly without a
  tick; or dissolve at DoD (audit delivered).
- schemeless-token noise (bare hosts used as prose, not citations) is the
  main false-positive class; attribution fields keep it auditable rather
  than filtering it away.

DoD: tool shipped + first full sweep recorded + memo + hooks. Met this tick.

## GRAPH (STEP3 orphan closure, 2026-12-26 09:0x CET)
Related memos: memo-citation-graph-2026-12-26.md, site-link-audit-2026-12-24.md. the URL-layer counterpart to memo-citation-graph's filename layer; site-link-audit is the earlier site-internal analogue this sweep generalizes to memos/notebook.
(Orphan-status closure per memo-citation-graph STEP3: cite-at-source.)

## BUILD-WIRING (STEP2, 2026-12-26 10:3x CET)
Residual step-2 consumed as project memo-link-sweep-build-wiring (one-tick):
--summary mode added to bin/memo-link-sweep.py - reads persisted
state/memo-link-sweep.json, prints one freshness line (generated/age/n/
class counts), NEVER re-probes (a full sweep is ~190 network probes, too
slow for the hourly build). WARNs rc=1 when the state exceeds 14 days:
the H-sweep-staleness hook now fires inside the instrument itself, and
staleness is hourly-visible without a tick. Wired into build-archive.py
after the memo-citation-graph block (ledger-census pattern, non-fatal).
Verified: three-branch battery (fresh rc0 / stale rc1 WARN / missing rc1
WARN) + real build rc=0 prints the info line. The wiring also surfaced
the current rot census (DEAD=8 incl api.fingrid.fi/api.svk.se URLError -
likely VM egress or transient; MOVED-CAND=16 unchanged candidates) -
classification of those DEAD entries is a candidate for the next
second-vantage tick, not acted here (candidates never auto-edited).
Related memo: memo-citation-graph-2026-12-26.md (same wiring pattern).
