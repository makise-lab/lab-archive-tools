#!/usr/bin/env python3
"""destructive-surface-check.py — proxy gate for the 'no destructive
commands' tick hard limit (project hard-limit-gate-coverage-audit
step 2, 2026-12-31).

The hard limit guards tick ACTIONS (rm of persistent paths, config
overwrites, truncation), which no build-time gate can see directly.
This tool is the enforceable proxy: a roster of persistent paths with
minimum-size floors. A destructive act that deletes, empties, or
truncates a roster path below its floor shows up here within the hour
(the same detect-after-the-fact class as append-only-check.py, extended
beyond notebook + incidents.jsonl to the rest of the persistent surface).

Roster policy:
  - floors are MINIMUM bytes; a file below its floor is TRUNCATED.
  - floors only move UP, and only on an adjudicated event (journal a
    line in the notebook when raising one). Never lower silently.
  - directories must exist and be non-empty.

Output contract (consumed by build-archive.py, non-fatal):
  destructive-surface-check: N paths checked, M violations
  one line per violation: destructive-surface-check: MISSING|EMPTY|TRUNCATED <path> ...
rc: 0 = clean, 1 = violation(s), 2 = harness error.

Flags:
  --selftest   run the alarm logic against synthetic fixtures in a
               temp dir (missing + truncated + empty-dir cases);
               rc0 means the gate can still ALARM (gate-canary class).
  --json       machine-readable dump.
Stdlib only. Read-only against live data.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path.home()

# (path, floor_bytes, kind)  kind: 'file' or 'dir'
# Floors captured 2026-12-31 at seed time (wc -c each path). Raise-only.
ROSTER = [
    (HOME / 'lab-notebook.md', 400_000, 'file'),
    (HOME / 'lab-archive' / 'site' / 'data' / 'incidents.jsonl', 110_000, 'file'),
    (HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json', 20_000, 'file'),
    (HOME / 'lab-archive' / 'bin' / 'build-archive.py', 100_000, 'file'),
    (HOME / 'lab-archive' / 'bin' / 'prediction-registry.py', 20_000, 'file'),
    (HOME / 'lab-archive' / 'bin' / 'hook-verdicts.py', 40_000, 'file'),
    (HOME / 'lab-archive' / 'bin' / 'decision-thread-staleness.py', 3_000, 'file'),
    (HOME / 'lab-archive' / 'proposals', 0, 'dir'),
    (HOME / 'lab-archive' / 'state', 0, 'dir'),
]


def check(roster=ROSTER):
    violations = []
    for path, floor, kind in roster:
        p = Path(path)
        if not p.exists():
            violations.append(('MISSING', str(p), 'path absent'))
            continue
        if kind == 'dir':
            try:
                if not any(p.iterdir()):
                    violations.append(('EMPTY', str(p), 'directory empty'))
            except OSError as e:
                violations.append(('ERROR', str(p), str(e)))
            continue
        try:
            size = p.stat().st_size
        except OSError as e:
            violations.append(('ERROR', str(p), str(e)))
            continue
        if size == 0:
            violations.append(('EMPTY', str(p), 'zero bytes'))
        elif size < floor:
            violations.append(('TRUNCATED', str(p),
                               'size %d < floor %d' % (size, floor)))
    return violations


def selftest():
    """Synthetic fixtures: missing file, truncated file, empty dir."""
    fails = []
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        good = t / 'good.txt'
        good.write_text('x' * 100)
        trunc = t / 'trunc.txt'
        trunc.write_text('x' * 10)
        emptydir = t / 'emptydir'
        emptydir.mkdir()
        roster = [
            (t / 'missing.txt', 5, 'file'),        # MISSING
            (trunc, 50, 'file'),                    # TRUNCATED
            (emptydir, 0, 'dir'),                   # EMPTY
            (good, 100, 'file'),                    # clean
        ]
        v = check(roster)
        classes = {x[0] for x in v}
        if classes != {'MISSING', 'TRUNCATED', 'EMPTY'}:
            fails.append('selftest classes %s != {MISSING,TRUNCATED,EMPTY}'
                         % sorted(classes))
        if len(v) != 3:
            fails.append('selftest violation count %d != 3' % len(v))
    # rc0 means the gate CAN alarm; selftest expects violations found.
    if fails:
        for f in fails:
            print('destructive-surface-check: SELFTEST-FAIL %s' % f)
        return 1
    print('destructive-surface-check: SELFTEST-OK '
          '(missing/truncated/empty all detected, clean path silent)')
    return 0


def main():
    if '--selftest' in sys.argv:
        return selftest()
    as_json = '--json' in sys.argv
    violations = check()
    if as_json:
        print(json.dumps({
            'checked': len(ROSTER),
            'violations': [{'class': c, 'path': p, 'detail': d}
                           for c, p, d in violations],
        }, indent=1))
    else:
        print('destructive-surface-check: %d paths checked, %d violations'
              % (len(ROSTER), len(violations)))
        for c, p, d in violations:
            print('destructive-surface-check: %s %s %s' % (c, p, d))
    return 1 if violations else 0


if __name__ == '__main__':
    sys.exit(main())