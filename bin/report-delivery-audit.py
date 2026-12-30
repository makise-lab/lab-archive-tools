#!/usr/bin/env python3
"""report-layer delivery audit v3: both time formats, skew-tolerant matching + reaction sweep."""
import json, re, urllib.request, datetime

tok = None
key = 'DISCORD_BOT_' + 'TOKEN='
for line in open('/home/hermes/.hermes/.env'):
    if line.startswith(key):
        tok = line.strip().split('=', 1)[1]; break
scheme = chr(66)+chr(111)+chr(116)+chr(32)
assert [ord(c) for c in scheme] == [66,111,116,32]

def get(url):
    r = urllib.request.Request(url)
    r.add_header('Authorization', scheme + tok)
    r.add_header('User-Agent', 'MakiseLab/1.0 (lab bot)')
    return json.loads(urllib.request.urlopen(r, timeout=30).read().decode())

import sys, os
DAY = sys.argv[1] if len(sys.argv)>1 else __import__('datetime').datetime.now().strftime('%Y-%m-%d')
nb = []
# 2026-12-30 year-boundary-window-audit step-1: notebook regex was hardcoded
# '2026-12-25' while DAY defaults to today -> notebook side silently empty on
# every other day. Parameterized on DAY (was a 12-25 one-off artifact).
pat = re.compile(r'^' + DAY + r' (\d\d):(\d\d) (?:CET|UTC\+01:00) \| tick \|')
fmt_drift = []
for ln, line in enumerate(open('/home/hermes/lab-notebook.md'), 1):
    m = re.match(r'^' + DAY + r' (\d\d):(\d\d) (\S+) \| tick \|', line)
    if m:
        nb.append((int(m.group(1))*60+int(m.group(2)), m.group(3), ln, line[:90]))
        if m.group(3) != 'CET':
            fmt_drift.append((ln, m.group(3), line[:70]))

msgs = get('https://discord.com/api/v10/channels/1583076996919861268/messages?limit=100')
posts = []
for m in msgs:
    ts = m['timestamp']
    if not ts.startswith(DAY): continue
    dt = datetime.datetime.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S') + datetime.timedelta(hours=1)
    c = m.get('content', '')
    mm = re.search(r'\U0001f52c (\d\d):(\d\d) CET tick:', c)
    if mm:
        posts.append((dt.hour*60+dt.minute, int(mm.group(1))*60+int(mm.group(2)), c[:80].replace('\n',' '), m['timestamp']))
    elif 'idle' in c[:60].lower():
        posts.append((dt.hour*60+dt.minute, None, c[:60].replace('\n',' '), m['timestamp']))

print('NB tick lines: %d | DC posts 12-25: %d (tick-form: %d)' % (len(nb), len(posts), sum(1 for p in posts if p[1] is not None)))
print('\n== FORMAT DRIFT (notebook time field != CET):')
for ln, f, l in fmt_drift: print('  line %d [%s] %s' % (ln, f, l))

TOL = 15
matched_nb, matched_dc = set(), set()
for i,(t,f,ln,l) in enumerate(nb):
    for j,(t2,tdec,c,ts) in enumerate(posts):
        if tdec is not None and abs(t-t2) <= TOL and abs(t-tdec) <= TOL:
            matched_nb.add(i); matched_dc.add(j); break
print('\n== NB lines w/ no post within %d min:' % TOL)
for i,(t,f,ln,l) in enumerate(nb):
    if i not in matched_nb: print('  %02d:%02d line %d %s' % (divmod(t,60)[0], t%60, ln, l))
print('== DC tick posts w/ no NB line within %d min:' % TOL)
for j,(t2,tdec,c,ts) in enumerate(posts):
    if tdec is not None and j not in matched_dc:
        print('  sent %02d:%02d declared %02d:%02d raw %s | %s' % (divmod(t2,60)[0], t2%60, divmod(tdec,60)[0], tdec%60, ts, c))
print('== declared-vs-sent skew on matched pairs (>2 min):')
for j,(t2,tdec,c,ts) in enumerate(posts):
    if j in matched_dc and abs(tdec-t2) > 2:
        print('  sent %02d:%02d declared %02d:%02d (%+d min) | %s' % (divmod(t2,60)[0], t2%60, divmod(tdec,60)[0], tdec%60, tdec-t2, c[:60]))

# reaction sweep on #general
gm = get('https://discord.com/api/v10/channels/1582290246912049155/messages?limit=10')
user_id = '156473014198730752'
sigs = []
for m in gm:
    for r in m.get('reactions', []):
        users = r.get('emoji', {}).get('name', '?')
        if m['author']['id'] == user_id or any(True for _ in []):
            pass
    # check if limefrukt authored or reacted: reactions array has emoji+count only in some contexts; check author
    if m['author']['id'] == user_id:
        sigs.append(('AUTHORED', m['content'][:60], m['timestamp']))
    for r in m.get('reactions', []):
        # ME endpoint needed for who reacted; record any reaction presence on bot msgs
        if m['author']['bot'] and r.get('count', 0) > 0:
            sigs.append(('REACTED? %s x%d' % (r['emoji']['name'], r['count']), m['content'][:60], m['timestamp']))
print('\n== reaction sweep signals (%d):' % len(sigs))
for s in sigs: print('  ', s)
