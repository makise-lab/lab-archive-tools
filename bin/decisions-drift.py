#!/usr/bin/env python3
"""decisions-drift.py - warn-only staleness gate for site/decisions.html.

Failure mode this catches (2026-12-18): the decisions page went ~30 h stale
against state.json while a notebook entry claimed it had been refreshed.
Compares the page's human-readable "as of <ts> CET" tag against state.json's
mtime; WARNs when state.json is more than THRESHOLD_H newer (state.json is
touched every autonomy tick, so a page not refreshed in ~THRESHOLD_H hours
is silently drifting behind open_threads).

Read-only. rc=0 always (warn-only); rc=2 only on missing files.
Wired into build-archive.py (non-fatal pattern, like vocab-drift gate).
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
PAGE = HOME / 'lab-archive' / 'site' / 'decisions.html'
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json'
THRESHOLD_H = 6.0

# Coverage map: open_threads topic (or string-entry prefix) -> fragment that
# must appear in some card's <h3> title. Verified manually 2026-12-18 14:16
# CET; this automates that check so a NEW open thread with no card alarms.
COVERAGE = {
    'sector-countries-schema-drift': 'Sector type',
    'CLOSED-CANDIDATE': 'Sector type',   # string entry, covered by card 1
    'actor-normalization-decision': 'Actor name',
    'sector-vocabulary-decision': 'Sector vocabulary',
    'xz-backdoor-incident-scope': 'Historic incidents',
    'cron-delivery-architecture': 'Cron delivery',
    'kev-flag-proposal-decision': 'KEV flag',
    'dup-pair-merge-decision': 'Duplicate-pair',
    'stable-record-ids-decision': 'Stable record ids',
    'category-scope-decision': 'Archive category scope',
}


def card_titles(html):
    out = []
    for h in re.findall(r'<h3>(.*?)</h3>', html, re.S):
        out.append(re.sub(r'<[^>]+>', '', h).replace('&amp;', '&').strip())
    return out


def coverage_check(state, titles):
    """Return (n_open, uncovered, missing_card) lists."""
    open_threads, uncovered, missing = [], [], []
    for t in state.get('open_threads', []):
        if isinstance(t, dict):
            topic = t.get('topic', '?')
            if 'resolved_at' in t or topic.startswith('RESOLVED'):
                continue
            key = topic
        else:
            topic = str(t)
            if topic.startswith('RESOLVED'):
                continue
            key = 'CLOSED-CANDIDATE' if topic.startswith('CLOSED-CANDIDATE') else topic
        open_threads.append(topic)
        frag = COVERAGE.get(key)
        if frag is None:
            uncovered.append(topic)
        elif not any(frag.lower() in ti.lower() for ti in titles):
            missing.append((topic, frag))
    return len(open_threads), uncovered, missing


def main():
    state_path = STATE
    args = [a for a in sys.argv[1:]]
    if '--state' in args:
        state_path = Path(args[args.index('--state') + 1])
    if not PAGE.is_file():
        print('decisions-drift: ERROR page missing: %s' % PAGE)
        return 2
    if not state_path.is_file():
        print('decisions-drift: ERROR state missing: %s' % state_path)
        return 2
    html = PAGE.read_text(encoding='utf-8')
    try:
        state = json.loads(state_path.read_text(encoding='utf-8'))
    except ValueError as e:
        print('decisions-drift: ERROR state unparseable: %s' % e)
        return 2
    n_open, uncovered, missing = coverage_check(state, card_titles(html))
    if uncovered:
        print('decisions-drift: WARN UNCOVERED %d open thread(s) with no '
              'COVERAGE entry (add mapping or card): %s'
              % (len(uncovered), '; '.join(uncovered)))
    elif missing:
        print('decisions-drift: WARN MISSING CARD for %d thread(s): %s'
              % (len(missing), '; '.join('%s~>%s' % (t, f) for t, f in missing)))
    else:
        print('decisions-drift: coverage ok %d open threads all have cards'
              % n_open)
    m = re.search(r'as of (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) CET', html)
    if not m:
        print('decisions-drift: WARN no as-of tag on page - cannot judge staleness')
        return 0
    # Page as-of is Stockholm wall time. Winter=CET(+1); in summer this
    # over-estimates as_of_utc by 1 h (slightly stricter threshold), fine.
    as_of_utc = datetime.strptime(m.group(1), '%Y-%m-%d %H:%M').replace(
        tzinfo=timezone(timedelta(hours=1)))
    state_mtime = datetime.fromtimestamp(STATE.stat().st_mtime, tz=timezone.utc)
    delta_h = (state_mtime - as_of_utc).total_seconds() / 3600.0
    n_cards = len(re.findall(r'class="card"', html))
    if delta_h > THRESHOLD_H:
        print('decisions-drift: WARN STALE page as-of %s CET, state.json '
              'modified %.1f h later (%d cards on page)'
              % (m.group(1), delta_h, n_cards))
    else:
        print('decisions-drift: ok page as-of %s CET, state %.1f h newer '
              '(threshold %.0f h, %d cards)'
              % (m.group(1), delta_h, THRESHOLD_H, n_cards))
    return 0


if __name__ == '__main__':
    sys.exit(main())