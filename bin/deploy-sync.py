#!/usr/bin/env python3
"""deploy-sync.py — verify the deployed dataset copy matches the canonical source.

Failure mode this guards (2026-12-17 20:05 tick): records appended to the
DEPLOYED copy (site/data/incidents.jsonl) instead of the canonical source
(~/.hermes/cache/threat-dataset/incidents.jsonl) are silently reverted by the
next hourly build. This tool is read-only: it compares hashes and, if the
files differ, reports which records exist only on one side.

Exit codes: 0 = in sync, 1 = diverged, 2 = a file is missing/unreadable.
Stdlib only.
"""
import hashlib
import json
import sys

CANONICAL = "/home/hermes/.hermes/cache/threat-dataset/incidents.jsonl"
DEPLOYED = "/home/hermes/lab-archive/site/data/incidents.jsonl"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def record_keys(path):
    """Set of (date, title) keys; records have no explicit id field."""
    keys = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            keys.add((rec.get("date", "?"), rec.get("title", "?")))
    return keys


def main():
    # Hook (gate-canary-suite step 3): --canonical/--deployed PATH override
    # the live pair for fixture drills; defaults unchanged. Additive.
    canonical, deployed = CANONICAL, DEPLOYED
    argv = sys.argv[1:]
    if '--canonical' in argv:
        canonical = argv[argv.index('--canonical') + 1]
    if '--deployed' in argv:
        deployed = argv[argv.index('--deployed') + 1]
    CANONICAL_L, DEPLOYED_L = canonical, deployed
    try:
        ch, dh = sha256(canonical), sha256(deployed)
    except OSError as e:
        print(f"ERROR: {e}")
        return 2
    print(f"canonical: {canonical}")
    print(f"  sha256 {ch}  ({sum(1 for _ in open(canonical))} lines)")
    print(f"deployed:  {deployed}")
    print(f"  sha256 {dh}  ({sum(1 for _ in open(deployed))} lines)")

    if ch == dh:
        print("SYNC OK: deployed copy identical to canonical source.")
        return 0

    ck, dk = record_keys(canonical), record_keys(deployed)
    only_deployed = dk - ck   # will be REVERTED by next hourly build
    only_canonical = ck - dk  # not yet deployed (build pending)
    print(f"DIVERGED: {len(only_canonical)} rec(s) only in canonical, "
          f"{len(only_deployed)} rec(s) only in deployed.")
    for d, t in sorted(only_canonical):
        print(f"  canonical-only: [{d}] {t}")
    for d, t in sorted(only_deployed):
        print(f"  deployed-only:  [{d}] {t}  <- will be reverted by next build")
    return 1


if __name__ == "__main__":
    sys.exit(main())
