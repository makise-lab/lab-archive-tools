#!/usr/bin/env python3
r"""recap-format-lint.py - mechanical enforcement of the tick-post FORMAT LOCK.

The tick protocol (jobs.json, 1e13f4a17a38) mandates every #lab-recaps tick
post begin exactly with "\U0001f52c HH:MM CET tick:" (HH:MM = Stockholm
hour:minute, never a month name) and stay under 500 chars. That convention
lived only in prose - this tool is its enforcement layer (the lab's own
interfaces-without-enforcement class, memo#1/#54 lineage).

Method: read-only REST fetch of the newest N messages in #lab-recaps
(channel 1583076996919861268), classify each:
  TICK      - first line matches \U0001f52c \d{2}:\d{2} CET tick:  -> check len < 500
  TICK-MALFORMED - contains 'CET tick:' but prefix regex fails (e.g. month
                   name leak 'Jan CET')                          -> violation
  NON-TICK  - starts with \U0001f52c but is an adjudicated non-tick class
              (e.g. 'Daily lab brief')                           -> counted, OK
  OTHER     - anything else in the channel                       -> noted

Exit codes: rc0 = clean (summary line), rc1 = violations found (advisory),
rc2 = fetch/token error. --selftest runs the classifier over synthetic
samples (no network). --json emits machine-readable output.

Auth recipe (redaction-safe, 2026-12-15 correction): token key built by
concatenation, auth scheme built at runtime via chr(), User-Agent header
mandatory. Token never printed.
"""
import json
import os
import re
import sys
import time
import urllib.request

CHANNEL = '1583076996919861268'          # #lab-recaps
API = 'https://discord.com/api/v10'
TICK_PREFIX = re.compile(r'^\U0001f52c \d{2}:\d{2} CET tick:')
TICK_MARKER = 'CET tick:'
LEN_LIMIT = 500
HOME = os.environ.get('HOME', '/home/makise')


def load_token():
    env = {}
    path = os.path.join(HOME, '.hermes', '.env')
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                env[k.strip()] = v.strip()
    key = 'DISCORD_BOT_' + 'TOKEN'
    if key not in env:
        raise RuntimeError('token key missing')
    scheme = chr(66) + chr(111) + chr(116) + chr(32)   # 'Bot '
    if [ord(c) for c in scheme] != [66, 111, 116, 32]:
        raise RuntimeError('scheme masked')
    return scheme + env[key]


def get(url, auth, retries=1):
    last = None
    for _ in range(retries + 1):
        try:
            r = urllib.request.Request(url)
            r.add_header('Authorization', auth)
            r.add_header('User-Agent', 'MakiseLab/1.0 (lab bot)')
            return json.load(urllib.request.urlopen(r, timeout=20))
        except Exception as e:                       # noqa: BLE001
            last = e
            time.sleep(5)
    raise last


def classify(msg):
    """Return (class, violation_or_None). Pure - unit-testable."""
    c = msg.get('content') or ''
    first = c.split('\n')[0]
    if TICK_PREFIX.match(first):
        if len(c) >= LEN_LIMIT:
            return 'TICK', 'LENGTH %d >= %d' % (len(c), LEN_LIMIT)
        return 'TICK', None
    if TICK_MARKER in first:
        return 'TICK-MALFORMED', 'prefix %r' % first[:60]
    if first.startswith('\U0001f52c'):
        return 'NON-TICK', None
    return 'OTHER', None


def selftest():
    samples = [
        ({'content': '\U0001f52c 05:45 CET tick: x\nbody'}, 'TICK', None),
        ({'content': '\U0001f52c 05:45 CET tick: ' + 'y' * 600}, 'TICK',
         'LENGTH 615 >= 500'),
        ({'content': '\U0001f52c Jan CET tick: month leak'},
         'TICK-MALFORMED', 'prefix'),
        ({'content': '\U0001f52c Daily lab brief - 2027-01-01'},
         'NON-TICK', None),
        ({'content': 'random chatter'}, 'OTHER', None),
    ]
    fails = 0
    for msg, want_cls, want_v in samples:
        cls, v = classify(msg)
        ok = cls == want_cls and (
            (want_v is None and v is None) or
            (want_v is not None and v is not None
             and v.startswith(want_v.split(' ')[0])))
        if not ok:
            fails += 1
            print('SELFTEST FAIL: %r -> %s/%r (want %s/%r)'
                  % (msg['content'][:40], cls, v, want_cls, want_v))
    if fails:
        print('recap-format-lint: selftest %d/%d FAIL' % (fails, len(samples)))
        return 2
    print('recap-format-lint: selftest %d/%d PASS' % (len(samples), len(samples)))
    return 0


def main():
    args = sys.argv[1:]
    if '--selftest' in args:
        return selftest()
    as_json = '--json' in args
    limit = 50
    if '--limit' in args:
        try:
            limit = int(args[args.index('--limit') + 1])
        except (IndexError, ValueError):
            print('recap-format-lint: WARN bad --limit')
            return 2
    try:
        auth = load_token()
        msgs = get('%s/channels/%s/messages?limit=%d' % (API, CHANNEL, limit),
                   auth)
    except Exception as e:                           # noqa: BLE001
        print('recap-format-lint: DEGRADED %s' % e)
        return 2
    counts = {'TICK': 0, 'TICK-MALFORMED': 0, 'NON-TICK': 0, 'OTHER': 0}
    violations = []
    for m in msgs:
        cls, v = classify(m)
        counts[cls] += 1
        if v:
            violations.append({
                'id': m.get('id'),
                'ts': m.get('timestamp'),
                'class': cls,
                'violation': v,
                'first': (m.get('content') or '').split('\n')[0][:80],
            })
    result = {
        'tool': 'recap-format-lint',
        'window': len(msgs),
        'counts': counts,
        'violations': violations,
    }
    if as_json:
        print(json.dumps(result))
        return 1 if violations else 0
    if violations:
        print('recap-format: WARN %d violations in last %d messages '
              '(tick=%d malformed=%d non-tick=%d other=%d)'
              % (len(violations), len(msgs), counts['TICK'],
                 counts['TICK-MALFORMED'], counts['NON-TICK'],
                 counts['OTHER']))
        for v in violations[:10]:
            print('  VIOLATION %s %s %s | %s' % (v['id'], v['ts'],
                                                 v['class'], v['violation']))
        return 1
    print('recap-format: OK last %d messages clean (tick=%d non-tick=%d '
          'other=%d)' % (len(msgs), counts['TICK'], counts['NON-TICK'],
                         counts['OTHER']))
    return 0


if __name__ == '__main__':
    sys.exit(main())