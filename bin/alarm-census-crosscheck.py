#!/usr/bin/env python3
"""alarm-census-crosscheck.py — falsification hook C instrument
(project alarm-ledger-instrument, design pinned in
proposals/alarm-ledger-instrument-2026-12-25.md):

  C. METHOD DIVERGENCE: a future ledger-based census disagreeing with a
  notebook-regex census on the same window falsifies one of the two
  methods; adjudicate which before trusting either.

Side A (ledger): state/alarm-ledger.jsonl alarm-class rows in the window,
counted per gate. Side B (notebook): lab-notebook.md lines in the window
matching the alarm-yield-census step-1 vocabulary
(ROSE|WARN|FAIL|alarm|FALSIFIED|FP|true-pos|false-alarm|NO-GROWTH|stale,
case-insensitive — IDENTICAL regex to the census, so method divergence is
the only variable), bucketed by which ledger-gate names the line mentions.

Output: per-gate agreement table (ledger count vs notebook-mention count,
delta), divergence candidates (ledger gate with zero notebook mentions),
and context lines (notebook alarm-vocab lines mentioning no ledger gate).

CAVEATS (pinned):
  - Line-level counts, not event-level: the census step-2 split multi-alarm
    lines; this tool does not. Deltas > 0 are divergence CANDIDATES for
    adjudication, not verdicts.
  - Ledger ts is UTC; notebook line datetimes are CET. Window is computed
    at datetime level: ledger coverage [min ts, max ts] converted to CET
    (fixed +1 winter offset; a DST-boundary window would be off 1h) plus a
    +1h narration-lag margin so the tick that logs the last build is
    inside the window.
  - Notebook side is prose: a gate can be mentioned without being the
    alarm's subject (the census's 'decision'-bucket contamination class).

Usage:
  alarm-census-crosscheck.py [--window START END]   (dates YYYY-MM-DD;
  default = ledger coverage window, min..max ts date)
Exit: 0 always (informational). Stdlib only.
"""
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HOME = Path.home()
LEDGER = HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'
NOTEBOOK = HOME / 'lab-notebook.md'

# IDENTICAL to alarm-yield-census step-1 (see that memo, method section).
ALARM_RE = re.compile(
    r'ROSE|WARN|FAIL|alarm|FALSIFIED|FP|true-pos|false-alarm|NO-GROWTH|stale',
    re.IGNORECASE)

# Mirror of alarm-ledger.py ALARM_CLS (hyphenated filename, duplicated here
# rather than importlib-loaded; keep in sync if the reader changes).
ALARM_CLS = {'WARN', 'WARN-ROSE', 'TREND', 'CUMULATIVE', 'FAIL',
             'CANARY-FAIL', 'DRIFT', 'IMPROVED', 'OTHER'}


def _parse_ts(ts):
    """ISO ts (ledger, UTC) -> naive datetime."""
    return datetime.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S')


def _parse_nb_dt(line):
    """Notebook line 'YYYY-MM-DD HH:MM ...' (CET) -> naive datetime, or
    None if the prefix does not parse."""
    m = re.match(r'^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) ', line)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1) + ' ' + m.group(2),
                                 '%Y-%m-%d %H:%M')
    except ValueError:
        return None


def load_ledger_window(w_start=None, w_end=None):
    """Return (rows, gates, lo_cet, hi_cet, corrupt). lo/hi are the ledger
    coverage window in CET datetime space (min/max ts +1h offset, plus a
    +1h narration-lag margin on hi). Explicit --window dates override."""
    rows, all_gates = [], set()
    ts_list = []
    corrupt = 0
    with LEDGER.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                corrupt += 1
                continue
            all_gates.add(r.get('gate', '?'))
            try:
                ts_list.append(_parse_ts(r.get('ts', '')))
            except ValueError:
                continue
    if not ts_list:
        print('alarm-census-crosscheck: ledger empty or unreadable',
              file=sys.stderr)
        sys.exit(0)
    CET = timedelta(hours=1)  # winter offset; DST-boundary caveat pinned
    lo = min(ts_list) + CET
    hi = max(ts_list) + CET + timedelta(hours=1)  # narration-lag margin
    if w_start:
        lo = datetime.strptime(w_start, '%Y-%m-%d')
    if w_end:
        hi = datetime.strptime(w_end, '%Y-%m-%d') + timedelta(hours=23,
                                                              minutes=59)
    for r_line in _ledger_rows():
        d = _parse_ts(r_line.get('ts', '')) + CET
        if lo <= d <= hi and r_line.get('cls') in ALARM_CLS:
            rows.append(r_line)
    return rows, all_gates, lo, hi, corrupt


