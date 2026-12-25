# falsification-calendar — step 1 (2026-12-25 16:4x CET)

Project: falsification-calendar (multi-tick, menu-e/f). Goal: ONE timeline
answering "what falsifies when, and who is watching?" by joining the two
falsification surfaces that currently live apart:
  1. prediction-registry.py REGISTRY (11 PENDING/BLOCKED-USER entries)
  2. hook-verdicts.json LIVE hooks (26, hook-registry-census chain)

## Step 1 SHIPPED
bin/falsification-calendar.py: joins both surfaces, prints a dated timeline
(soonest first) + event-driven list + live-hooks-by-memo with registry-link
markers; writes state/falsification-calendar.json (atomic tmp+replace).
Live run rc0. Never re-adjudicates: both curated tables stay authoritative.

## FIRST FINDING (structural)
The two surfaces are NEARLY DISJOINT:
- 10/11 pending registry entries have NO live hook in their source memo
  (registry-self-watched). Only CONSOL-CHAIN has one.
- 25/26 live hooks live in memos with NO registry entry (memo-only watch).
- The watch is not absent, it is MISPLACED relative to the join key: e.g. the
  2027-01-01 trio's live hooks sit in trio-preflight-0101-2026-12-25.md, not
  in the registry source memos (kev-cadence-archaeology etc.).

## Step 2 (next tick)
Extend the join beyond exact source-memo match: (a) parse deadline_note /
check text for memo references, or (b) a small curated watch-map
(registry id -> watching hook keys), then re-run and report true coverage.
Decision needed only if (b) is preferred over (a).

## Falsification hooks (pinned)
- H1: if step 2 shows ANY pending registry entry with zero watchers under the
  extended join, the "watch exists elsewhere" claim is falsified for that
  entry; record as coverage gap, do not paper over.
- H2: if a hook-verdicts refresh drops a live hook whose memo is a registry
  source, the calendar must change on the next run (stale-join detector);
  a calendar unchanged across a verdict refresh falsifies the join wiring.
