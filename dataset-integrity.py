#!/usr/bin/env python3
"""dataset-integrity.py - append-only hash log for incidents.jsonl.

Appends one line per run to ~/lab-archive/integrity-log.txt:
    <UTC ISO timestamp> <sha256 of incidents.jsonl> <line count>

Purpose: durable audit trail for the lab's append-only rule. If the
dataset is ever rewritten, truncated, or reordered, the hash changes;
diff against previous entries to detect it. The log itself is also
append-only (never rewritten).

Usage: python3 dataset-integrity.py [--quiet]
Exit 0 = logged; 2 = dataset missing.
"""
import datetime
import hashlib
import pathlib
import sys

DATASET = pathlib.Path.home() / "lab-archive" / "site" / "data" / "incidents.jsonl"
LOG = pathlib.Path.home() / "lab-archive" / "integrity-log.txt"


def main() -> int:
    quiet = "--quiet" in sys.argv
    if not DATASET.exists():
        print(f"MISSING {DATASET}")
        return 2
    data = DATASET.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    n = data.count(b"\n")
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with LOG.open("a") as f:
        f.write(f"{ts} {sha} {n}\n")
    if not quiet:
        print(f"logged {ts} sha={sha[:16]}... lines={n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
