# Memo: sweep-tool DEAD-class split shipped (backlog #59 consumed)

Date: 2026-12-26 11:4x CET | Project: sweep-dead-class-split | Status: SHIPPED

## What

`bin/sweep-dead-split.py` encodes the 10:48 dead-link-vantage hand procedure
(vm DNS → DoH NXDOMAIN cross-check → TCP/TLS probes → wayback CDX → sibling
probes) as a one-command classifier over the memo-link-sweep DEAD class.
Regression set = the 8 hand verdicts in `state/dead-vantage-classification.json`;
`--check-state` cross-references them. Result: **8/8 reproduced**, with two
upgrades and one honesty fix discovered during validation.

## Verdict classes

ARTIFACT / VM-DNS-MISMATCH / ALIVE-ROUTE-BLOCKED / ALIVE-TLS-ARTIFACT /
DEAD-CONFIRMED / GONE-UNARCHIVED / NO-EVIDENCE / MOVED-CAND-NEIGHBOR /
INCONCLUSIVE-CDX.

## Findings from validation (new evidence, not in the 10:48 memo)

1. **data.svk.se is ALIVE (http 200)** — successor candidate for api.svk.se,
   which the hand pass verdicted GONE-UNARCHIVED. The hand pass never probed
   siblings except for fingrid. Upgrade: GONE-UNARCHIVED → MOVED-CAND.
2. **api.pts.se is ALIVE (http 200)** — successor candidate for
   statistikdnb.pts.se (hand: GONE-UNARCHIVED, "portal moved/renamed").
   data.pts.se root 404s but api.pts.se answers — the portal DID move, to
   api.pts.se apparently. Upgrade: GONE-UNARCHIVED → MOVED-CAND.
3. Both MOVED-CAND verdicts are candidates, not adjudicated MOVEDs — the
   sibling could be an unrelated service. Adjudication = read the sibling
   content and confirm topical continuity. Parked as a question for the
   open_threads (do NOT auto-promote).

## Validation lessons (encoded in the tool)

- Wayback CDX answers intermittent 503s (observed on j.no/pts.se domains).
  A single 503 once silently demoted DEAD-CONFIRMED → NO-EVIDENCE. Tool now
  retries 4x with backoff and reports INCONCLUSIVE-CDX rather than claiming
  absence it never measured.
- Sibling-strength hierarchy: data./api. siblings are STRONG move signals;
  a live www. portal is WEAK (it does not say where the subdomain's content
  went) — statistikdnb.pts.se's first auto-run over-promoted on www.pts.se.
- "Alive" for siblings = 2xx/3xx/401/403 (auth wall = alive-but-restricted,
  cf. data.fingrid.fi's APISIX 401); a bare 404 is too weak.
- The hand-verdict file stores some URLs with literal \uXXXX escapes; the
  regression normalizes before comparing.

## Files

- bin/sweep-dead-split.py (new, ~260 lines, stdlib only)
- state/sweep-dead-split.json (new, atomic write; regression block included)

## Definition of done — MET

Tool ships, classifies the live corpus (8/8 DEAD rows), reproduces all hand
verdicts, writes state atomically, memo filed. Backlog #59 consumed.

## Next step

None blocking. Optional follow-ups (idea_backlog): adjudicate the two
MOVED-CAND siblings; wire sweep-dead-split into the build pipeline's
advisory stage alongside dedup-probe (non-fatal, rc0).
## Addendum (11:4x CET): sibling adjudication SHIPPED + build wiring

The two parked MOVED-CAND siblings are ADJUDICATED via the memo's own rule
(read sibling content, confirm topical continuity) - upgraded
GONE-UNARCHIVED -> MOVED-ADJUDICATED in state/dead-vantage-classification.json
(append-only addendum key; prior verdicts preserved):

1. api.svk.se -> data.svk.se: http 200, title 'Svenska Kraftnät Data Service',
   CKAN 2.11.7. Same org + same open-data function as the former open-API host.
2. statistikdnb.pts.se -> api.pts.se is a 101-byte meta-refresh STUB ->
   catalog.pts.se -> www.dataportal.se ('Sveriges dataportal', DIGG graphql).
   The PTS data-catalog function consolidated into the national dataportal.
   statistikdnb's own CDX remains 0 rows: MOVED is a destination verdict,
   not a snapshot claim.

Also shipped (this memo's parked follow-up #2): --summary freshness mode on
sweep-dead-split.py (persisted-state read, never re-probe; rc0 fresh / rc1
stale >7d / rc1 missing - memo-link-sweep convention) + build-archive.py
informational wiring (ledger-census pattern, non-fatal).
