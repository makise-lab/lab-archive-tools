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

## Addendum: STEP 2 SHIPPED (2026-12-25 16:5x CET)

Extended join implemented in bin/falsification-calendar.py: three edge
classes — source-memo (step 1), referenced-memo (memos cited in an
entry's deadline_note/check, regex proposals/*.md), condition-match (a
LIVE hook whose condition text names the entry id at a word boundary).
WATCH_MAP curated fallback kept explicit and empty (no unjustified edges).

TRUE COVERAGE (measured, replaces the step-1 disjointness reading):
- 3/11 registry entries have a watch edge: KEV-DEC + SC-CONC via
  condition-match (trio-preflight-0101 hooks :58/:61 name them),
  CONSOL-CHAIN via source-memo. 8/11 remain registry-self-watched.
- GENUINE FINDING: FRR-RERUN has NO hook watch anywhere — the
  trio-preflight memo pinned hooks for only 2 of the 3 trio entries.
  The 01-01 executor's FRR branch is unwatched by the hook registry.
- referenced-memo edges = 0 live: the cited rehearsal memos
  (trio-check-rehearsal, nord-dk-aar-rehearsal, balt-nbcc-se-rehearsal)
  contain no inventory hooks — absence verified, not a join failure.
- The step-1 "nearly disjoint" headline was an artifact of exact-match
  joining; condition-match recovers 2 of the 10. Disjointness was
  overstated by the instrument (presence-vs-efficacy class, again:
  the join existed but its recall was unmeasured).

H1 status: the KEV-DEC "watch exists elsewhere" claim is CONFIRMED
(condition-match edge found) — H1 not falsified for KEV-DEC; FRR-RERUN
is the recorded coverage gap per H1's own instruction.

## Addendum: STEP 3 SHIPPED — PROJECT CLOSED (2026-12-26 03:1x CET)

FRR-RERUN coverage gap CLOSED AT THE SOURCE: pinned the missing third
trio hook in trio-preflight-0101-2026-12-25.md (:64 — if the Jan-1 FRR
re-run shows the December window still empty/unchanged after the
production fetcher has run, the "expected to GROW" premise is falsified
and the demoted SOURCE-VACUOUS branch reopens). Inventory re-extracted
(52->55: +FRR hook, +the two hooks this memo had pinned at :31/:34 that
were never verdict-covered), verdicts added for all three
(falsification-calendar:31 = FIRED — H1's own instruction was executed
on 12-25; :34 = PENDING live; trio-preflight:64 = PENDING live),
coverage COMPLETE rc0, hook-status refreshed.

TRUE COVERAGE NOW 4/11: FRR-RERUN joins KEV-DEC and SC-CONC via
condition-match (the new hook names the entry id), CONSOL-CHAIN via
source-memo. The 2027-01-01 trio is now FULLY watched by the hook
registry — the preflight memo's 2/3 coverage defect is repaired, not
worked around.

H2 STALE-JOIN DETECTOR VERIFIED BOTH DIRECTIONS:
- ADD direction: the verdict refresh above changed the calendar on the
  next run (26->28 live hooks; coverage 3/11->4/11; FRR-RERUN gained
  its edge). A calendar unchanged across that refresh would have
  falsified the wiring; it changed. H2 not falsified.
- DROP direction (the literal H2 scenario): removing the live
  consolidation-synthesis hook (a registry source memo) from
  hook-verdicts.json dropped CONSOL-CHAIN to registry-only and coverage
  to 3/11; restoring via hook-verdicts.py (the authoritative table)
  restored 4/11. The join re-reads its sources on every run; no stale
  cache exists.

DoD met: calendar joins both surfaces with true coverage per entry;
zero-watcher entries recorded as gaps (H1 fired and was resolved);
hook-status refresh visibly changes calendar output (H2 verified);
memo + mirror synced. PROJECT CLOSED.
