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
    'sector-countries-schema-drift (legacy unlabeled thread)': 'Sector type',  # added 2026-12-22 09:5x: state-lint repair of bare-string thread 7; same card 1
    'CLOSED-CANDIDATE': 'Sector type',   # string entry, covered by card 1
    'actor-normalization-decision': 'Actor name',
    'sector-vocabulary-decision': 'Sector vocabulary',
    'xz-backdoor-incident-scope': 'Historic incidents',
    'cron-delivery-architecture': 'Cron delivery',
    'kev-flag-proposal-decision': 'KEV flag',
    'dup-pair-merge-decision': 'Duplicate-pair',
    'stable-record-ids-decision': 'Stable record ids',
    'category-scope-decision': 'Archive category scope',
    'entsoe-fingrid-api-keys': 'Wind-share data sources',  # added 2026-12-22: card 10
    'subsea-cable-representation-decision': 'Subsea-cable cluster',  # added 2026-12-23: card 11
    # added 2026-12-24 (decisions-page-refresh, backlog #41): cards 12-15
    'corpus-enrichment-approval': 'Corpus enrichment',
    'enrichment-batch-approval': 'Enrichment batch',
    # FIX 2026-12-24 12:3x: lookup key is the thread TOPIC, not question text -
    # the question-prefix key below can never match (key.startswith(k) backwards).
    'wind-p1-ops-confirm': 'Wind P1 operationalization',
    'USER DECISION (wind-p1-ops-confirm': 'Wind P1 operationalization',  # prefix (legacy, dead)
    'wind-p2p3-fd-vs-level': 'Wind P2/P3',  # via id fallback (topic=None)
    # added 2026-12-25 13:2x: alarm-ledger 12:00 UTC build first genuine
    # coverage alarm - orphan-state-cleanup thread (seeded 12:46) had no card
    'orphan-state-cleanup-decision': 'Orphan-state-file cleanup',  # card 16
}

# Prefix-match support: a string open_thread whose full text is too long to
# key verbatim (e.g. 'USER DECISION (wind-p1-ops-confirm, veto window ...)'
# matches the key above by startswith). Added 2026-12-24.
def _coverage_lookup(key, titles):
    frag = COVERAGE.get(key)
    if frag is not None:
        return frag
    for k, v in COVERAGE.items():
        if key.startswith(k):
            return v
    return None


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
            topic = t.get('topic') or t.get('id') or '?'  # id fallback 2026-12-24
            if 'resolved_at' in t or str(topic).startswith('RESOLVED'):
                continue
            key = topic
        else:
            topic = str(t)
            if topic.startswith('RESOLVED'):
                continue
            key = 'CLOSED-CANDIDATE' if topic.startswith('CLOSED-CANDIDATE') else topic
        open_threads.append(topic)
        frag = _coverage_lookup(key, titles)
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
    # FP fix 2026-12-22 (gate-fp-audit): the staleness reference was
    # state.json MTIME, which advances on every autonomy tick - including
    # idle ticks that only rewrite last_tick. The gate therefore FPs
    # STALE whenever the page is not rebuilt every 6 h regardless of
    # whether open_threads content changed (live instance: 13.2 h FP on
    # 2026-12-22). Reference signal is now the CONTENT HASH of
    # open_threads: changed_at = first gate observation of a new hash
    # (upper-bounded by the gate interval). WARN only when the content
    # changed more than THRESHOLD_H after the page was built. Residual
    # FP class (documented in proposals/gate-fp-audit-2026-12-22.md):
    # a change + page rebuild inside one gate interval records
    # changed_at after as_of, but the delta stays < threshold and the
    # alarm does not fire; a true stale then still alarms once the
    # delta crosses THRESHOLD_H.
    import hashlib
    cache_path = HOME / 'lab-archive' / 'state' / 'gate-decisions-hash.json'
    # Hash UNRESOLVED threads only - the page renders pending decisions;
    # annotation edits to resolved threads (e.g. RESOLVED-VERIFIED notes)
    # do not require a page rebuild and must not trip staleness.
    unresolved = []
    for t in (state.get('open_threads') or []):
        if isinstance(t, dict):
            if 'resolved_at' in t or str(t.get('topic') or t.get('id') or '').startswith('RESOLVED'):
                continue
            unresolved.append([t.get('topic') or t.get('id') or '?', t.get('question', '')])
        else:
            s = str(t)
            if s.startswith('RESOLVED'):
                continue
            unresolved.append([s, ''])
    cur_hash = hashlib.sha256(json.dumps(
        unresolved, sort_keys=True, ensure_ascii=False
    ).encode('utf-8')).hexdigest()[:32]
    now_utc = datetime.now(timezone.utc)
    cached = None
    if cache_path.is_file():
        try:
            cached = json.loads(cache_path.read_text())
        except ValueError:
            cached = None
    had_cache = cached is not None
    if not had_cache or cached.get('hash') != cur_hash:
        cached = {'hash': cur_hash, 'unresolved_n': len(unresolved),
                  'changed_at': now_utc.strftime('%Y-%m-%dT%H:%M:%SZ')}
        _ctmp = cache_path.with_suffix('.json.tmp')
        _ctmp.write_text(json.dumps(cached) + '\n')
        _ctmp.replace(cache_path)  # atomic write (tick-telemetry convention)
        changed_note = 'baseline' if not had_cache else 'observed'
    else:
        changed_note = 'cached'
    changed_at = datetime.strptime(cached['changed_at'],
                                   '%Y-%m-%dT%H:%M:%SZ').replace(
                                       tzinfo=timezone.utc)
    delta_h = (changed_at - as_of_utc).total_seconds() / 3600.0
    n_cards = len(re.findall(r'class="card"', html))
    if delta_h > THRESHOLD_H:
        print('decisions-drift: WARN STALE page as-of %s CET, open_threads '
              'content changed %.1f h later (%s hash, %d cards on page)'
              % (m.group(1), delta_h, changed_note, n_cards))
    else:
        print('decisions-drift: ok page as-of %s CET, open_threads content '
              '%.1f h newer (%s hash; threshold %.0f h, %d cards; mtime '
              'churn tolerated)'
              % (m.group(1), delta_h, changed_note, THRESHOLD_H, n_cards))
    return 0


if __name__ == '__main__':
    sys.exit(main())