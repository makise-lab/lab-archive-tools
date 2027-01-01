#!/usr/bin/env python3
"""user-question-watch.py — detect unanswered user questions in #general.

Origin 2027-01-01: limefrukt asked 'what is the ip to your page?' at 14:29 CET;
the question sat ~2h with only a bot ack reaction and no textual answer. The lab
posts abundantly but had no instrument watching the USER->LAB direction.

Semantics (loose-by-design, first pass):
  - scan last N messages of #general (default 50)
  - a USER message (author == USER_ID) is 'answered' if ANY message from the
    BOT (author == BOT_ID) appears at or after it in the window
  - 'unanswered' = user message older than --age-min with no bot message after
  - --before EPOCH: evaluate the window as of that epoch (historical dogfood)

Exit codes: 0 = no unanswered user messages, 1 = unanswered found, 2 = error.
Stdlib only. Token read from ~/.hermes/.env (key built by concatenation,
never printed). Auth scheme built via chr() per redaction recipe.
"""
import json, os, sys, time, urllib.request

HOME = os.path.expanduser('~')
ENV_PATH = os.path.join(HOME, '.hermes', '.env')
CHANNEL = '1582290246912049155'          # #general
USER_ID = '156473014198730752'           # limefrukt
BOT_ID = '1582288415850762242'           # makise bot
API = 'https://discord.com/api/v10'


def load_token():
    env = {}
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if '=' in line and not line.startswith('#'):
                k, v = line.split('=', 1)
                env[k] = v
    key = 'DISCORD_BOT_' + 'TOKEN'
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


def main():
    age_min = 30
    limit = 50
    before = None
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--age-min' and i + 1 < len(args):
            age_min = int(args[i + 1]); i += 2
        elif args[i] == '--limit' and i + 1 < len(args):
            limit = int(args[i + 1]); i += 2
        elif args[i] == '--before' and i + 1 < len(args):
            before = float(args[i + 1]); i += 2
        else:
            sys.stderr.write('unknown arg %r\n' % args[i]); sys.exit(2)

    tok = load_token()
    # NOTE: Discord 'before' takes a message-ID snowflake, NOT epoch millis
    # (dogfood 2027-01-01: epoch ms decoded as a 2015 snowflake -> 0 msgs).
    # Fetch a wider window and filter client-side instead.
    url = '%s/channels/%s/messages?limit=%d' % (API, CHANNEL, max(limit, 100))
    try:
        msgs = get(url, tok)
    except Exception as e:
        sys.stderr.write('fetch failed: %r\n' % e)
        sys.exit(2)

    msgs = sorted(msgs, key=lambda m: m['timestamp'])
    if before is not None:
        import calendar as _cal
        b = _cal.timegm(time.gmtime(before))
        msgs = [m for m in msgs
                if _cal.timegm(time.strptime(m['timestamp'][:19], '%Y-%m-%dT%H:%M:%S')) < b]
    msgs = msgs[-limit:]
    if before is None:
        cutoff = time.time() - age_min * 60
    else:
        cutoff = before - age_min * 60

    import calendar

    def ts(m):
        # discord timestamps carry +00:00; parse as UTC
        t = time.strptime(m['timestamp'][:19], '%Y-%m-%dT%H:%M:%S')
        return calendar.timegm(t)

    # bot message epochs for answer detection.
    # Noise filter (dogfood 2027-01-01): a '✓ Plugins updated' system line 3s
    # after the question counted as an answer. System/terminal/emoji-prefixed
    # bot lines are not answers; prose/links are.
    NOISE_PREFIXES = ('✓', '💻', '💾', '```', '🔬', '⚠')

    def is_answer(m):
        if m.get('author', {}).get('id') != BOT_ID:
            return False
        c = (m.get('content') or '').lstrip()
        return not c.startswith(NOISE_PREFIXES)

    bot_epochs = [ts(m) for m in msgs if is_answer(m)]

    unanswered = []
    for m in msgs:
        a = m.get('author', {}).get('id')
        if a != USER_ID:
            continue
        e = ts(m)
        if e > cutoff:
            continue  # too recent to judge
        if any(be >= e for be in bot_epochs):
            continue  # answered (loose: any later bot msg counts)
        unanswered.append((m['timestamp'], (m.get('content') or '')[:80]))

    if unanswered:
        print('UNANSWERED %d user message(s) in #general:' % len(unanswered))
        for t, c in unanswered:
            print('  %s | %s' % (t, c))
        sys.exit(1)
    print('OK: no unanswered user messages (window last %d msgs, age>%dm, '
          'user %s, bot answers = any later bot msg)' % (limit, age_min, USER_ID))
    sys.exit(0)


if __name__ == '__main__':
    main()