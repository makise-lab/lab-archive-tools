#!/usr/bin/env python3
"""URL-delimiter-normalization probe (step-1).

Scans incidents.jsonl `sources` URLs and reports:
  N1 raw-exact dup pairs within/across records (baseline)
  N2 pairs that are distinct raw but IDENTICAL after delimiter/date-path
     normalization (/YYYY-MM-DD/ vs /YYYY/MM/DD/ vs /YYYY-MM-DD), invisible
     to string-exact matching (memo #72 finding F class)
  N3 normalization class census (trailing slash, scheme, host case, www)
stdlib only. rc0 always; prints verdict.
"""
import json, re, sys, collections

CORPUS = '/home/hermes/lab-archive/site/data/incidents.jsonl'

def norm_date_paths(u):
    # collapse /YYYY/MM/DD and /YYYY-MM-DD into canonical /YYYY-MM-DD/
    u = re.sub(r'/(\d{4})/(\d{2})/(\d{2})(/|$)', r'/\1-\2-\3\4', u)
    u = re.sub(r'/(\d{4})-(\d{2})-(\d{2})(/|$)', r'/\1-\2-\3\4', u)
    return u

def norm_full(u):
    u = u.strip().lower()
    u = re.sub(r'^https?://', '', u)
    u = re.sub(r'^www\.', '', u)
    u = u.split('?')[0].split('#')[0]
    u = norm_date_paths(u)
    u = re.sub(r'/+$', '', u)
    return u

def main():
    recs = [json.loads(l) for l in open(CORPUS) if l.strip()]
    raw = collections.defaultdict(list)   # raw url -> [(recidx,)]
    for i, r in enumerate(recs, 1):
        for u in r.get('sources', []) or []:
            raw[u].append(i)
    n_raw_dups = {u: v for u, v in raw.items() if len(v) > 1}
    groups = collections.defaultdict(set)
    for u in raw:
        groups[norm_full(u)].add(u)
    n2 = {k: sorted(v) for k, v in groups.items() if len(v) > 1}
    n3 = collections.Counter()
    for u in raw:
        if u != u.strip().lower() and u.strip().lower() in raw: n3['case'] += 1
        if u.endswith('/'): n3['trailing-slash'] += 1
        if '? ' in u or '?' in u: n3['has-query'] += 1
    print(f'records={len(recs)} urls={sum(len(r.get("sources",[]) or []) for r in recs)} distinct={len(raw)}')
    print(f'N1 raw-exact dup groups: {len(n_raw_dups)}')
    for u, v in sorted(n_raw_dups.items()): print(f'  {v} {u[:100]}')
    print(f'N2 delimiter/normalized-collision groups (distinct raw -> same norm): {len(n2)}')
    for k, v in sorted(n2.items()):
        print(f'  norm={k}')
        for u in v: print(f'    raw={u[:120]} recs={sorted(set(raw[u]))}')
    print(f'N3 classes: {dict(n3)}')
    verdict = 'FIRED' if n2 else 'QUIET'
    print(f'VERDICT: {verdict}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
