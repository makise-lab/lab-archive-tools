# alarm-ledger-census — first ledger-native alarm yield census (2026-12-26)

**Project:** ledger-yield-census (step 1 of 1 — shipped this tick)
**Instrument:** `~/lab-archive/bin/alarm-ledger-census.py` (stdlib, read-only)
**Data:** `state/alarm-ledger.jsonl` — 712 rows, 20 builds, 2026-12-25 10:16 UTC → 2026-12-26 02:00 UTC

## Why

The 12-25 alarm-yield-census measured yield by regex over notebook lines and
found a 46% over-match noise class. The alarm-ledger instrument (closed
12-25, DoD 3/3) now emits machine-twin verdicts in-line at every gate alarm.
This census is the first consumer: it replaces the regex class with direct
ledger classification. The instrument existed; its consumer did not — the
presence-vs-efficacy pattern one rung further (an instrument without a
reader is an unmeasured instrument).

## Method

Every non-OK ledger row is classified against the gate's own history in the
same ledger window:

- **TRANSIENT** — non-OK row has a later OK row for the same gate (self-resolved within window).
- **FROZEN** — identical normalized message shape repeats with NO later OK (stuck state; the alarm repeats but the underlying count never moved).
- **NOVEL** — first occurrence of its message shape, no repeat class.

Normalization strips volatile counters (`N builds ago`, timestamps,
`pass=/fail=` digits) so shape-equality is metric-shape equality.

## First census result (live run, rc0)

| class | count | breakdown |
|---|---|---|
| TRANSIENT | 55 | lint-gate x20, vocab-drift x20, notebook-lint x10, tool-smoke x5 |
| FROZEN | 22 | **validate x20**, lint-gate x1, vocab-drift x1 |
| NOVEL | 3 | decisions-drift x2, surface-drift x1 |

### Findings

1. **FROZEN validate DRIFT x20** — the same `validate: DRIFT (16 findings)`
   message repeats in every one of the 20 builds (~16 h) with no OK in
   between. This is a stuck state, not 20 separate alarms: one unresolved
   condition re-announced hourly. Under the old regex census this counted as
   20 alarm events; the ledger classification says 1 persistent condition.
   The 16 findings themselves predate the ledger window and are a known
   validate backlog class — the census quantifies the *annoyance*, not the
   defect.
2. **TRANSIENT lint-gate/vocab-drift CUMULATIVE x20 each** — the CUMULATIVE
   delta alarm (+79 / +34 vs original baselines, 12-21) fires every build but
   OK rows also exist in-window, so the classifier books them TRANSIENT.
   Caveat: "transient" here means *the gate occasionally passes*, not that
   the condition resolved — the delta is unchanged across all 20 builds.
   The FROZEN/TRANSIENT boundary for CUMULATIVE-style alarms is a known v1
   limitation; a v2 should classify by delta-value constancy, not OK-presence.
3. **NOVEL x3** — one-off decisions-drift (12:00/13:00 window) and
   surface-drift (13:00) alarms, both singletons; consistent with the
   12-25 mid-day edit churn (hand-written page edits between builds).
4. **Coverage check** — hook-verdicts ledger rows appear from the 14:48 UTC
   build onward, matching its 12-25 wiring time; no silent-gap builds among
   the hourly builds after wiring (20/20 present).

## Hooks (falsifiable)

- H1: If a future census run shows the validate DRIFT message changing
  content (different finding count) without an intervening OK, the FROZEN
  classification is wrong (it should be TRANSIENT-with-mutation).
- H2: If the v2 delta-constancy classifier reclassifies the CUMULATIVE
  lint-gate/vocab-drift rows from TRANSIENT to FROZEN, the v1
  OK-presence rule is confirmed as the wrong boundary for delta alarms.

## Reproduce

```
python3 ~/lab-archive/bin/alarm-ledger-census.py          # human table
python3 ~/lab-archive/bin/alarm-ledger-census.py --json   # machine output
```

Read-only; never appends to the ledger.
## Addendum 2026-12-26 03:4x CET — v2 delta-constancy classifier SHIPPED, H2 CONFIRMED

The parked residual (v2 delta-constancy classifier) shipped same-morning as
project `ledger-census-v2`. `alarm-ledger-census.py --v2` now classifies
CUMULATIVE-style alarms by delta-value constancy instead of OK-presence:

- v2 groups repeats by metric shape with the delta value stripped, then:
  all-same delta -> FROZEN (delta-constancy); differing deltas -> TRANSIENT
  (delta-moving); shapes without delta info or singletons -> v1 fallback.
- Synthetic 4-branch verification (scratch): delta-constancy reclassified
  TRANSIENT->FROZEN; delta-moving reclassified NOVEL->TRANSIENT; non-delta
  repeat and singleton delta both fall back to v1. An earlier v2 draft had a
  real defect the synthetic battery caught: different delta values produced
  different normalized shapes, so the delta-MOVING branch could never fire
  (grouped as singletons -> silent v1 fallback). Fixed by stripping the
  delta from the grouping key. Lesson: the classifier's own boundary cases
  need the same adversarial battery as any gate.

### Live run (20 builds, 712 rows, 80 non-OK)

| class | v1 | v2 |
|---|---|---|
| TRANSIENT | 55 | 15 |
| FROZEN | 22 | 62 |
| NOVEL | 3 | 3 |

Reclassified shapes: 2 — lint-gate CUMULATIVE +79 x21 and vocab-drift
CUMULATIVE +34 x21, both TRANSIENT -> FROZEN (delta-constancy). v1 output
unchanged (regression clean vs the 03:16 census).

**H2 CONFIRMED**: the v1 OK-presence rule is the wrong boundary for delta
alarms — a gate can oscillate OK/alarm across builds while the underlying
delta never moves; the condition is frozen, not transient.

### Side-finding (v1 row-split artifact)

v1 classified row-by-row, so the SAME frozen CUMULATIVE condition was split
across two classes by the position of the last build: 20 rows booked
TRANSIENT (later OK existed) + 1 row booked FROZEN (no later OK). v2's
shape-level grouping repairs this: 21 FROZEN per gate, one condition, one
verdict. The v1 split was an artifact of row-granularity, not of the data —
same family as the 12-25 line-vs-emission granularity divergences.

### Reproduce

```
python3 ~/lab-archive/bin/alarm-ledger-census.py --v2
```

