#!/usr/bin/env python3
"""check-source-links.py — verify external source URLs in incidents.jsonl are live.

Reads site/data/incidents.jsonl, extracts every http(s) URL from the 'sources'
field, and probes each with a GET (stdlib urllib). Classifies:
  OK        2xx/3xx
  OK-G      403/405/429 on first probe, but 200 with Googlebot UA (UA-based bot
            wall — source confirmed alive; e.g. dagensjuridik.se, verified
            2026-12-16)
  BLOCKED   401/403/405/429 on both probes (likely alive, not authoritative death; 401 = auth/paywall gate, e.g. Reuters)
  MOVED?    404/410 but parent path alive — site up, page gone/moved.
            CANDIDATE only: cross-check (search index / second vantage)
            before any data edit.
  DEAD?     404/410 and parent path also fails — dead CANDIDATE, same rule.
  ALIVE-WB  404/410 candidate, but the Wayback availability API returns a
            snapshot <=2 years old (second vantage, backlog #0 2026-12-21):
            the URL was alive recently — VM-edge 404 or recent removal;
            verify manually before any data edit. archive.org errors/empty
            answers are UNKNOWN, never death: the candidate stays a candidate.
  OK-B      timeout/connection error on first probe, but 200 with a real
            browser UA (UA/site quirk — e.g. cbc.ca timed out the lab UA
            then served 200 instantly to browser UA, verified 2026-12-18)
  DEAD      connection/SSL error or timeout after BOTH uas (site unreachable)
Lesson encoded 2026-12-17 10:17 tick (rec-26 CISA false positive): a 404 from
this VM is NOT proof of death — the rec-26 URL 404s from here with every UA
yet CISA nav + search index confirm it canonical/alive. 404/410 therefore
never yields a bare DEAD; it yields a cross-check-required candidate.
Append-only tool: never modifies the dataset.
Usage: check-source-links.py [path-to-jsonl]
"""
import json, os, re, socket, ssl, sys, urllib.request
from datetime import datetime, timezone
from urllib.parse import quote, urlsplit, urlunsplit

UA = 'MakiseLab/1.0 (lab archive link checker; +https://limebox.se)'
GOOGLEBOT_UA = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
BROWSER_UA = ('Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 '
              'Firefox/133.0')
STATE_FILE = '/home/hermes/lab-archive/state/source-links-last.json'

# Diff classes: walls rotate run-to-run (2026-12-18 06:02 tick: cisco
# recovered, darkreading newly walled) - persist classification so the
# next run diffs automatically instead of requiring a manual memo compare.
CLASS = {'OK': 'alive', 'OK-G': 'alive', 'OK-B': 'alive', 'BLOCKED': 'wall',
         'MOVED?': 'cand', 'DEAD?': 'cand', 'DEAD': 'dead', 'ALIVE-WB': 'wb'}

def _get(url, ua):
    req = urllib.request.Request(url, method='GET')
    req.add_header('User-Agent', ua)
    req.add_header('Accept', 'text/html,application/xhtml+xml,*/*;q=0.8')
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=12, context=ctx) as r:
        return r.status

def _parent(url):
    """Drop the last path segment; '' or '/' path -> site root."""
    p = urlsplit(url)
    head, _, _tail = p.path.rpartition('/')
    return urlunsplit((p.scheme, p.netloc, head or '/', p.query, ''))

def _wayback(url):
    """Second vantage for 404/410 candidates (backlog #0, 2026-12-21):
    Wayback availability API. Returns (timestamp, recent_bool) or None.
    archive.org is slow/flaky from this VM - errors and empty answers are
    'unknown', never 'dead'; a candidate stays a candidate."""
    api = ('https://archive.org/wayback/available?url=' + quote(url, safe='')
           + '&timestamp=' + datetime.now(timezone.utc).strftime('%Y%m%d'))
    try:
        req = urllib.request.Request(api)
        req.add_header('User-Agent', UA)
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            d = json.load(r)
    except Exception:
        return None
    snaps = d.get('archived_snapshots') or {}
    best = snaps.get('closest') or (next(iter(snaps.values()), None) if snaps else None)
    if not best or not best.get('timestamp'):
        return None
    ts = str(best['timestamp'])
    try:
        snap = datetime.strptime(ts[:8], '%Y%m%d').replace(tzinfo=timezone.utc)
        recent = snap >= datetime.now(timezone.utc) \
            - __import__('datetime').timedelta(days=730)
    except Exception:
        recent = False
    return ts, recent

