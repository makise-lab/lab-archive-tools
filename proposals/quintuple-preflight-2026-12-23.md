# quintuple-preflight — 2026-12-23

**Goal:** one command that tells the >=08:00 CET executor tick whether the
12-23 quintuple falsification run (SECTOR-PIN / CONTRACT-PIN / DEDUP-RECOV /
FALSI-WIRE / SUPPLIER-FANOUT) is ready, with live baselines attached.

## Why

The runbook (proposals/falsification-runbook-12-23-2026-12-22.md) scopes all
5 checks to AFTER the 07:30 digest, with a corpus gate as the L4 mitigation
for the digest-delay hole. The 16:2x CET dress rehearsal proved the five
per-entry procedures execute (MANUAL_PROCEDURES extended, 5/5 re-rehearsal).
What was still manual at execution time: assembling the gate verdict + the
current validate baseline + the dedup advisory state into one read before
judging. A mis-assembled baseline is the cheapest way to burn a falsification
window, so the assembly itself gets tooling.

## What ships

`bin/quintuple-preflight.py` (stdlib, read-only):

1. runs `corpus-gate.py` and surfaces its GATE-OPEN / GATE-CLOSED verdict;
2. runs `validate-dataset.py` and counts `field 'sector' not a list`
   findings (registry baseline: 16, rec-91 pre-pin excluded);
3. runs `dedup-probe.py --since 3` and summarizes the advisory window;
4. prints one PREFLIGHT block with a VERDICT:
   - GATE-OPEN  -> READY (execute the 5 entries per runbook);
   - GATE-CLOSED -> DEFER (deferral rule; re-check next tick);
   - instrument failure -> INVESTIGATE (rc=1).

Exit code distinguishes verdict (0) from instrument failure (1).

## Live verification (2026-12-23 03:2x CET)

- rc=0; VERDICT: DEFER (corpus mtime unchanged since 12-22 06:32Z,
  digest ran-on-target=False) — correct pre-digest behaviour.
- sector:str findings = 16 — matches registry baseline exactly.
- dedup --since 3: rc=1, 1 advisory cluster (pre-pin window, informational).

## Definition of done

Tool live + verified against the live corpus (this memo) + mirror-synced.
The execution itself stays with the >=08:00 CET tick.