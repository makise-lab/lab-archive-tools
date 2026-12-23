#!/usr/bin/env python3
"""quintuple-preflight.py — single-command readiness aggregator for the
12-23 quintuple falsification run (SECTOR-PIN / CONTRACT-PIN / DEDUP-RECOV /
FALSI-WIRE / SUPPLIER-FANOUT).

Read-only. Runs:
  1. corpus-gate.py        -> GATE-OPEN / GATE-CLOSED verdict (runbook L4)
  2. validate-dataset.py   -> current sector:str finding count (baseline 16)
  3. dedup-probe.py --since 3 -> advisory pairs on the recent window

Prints a compact PREFLIGHT block: gate verdict + baselines + per-entry
readiness. Exit codes: 0 = gate open or deferred-with-rationale printed;
1 = instrument failure (a sub-tool crashed). The executor tick at >=08:00
CET runs this first, then executes per the runbook + MANUAL_PROCEDURES.

Part of project quintuple-preflight (menu-e, seeded 2026-12-23 03:2x CET).
"""
import subprocess
import sys
import os

BIN = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           cwd=os.path.dirname(BIN))
        return r.returncode, r.stdout, r.stderr
    except Exception as e:  # instrument failure, not a verdict
        return None, "", str(e)


def main():
    failures = []

    # 1. corpus gate
    rc, out, err = run([PY, os.path.join(BIN, "corpus-gate.py")])
    if rc is None:
        failures.append(("corpus-gate", err))
        gate = "INSTRUMENT-ERROR"
    else:
        gate = "GATE-OPEN" if "GATE-OPEN" in out else (
            "GATE-CLOSED" if "GATE-CLOSED" in out else "UNKNOWN")
    gate_lines = [l.strip() for l in out.splitlines() if l.strip()]

    # 2. validate baseline
    rc, out, err = run([PY, os.path.join(BIN, "validate-dataset.py")])
    if rc is None:
        failures.append(("validate-dataset", err))
        sector_count = -1
    else:
        sector_count = sum(1 for l in out.splitlines()
                           if "field 'sector' not a list" in l)

    # 3. dedup probe advisory window
    rc, out, err = run([PY, os.path.join(BIN, "dedup-probe.py"), "--since", "3"])
    if rc is None:
        failures.append(("dedup-probe", err))
        dedup_summary = "INSTRUMENT-ERROR"
    else:
        # dedup-probe rc: 0 clean / 1 advisory / 2 findings (per project notes)
        dedup_summary = "rc=%d %s" % (rc, (out.strip().splitlines() or [""])[-1][:120])

    print("PREFLIGHT quintuple-12-23")
    for l in gate_lines:
        print("  gate | " + l)
    print("  baseline | sector:str findings = %d (registry baseline 16; rec-91 pre-pin excluded)" % sector_count)
    print("  dedup    | --since 3 -> %s" % dedup_summary)
    if gate == "GATE-OPEN":
        print("  VERDICT   : READY - execute the 5 due entries per runbook 12-23 + MANUAL_PROCEDURES")
    elif gate == "GATE-CLOSED":
        print("  VERDICT   : DEFER - corpus/digest not advanced; re-check next tick (deferral rule)")
    else:
        print("  VERDICT   : INSTRUMENT-ERROR - investigate before executing")
    for name, e in failures:
        print("  FAIL     : %s: %s" % (name, e[:200]))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())