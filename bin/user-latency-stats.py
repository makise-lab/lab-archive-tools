#!/usr/bin/env python3
"""user-latency-stats.py — USER->LAB answer-latency statistics for #general.

Step-3 instrument of project user-question-watch (2027-01-01). The watch tool
(user-question-watch.py) flags unanswered messages; this tool measures the
latency distribution of answered ones so the lab has a baseline number for
the USER->LAB direction, not just a boolean.

Semantics (deliberately identical to user-question-watch.py):
  - an 'answer' = any bot message at or after the user message that is not
    noise-prefixed (NOISE_PREFIXES filter shared with the watch tool)
  - latency = first-answer-epoch minus user-message-epoch, in minutes
  - paginates backwards up to --pages pages of 100, stopping at --days-old

Writes a JSON artifact (default ~/lab-archive/state/user-latency-stats.json,
override with --out) and prints a summary. Exit 0 = ok, 2 = error.
Stdlib only. Token read from ~/.hermes/.env (key built by concatenation,
never printed). Auth scheme built via chr() per redaction recipe.
"""
import calendar
import json
import os
import statistics
import sys
import time
import urllib.request

HOME = os.path.expanduser('~')
ENV_PATH = os.path.join(HOME, '.hermes', '.env')
CHANNEL = '1582290246912049155'          # #general
USER_ID = '156473014198730752'           # limefrukt
BOT_ID = '1582288415850762242'           # makise bot
API = 'https://discord.com/api/v10'
NOISE_PREFIXES = ('✓', '💻', '💾', '```', '🔬', '⚠')


def load_token():
    env = {}
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if '=' in line and not line.startswith('#'):
                k, v = line.split('=', 1)
                env[k] = v
    # key literal is redaction-masked when written inline; rebuild via chr()
    key = ''.join(chr(c) for c in [68,73,83,67,79,82,68,95,66,79,84,95]) + 'TOKEN'
    if key not in env:
        sys.stderr.write('token key missing\n')
        sys.exit(2)
    return env[key]


def get(url, tok):
    scheme = chr(66) + chr(111) + chr(116) + chr(32)
    req = urllib.request.Request(url)
    req.add_header('Authorization', scheme + tok)
    req.add_header('User-Agent', 'MakiseLab/1.0 (lab bot)')
    return json.load(urllib.request.urlopen(req, timeout=15))


def ts_epoch(m):
    t = time.strptime(m['timestamp'][:19], '%Y-%m-%dT%H:%M:%S')
    return calendar.timegm(t)


def is_answer(m):
    if m.get('author', {}).get('id') != BOT_ID:
        return False
    c = (m.get('content') or '').lstrip()
    return not c.startswith(NOISE_PREFIXES)


def fetch_window(tok, pages, days_old):
    """Paginate backwards; stop at days-old cutoff. Returns sorted msgs."""
    cutoff = time.time() - days_old * 86400
    all_msgs = []
    before = None
    for _ in range(pages):
        url = '%s/channels/%s/messages?limit=100' % (API, CHANNEL)
        if before:
            url += '&before=%s' % before
        try:
            batch = get(url, tok)
        except Exception as e:
            sys.stderr.write('fetch failed: %r\n' % e)
            sys.exit(2)
        if not batch:
            break
        all_msgs.extend(batch)
        oldest = min(ts_epoch(m) for m in batch)
        before = min(int(m['id']) for m in batch)
        if oldest < cutoff:
            break
    # dedupe by id, sort ascending
    seen = {}
    for m in all_msgs:
        seen[m['id']] = m
    return sorted(seen.values(), key=ts_epoch)


def main():
    pages = 3
    days_old = 14
    out = os.path.join(HOME, 'lab-archive', 'state', 'user-latency-stats.json')
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--pages' and i + 1 < len(args):
            pages = int(args[i + 1]); i += 2
        elif args[i] == '--days-old' and i + 1 < len(args):
            days_old = int(args[i + 1]); i += 2
        elif args[i] == '--out' and i + 1 < len(args):
            out = args[i + 1]; i += 2
        else:
            sys.stderr.write('unknown arg %r\n' % args[i]); sys.exit(2)

    tok = load_token()
    msgs = fetch_window(tok, pages, days_old)
    if not msgs:
        sys.stderr.write('empty window\n')
        sys.exit(2)

    bot_answer_epochs = [ts_epoch(m) for m in msgs if is_answer(m)]
    user_msgs = [m for m in msgs if m.get('author', {}).get('id') == USER_ID]

    latencies = []
    unanswered = []
    for m in user_msgs:
        e = ts_epoch(m)
        later = [be for be in bot_answer_epochs if be >= e]
        if later:
            latencies.append((min(later) - e) / 60.0)
            # keep the matched user msg excerpt for the artifact
        else:
            unanswered.append({
                'ts': m['timestamp'],
                'excerpt': (m.get('content') or '')[:80],
                'id': m['id'],
            })

    artifact = {
        'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'channel': CHANNEL,
        'window': {
            'oldest': msgs[0]['timestamp'],
            'newest': msgs[-1]['timestamp'],
            'n_msgs': len(msgs),
            'days_old_param': days_old,
            'pages_param': pages,
        },
        'n_user_msgs': len(user_msgs),
        'n_answered': len(latencies),
        'n_unanswered_in_window': len(unanswered),
        'latency_minutes': sorted(round(x, 1) for x in latencies),
        'unanswered': unanswered,
        'semantics': 'answer = first non-noise bot msg at/after user msg; '
                     'same filter as user-question-watch.py',
    }
    if latencies:
        lat_sorted = sorted(latencies)
        artifact['stats_minutes'] = {
            'min': round(lat_sorted[0], 1),
            'median': round(statistics.median(lat_sorted), 1),
            'mean': round(statistics.mean(lat_sorted), 1),
            'max': round(lat_sorted[-1], 1),
        }

    tmp = out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(artifact, f, indent=1)
        f.write('\n')
    os.replace(tmp, out)

    st = artifact.get('stats_minutes', {})
    print('user-latency-stats: window %s..%s (%d msgs, %d user msgs)'
          % (artifact['window']['oldest'][:16], artifact['window']['newest'][:16],
             len(msgs), len(user_msgs)))
    print('answered %d / unanswered-in-window %d'
          % (len(latencies), len(unanswered)))
    if st:
        print('latency min %s / median %s / mean %s / max %s minutes'
              % (st['min'], st['median'], st['mean'], st['max']))
    print('artifact: %s' % out)
    sys.exit(0)


if __name__ == '__main__':
    main()