def _ledger_rows():
    with LEDGER.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def load_notebook_window(lo, hi):
    """Return (alarm_lines, dated_lines_in_window) — notebook lines whose
    CET datetime falls in [lo, hi] and whose text matches the census alarm
    vocabulary."""
    out, n_in_window = [], 0
    with NOTEBOOK.open() as f:
        for line in f:
            dt = _parse_nb_dt(line)
            if dt is None or not (lo <= dt <= hi):
                continue
            n_in_window += 1
            if ALARM_RE.search(line):
                out.append((dt, line.rstrip()))
    return out, n_in_window


def main():
    args = sys.argv[1:]
    w_start = w_end = None
    if args and args[0] == '--window':
        if len(args) < 3:
            print('usage: --window START END (YYYY-MM-DD)', file=sys.stderr)
            sys.exit(0)
        w_start, w_end = args[1], args[2]

    rows, gates, lo, hi, corrupt = load_ledger_window(w_start, w_end)
    nb_lines, nb_total = load_notebook_window(lo, hi)

    # Side A: per-gate alarm counts (ledger).
    a_counts = defaultdict(int)
    a_cls = defaultdict(lambda: defaultdict(int))
    for r in rows:
        a_counts[r['gate']] += 1
        a_cls[r['gate']][r['cls']] += 1

    # Side B: per-gate mention counts (notebook alarm-vocab lines mentioning
    # the gate name, case-insensitive substring).
    gate_list = sorted(gates, key=len, reverse=True)  # longest first
    b_counts = defaultdict(int)
    b_hits = defaultdict(list)
    for d, line in nb_lines:
        low = line.lower()
        mentioned = [g for g in gate_list if g.lower() in low]
        for g in mentioned:
            b_counts[g] += 1
            b_hits[g].append((d.strftime('%H:%M'), line[:160]))

    print(f'alarm-census-crosscheck: window {lo:%Y-%m-%d %H:%M} .. '
          f'{hi:%Y-%m-%d %H:%M} CET (ledger rows alarm={len(rows)} '
          f'corrupt={corrupt}; notebook alarm-vocab={len(nb_lines)} of '
          f'{nb_total} dated lines in window)')
    print()
    print(f'{"gate":30s} {"ledger":>6s} {"notebook":>8s} {"delta":>6s}  classes')
    divergences = []
    for g in sorted(set(a_counts) | set(b_counts)):
        a, b = a_counts.get(g, 0), b_counts.get(g, 0)
        cls = ','.join(f'{k}={v}' for k, v in sorted(a_cls.get(g, {}).items()))
        mark = '' if a == b else ('  <-- DIVERGENCE' if a or b else '')
        print(f'{g:30s} {a:6d} {b:8d} {a - b:+6d}  {cls}{mark}')
        if a != b:
            divergences.append(g)

    if divergences:
        print()
        print('Divergence candidates (adjudicate before trusting either '
              'method — hook C):')
        for g in divergences:
            print(f'  {g}: ledger={a_counts.get(g, 0)} '
                  f'notebook-mentions={b_counts.get(g, 0)}')
            for d, excerpt in b_hits.get(g, [])[:3]:
                print(f'    nb {d}: {excerpt}')
    else:
        print()
        print('No divergence: both methods agree per gate on this window.')

    unbucketed = [(d, l[:160]) for d, l in nb_lines
                  if not any(g.lower() in l.lower() for g in gate_list)]
    if unbucketed:
        print()
        print(f'Context: {len(unbucketed)} notebook alarm-vocab lines in '
              f'window mention NO ledger gate (census surface beyond the '
              f'ledger twin — not divergences by construction):')
        for d, excerpt in unbucketed[:5]:
            print(f'  nb {d}: {excerpt}')
        if len(unbucketed) > 5:
            print(f'  ... +{len(unbucketed) - 5} more')


if __name__ == '__main__':
    main()