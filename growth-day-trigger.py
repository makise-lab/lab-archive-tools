#!/usr/bin/env python3
"""growth-day-trigger.py — mechanical trigger for corpus-growth-gated residuals.

Motivation (2027-01-02 tick, project growth-day-trigger step 1): the H73-3
standing re-verify residual (hook-verdicts.py :60 note) and the r2 window's
T2 instance (r2-delayed-control-design-step2) both wait on ONE event-gated
condition that existed only in prose: "the first non-holiday build day with
corpus growth (earliest 2027-01-02)". Nothing detected it mechanically, so
firing depended on a tick happening to read the prose. This tool is the
enforcement layer for that interface (memo#1/#54 pattern, residual layer).

Trigger definition (pre-registered 2027-01-02, before any growth observed):
  GROWTH DAY = a Stockholm calendar date D such that ALL hold:
    (1) at least one build is recorded in build-history.jsonl on D;
    (2) max n_incidents over D's builds > --baseline-recs (default 209,
        the corpus size at the 2027-01-01 H73-3 adjudication);
    (3) D >= --earliest (default 2027-01-02);
    (4) D is NOT a Swedish public holiday (weekday-presence-gate's
        swedish_holidays(), stdlib Easter computation).
  The trigger fires on the FIRST such day in chronological order.

Semantics notes:
  - "growth" is measured against the adjudication baseline, not day-over-day:
    the residual text says "corpus growth" relative to the flat n=209 window
    the adjudication rests on. Day-over-day spikes above the baseline also
    qualify (condition 2 is against the baseline, monotone or not).
  - A corpus SHRINK (dedup) below the baseline resets nothing: condition 2
    simply is not met until n rises back above it.
  - Holiday dates are skipped, not postponed-and-counted: the first
    qualifying NON-holiday day is the trigger day.

Exit codes: 0 = TRIGGERED (growth day found; prints date + evidence),
            1 = NOT-YET (no qualifying day; prints current state),
            2 = error (missing/unparseable build-history, import failure).

Usage: python3 growth-day-trigger.py [--baseline-recs N] [--earliest ISO]
                                     [--build-history PATH] [--json]
"""
import argparse
import datetime as _dt
import importlib.util
import json
import os
import sys

BIN_DIR = os.path.dirname(os.path.abspath(__file__))
HIST_DEFAULT = os.path.expanduser('~/lab-archive/state/build-history.jsonl')
BASELINE_DEFAULT = 209   # H73-3 adjudication 2027-01-01: n=209 flat
EARLIEST_DEFAULT = '2027-01-02'
CEST = _dt.timedelta(hours=1)  # Jan: Europe/Stockholm == UTC+1 (no DST in Jan)


def _load_holidays():
    """Import swedish_holidays() from sibling weekday-presence-gate.py."""
    path = os.path.join(BIN_DIR, 'weekday-presence-gate.py')
    spec = importlib.util.spec_from_file_location('wpg', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.swedish_holidays


def parse_utc_ts(s):
    """'2027-01-02 04:00 UTC' -> aware datetime (UTC)."""
    return _dt.datetime.strptime(s.strip(), '%Y-%m-%d %H:%M %Z').replace(
        tzinfo=_dt.timezone.utc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--baseline-recs', type=int, default=BASELINE_DEFAULT)
    ap.add_argument('--earliest', default=EARLIEST_DEFAULT)
    ap.add_argument('--build-history', default=HIST_DEFAULT)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    hist_path = a.build_history
    if not os.path.exists(hist_path):
        print(f'ERROR: build-history not found: {hist_path}', file=sys.stderr)
        return 2
    earliest = _dt.date.fromisoformat(a.earliest)
    hol_fn = _load_holidays()
    holidays = hol_fn(earliest.year) | hol_fn(earliest.year + 1)

    # Aggregate per Stockholm date: max n_incidents, build count, last ts.
    per_day = {}
    bad = 0
    try:
        with open(hist_path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                    ts = parse_utc_ts(r['ts'])
                    n = int(r['n_incidents'])
                except (KeyError, ValueError, TypeError):
                    bad += 1
                    continue
                d = (ts + CEST).date()
                cur = per_day.get(d)
                if cur is None or n > cur['max_n']:
                    per_day[d] = {'max_n': n, 'builds': (cur['builds'] if cur else 0) + 1,
                                  'last_ts_utc': r['ts']}
                elif cur is not None:
                    cur['builds'] += 1
    except OSError as e:
        print(f'ERROR: cannot read {hist_path}: {e}', file=sys.stderr)
        return 2

    days = sorted(per_day)
    if not days:
        print('ERROR: no parseable build rows', file=sys.stderr)
        return 2

    # Find first qualifying growth day.
    trigger = None
    for d in days:
        if d < earliest:
            continue
        if d.isoformat() in holidays:
            continue
        if per_day[d]['max_n'] > a.baseline_recs:
            trigger = d
            break

    last_day = days[-1]
    last = per_day[last_day]
    result = {
        'tool': 'growth-day-trigger',
        'baseline_recs': a.baseline_recs,
        'earliest': earliest.isoformat(),
        'holidays_checked': sorted(h for h in holidays
                                   if earliest.isoformat() <= h),
        'scanned_days': len(days),
        'unparseable_rows': bad,
        'latest_day': last_day.isoformat(),
        'latest_max_n': last['max_n'],
        'latest_builds': last['builds'],
        'triggered': trigger.isoformat() if trigger else None,
        'gated_residuals': ['H73-3 standing re-verify (hook-verdicts.py :60)',
                            'r2 window T2 instance (memo#73)'],
    }
    if a.json:
        print(json.dumps(result, indent=1))
    elif trigger:
        row = per_day[trigger]
        print(f'GROWTH-DAY-TRIGGERED: {trigger} '
              f'(n={row["max_n"]} > baseline {a.baseline_recs}, '
              f'{row["builds"]} build(s), non-holiday, >= earliest)')
        print(f'  fires: {", ".join(result["gated_residuals"])}')
    else:
        print(f'NOT-YET: no growth day >= {earliest.isoformat()} '
              f'(baseline n>{a.baseline_recs}, non-holiday). '
              f'Latest day {last_day.isoformat()}: max n={last["max_n"]} '
              f'({"flat at baseline" if last["max_n"] == a.baseline_recs else "below baseline"}) '
              f'across {len(days)} scanned day(s).')
    return 0 if trigger else 1


if __name__ == '__main__':
    sys.exit(main())