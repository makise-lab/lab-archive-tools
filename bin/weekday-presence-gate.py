#!/usr/bin/env python3
"""weekday-presence-gate.py - alarm on zero-record WEEKDAYS in incidents.jsonl.

Origin: year-end-corpus-retro 2026-12-30 findings 2+3. The corpus effective
window starts 2026-12-14 (ramp artifact: first 6 days carry 5 recs total);
ingestion went continuous-daily from ~12-19. Within the effective window a
weekday with 0 records is a signal (missed/failed digest run or a quiet
news day worth noting); weekend zeros are reported informationally, not
alarmed (weekend coverage is newer and thinner by nature).

Design decisions (pinned):
  - Window: [EFFECTIVE_START .. yesterday in Europe/Stockholm]. The current
    day is EXCLUDED: the 03:00 build precedes the 07:30 digest, so "today=0"
    would alarm vacuously every morning.
  - Weekday zero -> rc 1 (alarm). Weekend zero -> informational note.
  - Clean -> rc 0. Input error -> rc 2.

Non-fatal wiring into build-archive.py follows the pin-gate-matrix pattern.
Read-only. Stdlib only.
"""
import json, os, sys, datetime

HOME = os.path.expanduser("~")
CORPUS = os.path.join(HOME, "lab-archive/site/data/incidents.jsonl")
EFFECTIVE_START = datetime.date(2026, 12, 14)   # retro finding 1: ramp artifact
STOCKHOLM = datetime.timezone(datetime.timedelta(hours=1))  # CET; CEST handled
                                                          # by date math only on
                                                          # year boundaries - see
                                                          # note below.


def stockholm_today():
    """Best-effort Stockholm date without zoneinfo dependency assumptions:
    use TZ if zoneinfo available, else fall back to UTC+1 (Dec window is CET).
    For dates past March, zoneinfo path is used."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Stockholm")).date()
    except Exception:
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).date()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else CORPUS
    try:
        recs = [json.loads(l) for l in open(path) if l.strip()]
    except Exception as e:
        print("weekday-presence-gate: INPUT ERROR %s" % e)
        return 2
    per = {}
    for r in recs:
        d = r.get("date", "")
        if d:
            per[d] = per.get(d, 0) + 1
    today = stockholm_today()
    end = today - datetime.timedelta(days=1)   # last completed day
    if end < EFFECTIVE_START:
        print("weekday-presence-gate: OK window not yet open (effective "
              "start %s)" % EFFECTIVE_START.isoformat())
        return 0
    weekday_zeros, weekend_zeros, checked = [], [], 0
    d = EFFECTIVE_START
    while d <= end:
        checked += 1
        n = per.get(d.isoformat(), 0)
        if n == 0:
            (weekend_zeros if d.weekday() >= 5 else weekday_zeros).append(
                "%s(%s)" % (d.isoformat(), d.strftime("%a")))
        d += datetime.timedelta(days=1)
    if weekday_zeros:
        print("weekday-presence-gate: ALARM %d zero-record weekdays in "
              "effective window [%s..%s] (checked %d days): %s"
              % (len(weekday_zeros), EFFECTIVE_START.isoformat(),
                 end.isoformat(), checked, ", ".join(weekday_zeros)))
        return 1
    note = ""
    if weekend_zeros:
        note = " (weekend zeros, informational: %s)" % ", ".join(weekend_zeros)
    print("weekday-presence-gate: OK 0 zero-record weekdays in effective "
          "window [%s..%s], %d days checked, %d records%s"
          % (EFFECTIVE_START.isoformat(), end.isoformat(), checked,
             sum(per.values()), note))
    return 0


if __name__ == "__main__":
    sys.exit(main())