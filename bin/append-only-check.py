#!/usr/bin/env python3
"""append-only-check.py — prefix-integrity gate for append-only corpus files.

The lab's hard limit is "append-only everywhere": persistent files grow by
appending; historical lines are never edited in place. This tool snapshots
the first N lines of a protected file (sha256 over the exact bytes of those
lines) and on later runs verifies the current file still STARTS with that
same prefix. Appends pass; in-place edits/deletions/reorders of historical
content trip an ALARM.

Modes:
  (default)  check   verify each protected file against the baseline;
                     unknown files are snapshotted on first sight (NOTED).
  --snapshot         re-baseline ALL protected files (use after an
                     adjudicated historical edit; journal the reason).
  --show             print the baseline and exit.

Baseline: state/append-only-baseline.json  {path: {lines, sha256, snapshotted}}
Hash convention: sha256 of "\n".join(first_n_lines_bytes), where each line
retains its own trailing newline except the final line if the file ends
without one — implemented as sha256 of the first (byte offset) prefix, with
the offset located by counting newlines. (Byte-prefix hashing avoids any
line-join ambiguity entirely.)

Exit codes: 0 = all intact (or first-sight snapshots), 1 = drift alarm.
Stdlib only. Backward compatible with build wiring via rc.
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

BASE = os.path.expanduser("~/lab-archive")
BASELINE = os.path.join(BASE, "state", "append-only-baseline.json")
DEFAULT_PROTECTED = [
    os.path.expanduser("~/lab-notebook.md"),
]


def load_baseline():
    if os.path.exists(BASELINE):
        with open(BASELINE) as f:
            return json.load(f)
    return {}


def save_baseline(b):
    tmp = BASELINE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(b, f, indent=1, sort_keys=True)
    os.replace(tmp, BASELINE)


def prefix_digest(path, nlines):
    """sha256 over the exact bytes of the first nlines lines (readline-based,
    each line retains its trailing newline). Returns (digest, complete) where
    complete=False means the file ended before nlines lines were read."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for _ in range(nlines):
            line = f.readline()
            if not line:
                return h.hexdigest(), False
            h.update(line)
    return h.hexdigest(), True


def count_lines(path):
    n = 0
    with open(path, "rb") as f:
        for _ in f:
            n += 1
    return n


def main():
    args = sys.argv[1:]
    mode = "check"
    if "--snapshot" in args:
        mode = "snapshot"
    if "--show" in args:
        mode = "show"

    bl = load_baseline()
    prot = DEFAULT_PROTECTED

    if mode == "show":
        print(json.dumps(bl, indent=1))
        return 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    alarms, noted = [], []

    for p in prot:
        if not os.path.exists(p):
            alarms.append(f"{p}: MISSING (protected file vanished)")
            continue
        total = count_lines(p)
        if p not in bl:
            dig, _ = prefix_digest(p, total)
            bl[p] = {"lines": total, "sha256": dig, "snapshotted": now,
                     "note": "first-sight snapshot"}
            noted.append(f"{p}: FIRST-SIGHT snapshot at {total} lines")
            continue
        entry = bl[p]
        n = entry["lines"]
        if total < n:
            alarms.append(f"{p}: SHRUNK {total} < baselined {n} lines")
            continue
        dig, ok = prefix_digest(p, n)
        if not ok:
            alarms.append(f"{p}: file ends before baselined {n} lines")
        elif dig != entry["sha256"]:
            alarms.append(f"{p}: PREFIX DRIFT — first {n} lines changed "
                          f"(in-place edit of history)")
        else:
            pass  # intact

    if mode == "snapshot":
        for p in prot:
            if os.path.exists(p):
                total = count_lines(p)
                dig, _ = prefix_digest(p, total)
                bl[p] = {"lines": total, "sha256": dig, "snapshotted": now,
                         "note": "re-baselined"}
        save_baseline(bl)
        print(f"snapshot: {len(prot)} file(s) re-baselined at {now}")
        return 0

    save_baseline(bl)
    for line in noted:
        print("NOTED:", line)
    if alarms:
        for a in alarms:
            print("ALARM:", a)
        return 1
    if not noted:
        print(f"intact: {len(prot)} protected file(s), prefixes match baseline")
    return 0


if __name__ == "__main__":
    sys.exit(main())