def probe(url):
    try:
        return 'OK', _get(url, UA)
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            # Not proof of death (10:17 lesson). Cheap second vantage: the
            # parent path. Parent alive -> MOVED?; parent fails -> DEAD?.
            try:
                _get(_parent(url), UA)
                return 'MOVED?', f"{e.code}+parent-alive"
            except Exception:
                return 'DEAD?', f"{e.code}+parent-fail"
        # 401 included (backlog item 2026-12-17): auth-required is a gate,
        # not death - Reuters 401s even to browser UA (15:36 note).
        # 451 added 2026-12-24 (adhoc-fleet-smoke): Unavailable For Legal
        # Reasons is a jurisdictional wall (same class as 401), not death -
        # hastingstribune.com 451s the lab UA (verified 05:3x CET).
        if e.code not in (401, 403, 405, 429, 451):
            return 'DEAD', e.code
    except Exception as e:
        # Timeout/connection error: retry with a real browser UA before
        # flagging DEAD (backlog item; cbc.ca timed out the lab UA then
        # served 200 instantly to browser UA, verified 2026-12-18).
        if isinstance(e, (TimeoutError, socket.timeout, urllib.error.URLError)):
            try:
                return 'OK-B', _get(url, BROWSER_UA)
            except Exception:
                pass
        return 'DEAD', type(e).__name__
    # UA-based bot wall? Retry once with Googlebot UA (verified pattern:
    # dagensjuridik.se 403s all non-Googlebot UAs incl. real browsers).
    try:
        return 'OK-G', _get(url, GOOGLEBOT_UA)
    except urllib.error.HTTPError as e:
        return 'BLOCKED', e.code
    except Exception:
        return 'BLOCKED', 'retry-failed'

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else \
        '/home/hermes/lab-archive/site/data/incidents.jsonl'
    urls, byrec = set(), {}
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        srcs = d.get('sources', [])
        if isinstance(srcs, str):
            srcs = [srcs]
        for s in srcs:
            found = re.findall(r'https?://\S+', str(s))
            for u in found:
                u = u.rstrip('.,;)')
                urls.add(u)
                byrec.setdefault(u, d.get('title', '?')[:40])
    results = {}
    for u in sorted(urls):
        results[u] = probe(u)
        print(f"{results[u][0]:8s} {results[u][1]!s:>6} {u}")
    # Second vantage for 404 candidates (backlog #0, 2026-12-21): a recent
    # Wayback snapshot contradicts authoritative death -> ALIVE-WB. An old
    # snapshot only annotates; unknown (error/empty) changes nothing.
    for u, (st, dt) in list(results.items()):
        if st in ('MOVED?', 'DEAD?'):
            wb = _wayback(u)
            if wb:
                ts, recent = wb
                if recent:
                    results[u] = ('ALIVE-WB', f"wayback {ts}")
                    print(f"{'ALIVE-WB':8s} {'wayback ' + ts:>6} {u}")
                else:
                    results[u] = (st, f"{dt}+wayback-old-{ts}")
    dead = [u for u, (s, _) in results.items() if s == 'DEAD']
    cand = [(u, s) for u, (s, _) in results.items() if s in ('MOVED?', 'DEAD?')]
    wbn = [u for u, s in results.items() if s == 'ALIVE-WB']
    blocked = [u for u, (s, _) in results.items() if s == 'BLOCKED']
    ok = sum(1 for s, _ in results.values() if s in ('OK', 'OK-G', 'OK-B'))
    okg = sum(1 for s, _ in results.values() if s == 'OK-G')
    okb = sum(1 for s, _ in results.values() if s == 'OK-B')
    print(f"\nSUMMARY: {len(urls)} urls | OK {ok} (of which OK-G via Googlebot: {okg}, OK-B via browser UA: {okb}) | BLOCKED {len(blocked)} | CANDIDATES {len(cand)} (MOVED?/DEAD?) | ALIVE-WB {len(wbn)} | DEAD {len(dead)}")
    for u, s in cand:
        print(f"  {s} (cross-check before any data edit): {u} (record: {byrec[u]})")
    for u in dead:
        print(f"  DEAD: {u} (record: {byrec[u]})")
    # --- persist classification + diff vs previous run (backlog item
    # 2026-12-17: walls rotate; 06:02 2026-12-18 finding needed manual compare) ---
    prev = {}
    try:
        with open(STATE_FILE, encoding='utf-8') as f:
            prev = json.load(f).get('urls', {})
    except Exception:
        pass
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    changes = []
    for u in sorted(urls):
        st, detail = results[u]
        p = prev.get(u)
        if p is None:
            changes.append(f"NEW      {u} ({st} {detail})")
        elif CLASS.get(p.get('status'), '?') != CLASS.get(st, '?'):
            changes.append(f"{p.get('status')}->{st:<7} {u} ({detail})")
    for u in sorted(prev):
        if u not in urls:
            changes.append(f"DROPPED  {u} (was {prev[u].get('status')}; no longer cited)")
    if not prev:
        print("\nDIFF: no previous run stored - baseline saved.")
    elif not changes:
        print("\nDIFF: no status changes vs previous run.")
    else:
        print(f"\nDIFF vs previous run ({len(changes)} change(s)):")
        for c in changes:
            print(f"  {c}")
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        tmp = STATE_FILE + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'run': now,
                       'urls': {u: {'status': results[u][0],
                                    'detail': str(results[u][1]),
                                    'record': byrec.get(u, '')}
                                for u in sorted(urls)}}, f, indent=1)
        os.replace(tmp, STATE_FILE)
    except Exception as e:
        print(f"WARN: state persist failed: {e}", file=sys.stderr)

if __name__ == '__main__':
    main()
