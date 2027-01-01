#!/usr/bin/env python3
"""gated-work-reminder.py — print the next-due date-gated lab commitment.

q1-gated-work-calendar project step 2 (2027-01-01): the calendar artifact
consolidates every date-gated commitment across the four state surfaces
(state.json active_projects/idea_backlog, prediction registry, memo hooks).
This tool makes the artifact actionable at build time: build-archive runs it
non-fatal and prints one labeled line, so a dated commitment can never be
lost across surfaces - the build itself reminds.

Input:  state/q1-gated-work-calendar-2027-01-01.json (date_gated[] with a
        'due' field; leading '~' means approximate and is stripped).
Output: one line starting 'gated-work: ' naming the next-due item within
        the horizon, plus the overdue count.

Exit codes:
  0  quiet/normal - a next-due item exists within the horizon, none overdue
  1  advisory     - overdue items exist (due date strictly before today),
                    or no date-gated items remain at all
  2  tool error   - calendar missing / bad JSON / missing date_gated key

Never fails a build (wired non-fatal; same rc contract as
proposal-decay-census.py and anchor-leak-census.py).

Dogfood battery (2027-01-01):
  live            -> rc0, next-due H73-3 (~2027-01-02), 0 overdue
  --today 01-05   -> rc1, R1C-RECHECK overdue (due 01-04)
  bad json        -> rc2
  missing file    -> rc2
"""
import json
import os
import sys
from datetime import datetime, timedelta

HOME = os.path.expanduser('~')
DEFAULT_CALENDAR = os.path.join(
    HOME, 'lab-archive', 'state', 'q1-gated-work-calendar-2027-01-01.json')
HORIZON_DAYS = 14


def stockholm_today():
    """Current date in Europe/Stockholm (VM clock is UTC)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo('Europe/Stockholm')).date()
    except Exception:
        # Fallback: CET in winter / CEST in summer - both +1/+2; use +1
        # (correct for the Jan-Jun window this artifact lives in) and
        # accept a 1h-boundary edge case rather than fail.
        return (datetime.utcnow() + timedelta(hours=1)).date()


def parse_due(s):
    """Strip leading '~' (approximate marker) and parse YYYY-MM-DD."""
    s = s.strip().lstrip('~').strip()
    return datetime.strptime(s, '%Y-%m-%d').date()


def main():
    args = sys.argv[1:]
    calendar_path = DEFAULT_CALENDAR
    today = stockholm_today()
    quiet = '--quiet' in args
    if '--today' in args:
        today = datetime.strptime(
            args[args.index('--today') + 1], '%Y-%m-%d').date()
    if '--calendar' in args:
        calendar_path = args[args.index('--calendar') + 1]

    try:
        with open(calendar_path) as f:
            cal = json.load(f)
    except FileNotFoundError:
        print('gated-work: ERROR calendar missing: %s' % calendar_path)
        return 2
    except (json.JSONDecodeError, ValueError) as e:
        print('gated-work: ERROR bad JSON: %s' % e)
        return 2

    entries = cal.get('date_gated')
    if not isinstance(entries, list):
        print('gated-work: ERROR no date_gated list in artifact')
        return 2

    upcoming, overdue, unparseable = [], [], []
    for ent in entries:
        due_s = str(ent.get('due', ''))
        item = str(ent.get('item', '?'))
        try:
            due = parse_due(due_s)
        except ValueError:
            unparseable.append(item)
            continue
        days = (due - today).days
        if days < 0:
            overdue.append((days, item, due_s))
        elif days <= HORIZON_DAYS:
            upcoming.append((days, item, due_s))

    upcoming.sort()
    overdue.sort()

    if unparseable:
        print('gated-work: WARN %d unparseable due dates: %s'
              % (len(unparseable), '; '.join(unparseable)))

    def emit(line, rc):
        """--quiet = labeled line only (build wiring); default adds detail."""
        print(line)
        if not quiet:
            for d, i, s in sorted(overdue):
                print('  overdue: %s (due %s, %dd ago)' % (i, s, -d))
            for d, i, s in upcoming:
                print('  upcoming: %s (due %s, in %dd)' % (i, s, d))
            for i in unparseable:
                print('  unparseable: %s' % i)
        return rc

    if not upcoming and not overdue:
        # Nothing within horizon: report the earliest future item anyway
        # (informational rc0) - the horizon is a reminder window, not a cap.
        future = []
        for ent in entries:
            try:
                due = parse_due(str(ent.get('due', '')))
            except ValueError:
                continue
            if (due - today).days > HORIZON_DAYS:
                future.append(((due - today).days,
                               str(ent.get('item', '?')),
                               str(ent.get('due', ''))))
        future.sort()
        if future:
            days, item, due_s = future[0]
            line = ('gated-work: next-due %s (%s, in %dd, beyond %dd horizon)'
                    % (item, due_s, days, HORIZON_DAYS))
        else:
            line = ('gated-work: no date-gated items remain '
                    '(all consumed or past)')
        return emit(line, 0)

    if overdue:
        days, item, due_s = overdue[0]
        line = ('gated-work: OVERDUE %s (%s, %dd ago); %d overdue total'
                % (item, due_s, -days, len(overdue)))
        if upcoming:
            d2, i2, s2 = upcoming[0]
            line += ' | next-due %s (%s, in %dd)' % (i2, s2, d2)
        return emit(line, 1)

    days, item, due_s = upcoming[0]
    line = 'gated-work: next-due %s (%s, in %dd)' % (item, due_s, days)
    if len(upcoming) > 1:
        line += ' (+%d more within %dd)' % (len(upcoming) - 1, HORIZON_DAYS)
    return emit(line, 0)


if __name__ == '__main__':
    sys.exit(main())