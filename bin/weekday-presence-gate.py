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

Holiday addendum (2026-12-31 03:3x CET, holiday-presence-fix):
  Swedish public holidays that fall on a weekday are demoted from ALARM to
  informational, same class as weekend zeros. Rationale: on nyarsdagen /
  trettondedag jul / good friday / easter monday / ascension day / juldag /
  andre juldagen a zero-record day is the EXPECTED state (quiet news day),
  not a missed-run signal; the digest still runs, there is just less to
  ingest. Midsommardagen and allihelsedagen are Saturdays by construction
  (since 2005/2001) so they never affect the weekday class and are skipped.
  Holiday computation is stdlib-only: fixed dates + Meeus easter algorithm.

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

# --- Swedish public holidays (stdlib computation) -------------------------
_FIXED_HOLIDAYS = {  # (month, day) -> name; weekday-capable ones only matter
    (1, 1): "nyarsdagen",
    (1, 6): "trettondedag jul",
    (6, 6): "sveriges nationaldag",
    (12, 25): "juldagen",
    (12, 26): "andre juldagen",
}
# Midsommardagen (Sat) and allihelsedagen (Sat) are Saturdays by construction
# since 2005/2001 -> never weekday-class; not listed.


def _easter(y):
    """Meeus/Jones/Butcher Gregorian easter algorithm."""
    a = y % 19
    b = y // 100
    c = y % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return datetime.date(y, month, day)


def swedish_holidays(year):
    """Set of ISO dates of Swedish public holidays falling in `year`."""
    hol = set()
    for (mo, dy), name in _FIXED_HOLIDAYS.items():
        try:
            hol.add(datetime.date(year, mo, dy).isoformat())
        except ValueError:
            pass
    e = _easter(year)
    for delta, name in ((-2, "langfredagen"), (1, "paskarmandag"),
                        (39, "Kristi himmelfartsdag")):
        d = e + datetime.timedelta(days=delta)
        if d.year == year:
            hol.add(d.isoformat())
    return hol


_HOLIDAY_CACHE = {}


def holidays_for(d):
    if d.year not in _HOLIDAY_CACHE:
        _HOLIDAY_CACHE[d.year] = swedish_holidays(d.year)
    return d.isoformat() in _HOLIDAY_CACHE[d.year]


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
    weekday_zeros, weekend_zeros, holiday_zeros, checked = [], [], [], 0
    d = EFFECTIVE_START
    while d <= end:
        checked += 1
        n = per.get(d.isoformat(), 0)
        if n == 0:
            tag = "%s(%s)" % (d.isoformat(), d.strftime("%a"))
            if d.weekday() >= 5:
                weekend_zeros.append(tag)
            elif holidays_for(d):
                holiday_zeros.append(tag)
            else:
                weekday_zeros.append(tag)
        d += datetime.timedelta(days=1)
    if weekday_zeros:
        print("weekday-presence-gate: ALARM %d zero-record weekdays in "
              "effective window [%s..%s] (checked %d days): %s"
              % (len(weekday_zeros), EFFECTIVE_START.isoformat(),
                 end.isoformat(), checked, ", ".join(weekday_zeros)))
        return 1
    note = ""
    if weekend_zeros:
        note += " (weekend zeros, informational: %s)" % ", ".join(weekend_zeros)
    if holiday_zeros:
        note += " (holiday zeros, informational: %s)" % ", ".join(holiday_zeros)
    print("weekday-presence-gate: OK 0 zero-record weekdays in effective "
          "window [%s..%s], %d days checked, %d records%s"
          % (EFFECTIVE_START.isoformat(), end.isoformat(), checked,
             sum(per.values()), note))
    return 0


if __name__ == "__main__":
    sys.exit(main())