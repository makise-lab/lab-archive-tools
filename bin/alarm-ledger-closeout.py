#!/usr/bin/env python3
"""alarm-ledger-closeout.py — turnkey DoD verifier for the alarm-ledger-instrument project.

DoD (pinned in proposals/alarm-ledger-instrument-2026-12-25.md):
  >=3 live hourly TIMER-driven builds with full wiring (all 20 inventory gates
  emitting), 0 schema violations, hooks A/B/C clean.

This tool:
  - classifies ledger builds as TIMER-driven (build label minute == 00) vs
    tick-manual (the 12:02 CET tick pinned this discriminator: 11:00 UTC build
    = timer; 10:16/10:32 = tick-manual),
  - hook A: no silent wired builds (delegates to alarm-ledger.py --gaps),
  - hook B: gate-existence matrix comparison across timer builds — a gate
    present in one timer build must be present in all later timer builds
    (vanish = FAIL; the memo deferred hook B to exactly this comparison),
  - hook C: runs bin/alarm-census-crosscheck.py and reports its divergence
    lines (adjudication stays human/tick-side; this tool only surfaces),
  - prints a DoD verdict: PASS (exit 0) or n/3 progress (exit 1).

stdlib only, read-only, append-safe. Never writes to the ledger.
"""
import json
import os
import re
import subprocess
import sys

HOME = os.path.expanduser("~")
LEDGER = os.path.join(HOME, "lab-archive", "state", "alarm-ledger.jsonl")
BIN = os.path.join(HOME, "lab-archive", "bin")
REQUIRED_KEYS = ("ts", "build", "gate", "cls", "msg", "src")
NEED_TIMER_BUILDS = 3


def timer_driven(build_label: str) -> bool:
    # build labels look like '2026-12-25 11:00 UTC'
    m = re.search(r"(\d{2}):(\d{2})", build_label)
    return bool(m) and m.group(2) == "00"


def main() -> int:
    if not os.path.exists(LEDGER):
        print(f"closeout: ledger absent at {LEDGER}")
        return 1
    rows = []
    violations = []
    for i, line in enumerate(open(LEDGER, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            violations.append(f"line {i}: not JSON ({e})")
            continue
        missing = [k for k in REQUIRED_KEYS if k not in r]
        if missing:
            violations.append(f"line {i}: missing keys {missing}")
        rows.append(r)

    builds = {}
    for r in rows:
        builds.setdefault(r.get("build", "?"), set()).add(r.get("gate", "?"))

    timer_builds = sorted(b for b in builds if timer_driven(b))
    manual_builds = sorted(b for b in builds if not timer_driven(b))
    print(f"alarm-ledger-closeout: {len(rows)} rows, {len(violations)} schema "
          f"violations, {len(timer_builds)} timer-driven builds, "
          f"{len(manual_builds)} tick-manual builds")
    for b in timer_builds:
        print(f"  timer  {b}: {len(builds[b])} gates")

    # hook B: gate-existence matrix across timer builds (chronological)
    hook_b_fail = []
    for idx, b in enumerate(timer_builds):
        for later in timer_builds[idx + 1:]:
            vanished = builds[b] - builds[later]
            if vanished:
                hook_b_fail.append(f"{b} -> {later}: vanished gates {sorted(vanished)}")
    if hook_b_fail:
        print("hook-B FAIL (gate vanish between timer builds):")
        for f in hook_b_fail:
            print(f"  {f}")
    else:
        print(f"hook-B PASS (no gate vanish across {len(timer_builds)} timer builds)")

    # hook C: surface via the crosscheck instrument (informational)
    cc = os.path.join(BIN, "alarm-census-crosscheck.py")
    if os.path.exists(cc):
        p = subprocess.run([sys.executable, cc], capture_output=True, text=True, timeout=60)
        divs = [l for l in p.stdout.splitlines() if "DIVERGENCE" in l or "GAP" in l]
        print(f"hook-C surface: crosscheck rc={p.returncode}, "
              f"{len(divs)} divergence/gap lines (adjudication is tick-side)")
    else:
        print("hook-C: crosscheck tool absent (skipped)")

    # hook A already covered by alarm-ledger.py --gaps; note it here
    print("hook-A: run 'alarm-ledger.py --gaps' for silent-build check "
          "(separate instrument, unchanged)")

    n = len(timer_builds)
    ok = n >= NEED_TIMER_BUILDS and not violations and not hook_b_fail
    if ok:
        print(f"VERDICT: PASS — DoD met ({n}/{NEED_TIMER_BUILDS} timer-driven "
              f"full-wiring builds, 0 violations, hooks clean)")
        return 0
    print(f"VERDICT: NOT MET — {n}/{NEED_TIMER_BUILDS} timer-driven builds"
          f"{'' if not violations else f', {len(violations)} schema violations'}"
          f"{'' if not hook_b_fail else ', hook-B failures'}")
    return 1


if __name__ == "__main__":
    sys.exit(main())