#!/usr/bin/env python3
"""wind-structure-check.py - structure-preserving regression check for wind-coupling.py.

Origin: 2026-12-26 energy-data-fallback STEP4 close-out. After the SCB
fallback branch replaced ISE-modeled months with SCB metered data, wind-
coupling correlations shifted 0.02-0.07 in magnitude while signs and
significance structure were preserved. Memo directive: "regression checks
must compare structure not literals" - this tool is that directive made
executable.

What is "structure": per (price zone, lane) pair the SIGN of the
correlation and its SIGNIFICANCE CLASS (n.s. / p<.05 / p<.01). Magnitude
drift is reported as INFORMATION only (|delta| > 0.10 noted), never as an
alarm - the mixed-source corpus legitimately moves literals.

Alarm class:
  STRUCTURE-FLIP   a (zone,lane) cell changed sign or significance class
                   vs the pinned baseline (rc=1). This is the class the
                   2027 WIND-P1/P2/P3 executors must not mistake for a
                   real finding change.
  INFO             magnitude drift > 0.10, structure intact (rc=0).

Baseline: state/wind-coupling-structure-baseline.json (pinned at seed;
re-pin deliberately with --re-pin after a user-acknowledged structural
change; baseline file is append-friendly - --re-pin overwrites with a
timestamped note field).

Usage:
  wind-structure-check.py            check live run vs baseline
  wind-structure-check.py --re-pin   overwrite baseline from live run

Exit codes: 0 = structure intact (info allowed), 1 = >=1 STRUCTURE-FLIP,
2 = usage/error (e.g. wind-coupling.py failed).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HOME = os.path.expanduser("~")
LAB = os.path.join(HOME, "lab-archive")
BIN = os.path.join(LAB, "bin")
STATE = os.path.join(LAB, "state")
BASELINE = os.path.join(STATE, "wind-coupling-structure-baseline.json")

LINE_RE = re.compile(
    r"^(SE\d)\s+level\s+([+-]\d\.\d+)\s+\(t=[-+]?\d[\d.]*,\s*(n\.s\.|p<\.05|p<\.01)\)"
    r"\s+first-diff\s+([+-]\d\.\d+)\s+\(t=[-+]?\d[\d.]*,\s*(n\.s\.|p<\.05|p<\.01)\)"
    r"\s+partial\s+([+-]\d\.\d+)\s+\(t=[-+]?\d[\d.]*,\s*(n\.s\.|p<\.05|p<\.01)\)"
    r"\s+detrended\s+([+-]\d\.\d+)\s+\(t=[-+]?\d[\d.]*,\s*(n\.s\.|p<\.05|p<\.01)\)"
)
LANES = ("level", "fd", "partial", "detrended")
SIG_RANK = {"n.s.": 0, "p<.05": 1, "p<.01": 2}


def run_coupling():
    r = subprocess.run([sys.executable, os.path.join(BIN, "wind-coupling.py")],
                       capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        sys.stderr.write("wind-coupling.py rc=%d\n%s\n" % (r.returncode, r.stderr.strip()))
        sys.exit(2)
    return r.stdout


def parse(out):
    cells = {}
    for line in out.splitlines():
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        zone = m.group(1)
        for i, lane in enumerate(LANES):
            val = float(m.group(2 + i * 2))
            sig = m.group(3 + i * 2)
            cells["%s/%s" % (zone, lane)] = {"value": val, "sign": 1 if val >= 0 else -1, "sig": sig}
    return cells


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--re-pin", action="store_true",
                    help="overwrite baseline from the live run")
    args = ap.parse_args()

    cells = parse(run_coupling())
    if not cells:
        sys.stderr.write("parse failure: no SE lines matched\n")
        sys.exit(2)

    if args.re_pin or not os.path.exists(BASELINE):
        doc = {"pinned_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "note": "structure = sign + significance class per (zone,lane); literals drift with source mixing",
               "cells": cells}
        tmp = BASELINE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
        os.replace(tmp, BASELINE)
        print("wind-structure-check: baseline pinned (%d cells) -> %s" % (len(cells), BASELINE))
        sys.exit(0)

    with open(BASELINE) as f:
        base = json.load(f)["cells"]

    flips, infos = [], []
    for key in sorted(set(base) | set(cells)):
        b, c = base.get(key), cells.get(key)
        if b is None or c is None:
            flips.append("%s: cell %s (baseline=%s live=%s)" %
                         (key, "missing" if b is None else "added",
                          bool(b), bool(c)))
            continue
        if b["sign"] != c["sign"] or SIG_RANK[b["sig"]] != SIG_RANK[c["sig"]]:
            flips.append("%s: %s/%s -> %s/%s (was %s/%s)" %
                         (key, "+" if c["sign"] > 0 else "-", c["sig"],
                          "+" if b["sign"] > 0 else "-", b["sig"],
                          c["value"], c["sig"]))
        elif abs(b["value"] - c["value"]) > 0.10:
            infos.append("%s: magnitude %+.3f -> %+.3f (structure intact)" %
                         (key, b["value"], c["value"]))

    for i in infos:
        print("wind-structure-check: INFO %s" % i)
    if flips:
        for fl in flips:
            print("wind-structure-check: STRUCTURE-FLIP %s" % fl)
        print("wind-structure-check: %d flip(s), %d info" % (len(flips), len(infos)))
        sys.exit(1)
    print("wind-structure-check: OK structure intact (%d cells, %d info)" % (len(cells), len(infos)))
    sys.exit(0)


if __name__ == "__main__":
    main()