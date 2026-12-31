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
Hash convention (2026-12-31 revision, project append-only-gate-extension):
the baseline is always taken at the file's full current size, so the true
append-only invariant is "the original BYTES remain a prefix of the file".
Entries therefore carry sha_whole (sha256 of the whole file at baseline)
and bytes_whole; checks compare sha256 of the current file's first
bytes_whole bytes. This is immune to the line-reframing false alarm that
the legacy line-based prefix digest suffered when a newline was later
appended to a file whose last line lacked one (dogfood branch 5, 2026-12-31).
Legacy entries without sha_whole fall back to the line-based prefix digest.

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
    # 2026-12-31 05:4x CET tick (project append-only-gate-extension): live
    # dataset head protected; adjudicated repairs follow the same
    # alarm -> adjudicate -> --snapshot convention as the notebook.
    # Adjudication artifact: state/append-only-gate-extension-2026-12-31.json
    os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl"),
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


def whole_digest(path):
    """sha256 of the ENTIRE file at baseline time + its byte size. The
    append-only invariant is that these original bytes remain a prefix of
    the file forever. Returns (sha256, nbytes)."""
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), n


def prefix_digest(path, nbytes):
    """sha256 over the first nbytes bytes of the file. Returns
    (digest, complete) where complete=False means the file is shorter."""
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as f:
        while n < nbytes:
            chunk = f.read(min(1 << 20, nbytes - n))
            if not chunk:
                return h.hexdigest(), False
            h.update(chunk)
            n += len(chunk)
    return h.hexdigest(), True


def count_lines(path):
    n = 0
    with open(path, "rb") as f:
        for _ in f:
            n += 1
    return n


def legacy_prefix_digest(path, nlines):
    """OLD convention (pre-2026-12-31): sha256 over the exact bytes of the
    first nlines lines, readline-based. Kept only so baseline entries
    written before the sha_whole revision still verify; re-baseline with
    --snapshot migrates them."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for _ in range(nlines):
            line = f.readline()
            if not line:
                return h.hexdigest(), False
            h.update(line)
    return h.hexdigest(), True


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
            wdig, wbytes = whole_digest(p)
            bl[p] = {"lines": total, "sha256": wdig, "bytes_whole": wbytes,
                     "snapshotted": now, "note": "first-sight snapshot"}
            noted.append(f"{p}: FIRST-SIGHT snapshot at {total} lines")
            continue
        entry = bl[p]
        if "bytes_whole" in entry:
            # new convention: original bytes must remain a prefix
            n = entry["bytes_whole"]
            if total < entry["lines"]:
                alarms.append(f"{p}: SHRUNK {total} < baselined "
                              f"{entry['lines']} lines")
                continue
            dig, ok = prefix_digest(p, n)
            if not ok:
                alarms.append(f"{p}: file ends before baselined "
                              f"{n} bytes")
            elif dig != entry["sha256"]:
                alarms.append(f"{p}: PREFIX DRIFT — original {n} bytes "
                              f"changed (in-place edit of history)")
            # else intact
        else:
            # legacy convention (line-based prefix digest)
            n = entry["lines"]
            if total < n:
                alarms.append(f"{p}: SHRUNK {total} < baselined {n} lines")
                continue
            dig, ok = legacy_prefix_digest(p, n)
            if not ok:
                alarms.append(f"{p}: file ends before baselined {n} lines")
            elif dig != entry["sha256"]:
                alarms.append(f"{p}: PREFIX DRIFT — first {n} lines changed "
                              f"(in-place edit of history)")

    if mode == "snapshot":
        for p in prot:
            if os.path.exists(p):
                total = count_lines(p)
                wdig, wbytes = whole_digest(p)
                bl[p] = {"lines": total, "sha256": wdig,
                         "bytes_whole": wbytes, "snapshotted": now,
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