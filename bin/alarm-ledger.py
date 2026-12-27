#!/usr/bin/env python3
"""alarm-ledger.py — reader for state/alarm-ledger.jsonl (project
alarm-ledger-instrument step 3, wired 2026-12-25 ~11:4x CET).

Design pinned in proposals/alarm-ledger-instrument-2026-12-25.md:
  - append-only machine twin of gate alarm emissions (writer:
    build-archive.py::_alarm_ledger / _alarm_ledger_auto)
  - reader yields the per-gate yield table that replaces the census's
    regex method; cross-check hook C: must reproduce the 12-25 census
    numbers on an overlapping window.

Usage:
  alarm-ledger.py --report [N]     per-gate yield table, last N builds
                                  (default: all). Alarm classes counted;
                                  OK lines reported separately (context,
                                  not alarms).
  alarm-ledger.py --gaps           wiring-gap detector (falsification
                                  hook A): lists builds present in
                                  build-history.jsonl that emitted NO
                                  ledger line at all, and gates that
                                  vanish mid-window.
  alarm-ledger.py --window START END   filter by ts (ISO or 'YYYY-MM-DD').

Exit: 0 always (informational reader). Stdlib only.
"""
import json
import sys
from collections import defaultdict
from datetime import datetime, date
from pathlib import Path

HOME = Path.home()
LEDGER = HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'
HISTORY = HOME / 'lab-archive' / 'state' / 'build-history.jsonl'

ALARM_CLS = {'WARN', 'WARN-ROSE', 'TREND', 'CUMULATIVE', 'FAIL',
             'CANARY-FAIL', 'DRIFT', 'IMPROVED', 'OTHER'}


def _load(path):
    rows = []
    try:
        for ln in path.read_text(encoding='utf-8').splitlines():
            ln = ln.strip()
            if not ln:
                continue
            try:
                rows.append(json.loads(ln))
            except Exception:
                pass  # corrupt line: skip, report via count below
    except FileNotFoundError:
        pass
    return rows


def _in_window(row, start, end):
    ts = row.get('ts', '')
    if start and ts < start:
        return False
    if end and ts > end + 'T23:59:59Z' if len(end) == 10 else end and ts > end:
        return False
    return True


def cmd_report(args):
    n = None
    for a in args:
        if a.isdigit():
            n = int(a)
    start = end = None
    if '--window' in args:
        i = args.index('--window')
        try:
            start, end = args[i + 1], args[i + 2]
        except IndexError:
            print('alarm-ledger: --window needs START END')
            return
    rows = _load(LEDGER)
    corrupt = 0
    try:
        total_lines = len(LEDGER.read_text(encoding='utf-8').splitlines())
        corrupt = total_lines - len(rows)
    except FileNotFoundError:
        print('alarm-ledger: ledger absent (%s) — writer not yet run?' % LEDGER)
        return
    if start or end:
        rows = [r for r in rows if _in_window(r, start or '', end or '')]
    if n:
        builds = sorted({r.get('build', '') for r in rows})
        keep = set(builds[-n:])
        rows = [r for r in rows if r.get('build', '') in keep]
    per_gate = defaultdict(lambda: defaultdict(int))
    per_build = defaultdict(int)
    for r in rows:
        cls = r.get('cls', '?')
        per_gate[r.get('gate', '?')][cls] += 1
        if cls in ALARM_CLS:
            per_build[r.get('build', '?')] += 1
    print('alarm-ledger report: %d rows (%d corrupt skipped), %d builds, '
          'window %s..%s' % (len(rows), corrupt, len(per_build),
                             start or 'beginning', end or 'now'))
    print('%-28s %6s  %s' % ('gate', 'alarm', 'class breakdown'))
    for gate in sorted(per_gate):
        br = per_gate[gate]
        alarms = sum(v for k, v in br.items() if k in ALARM_CLS)
        detail = ' '.join('%s=%d' % (k, v) for k, v in sorted(br.items()))
        print('%-28s %6d  %s' % (gate, alarms, detail))
    # R1/R3 rung breakdown (project r1-ledger-wiring, 2026-12-27): src field
    # distinguishes write-time emitters (R1) from the build-time writer (R3).
    per_src = defaultdict(lambda: [0, 0])
    for r in rows:
        s = r.get('src', '?')
        per_src[s][0] += 1
        if r.get('cls', '?') in ALARM_CLS:
            per_src[s][1] += 1
    if len(per_src) > 1:
        print('\nby src (rung: R1=write-time tool, R3=build-archive.py):')
        for s in sorted(per_src):
            tot, al = per_src[s]
            rung = 'R1' if s != 'build-archive.py' else 'R3'
            print('  %-24s %s  rows=%d alarms=%d' % (s, rung, tot, al))
    if per_build:
        print('\nalarms per build (last 10):')
        for b in sorted(per_build)[-10:]:
            print('  %s  %d' % (b, per_build[b]))


def cmd_gaps(args):
    rows = _load(LEDGER)
    hist = _load(HISTORY)
    if not rows:
        print('alarm-ledger --gaps: ledger empty, nothing to compare')
        return
    ledger_builds = {r.get('build', '') for r in rows}
    gates_by_build = defaultdict(set)
    for r in rows:
        gates_by_build[r.get('build', '')].add(r.get('gate', ''))
    hist_builds = [h.get('ts', '') for h in hist if h.get('ts', '')]
    wired_from = min(ledger_builds)
    silent = [b for b in hist_builds if b >= wired_from and b not in ledger_builds]
    print('alarm-ledger --gaps: %d ledger builds, wired from %s'
          % (len(ledger_builds), wired_from))
    print('builds with NO ledger line since wiring: %d%s'
          % (len(silent), (' (' + ', '.join(silent[-5:]) + ')') if silent else ''))
    all_gates = defaultdict(set)
    for r in rows:
        all_gates[r.get('gate', '')].add(r.get('build', ''))
    vanished = []
    for gate, builds in sorted(all_gates.items()):
        bs = sorted(builds)
        if len(bs) >= 3:
            last = bs[-1]
            later = [b for b in ledger_builds if b > last]
            if later and gate not in set().union(
                    *[gates_by_build[b] for b in later]):
                vanished.append((gate, last, len(later)))
    if vanished:
        print('gates absent for >=1 build after last emission (wiring-gap '
              'suspects):')
        for gate, last, cnt in vanished:
            print('  %s last=%s absent-over=%d builds' % (gate, last, cnt))
    else:
        print('no gate vanish detected (all gates emit or never started)')


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return
    if args[0] == '--report':
        cmd_report(args[1:])
    elif args[0] == '--gaps':
        cmd_gaps(args[1:])
    else:
        print('alarm-ledger: unknown mode %r (use --report or --gaps)' % args[0])


if __name__ == '__main__':
    main()