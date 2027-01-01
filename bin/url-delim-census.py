#!/usr/bin/env python3
"""url-delim-census.py — advisory URL-delimiter collision census for incidents.jsonl.

Project url-delimiter-normalization (menu-e, seeded 2027-01-01 04:48 CET tick).
Origin: memo #72 finding F (URL-separator pair class) + step-1 probe
state/probes/h73-url-normalize-probe.py. Step-2 census
(proposals/url-delimiter-census-2027-01-01.md) established: 8 binary
delimiter-collision groups (4 CISA date-delimiter + 4 trailing-slash),
ZERO interaction with the pending dup-decision queue (orthogonal axes),
DECISION = STANDALONE ADVISORY (normalization at comparison time, no
corpus data edit). This tool is the shipped instrument.

Method: compares source URLs at COMPARISON time via norm_full()
(scheme/www/case/query/fragment strip, /YYYY/MM/DD/ -> /YYYY-MM-DD/,
trailing-slash strip). Reports:
  N1 raw-exact dup groups (baseline the existing gates already see)
  N2 delimiter-collision groups (distinct raw -> same normalized source)
  N3 normalization-class counts (trailing-slash, query-bearing)
  N4 query-bearing URL list (optional canonicalization candidates)

Exit codes (advisory gate semantics, same class as dedup-probe):
  0 = QUIET (no delimiter-collision groups)
  1 = COLLISION (delimiter-collision groups found; WARN, never fails a build)
Stdlib only. Reads the canonical corpus path; --corpus overrides.
"""
import argparse
import collections
import json
import re
import sys

DEFAULT_CORPUS = '/home/hermes/lab-archive/site/data/incidents.jsonl'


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
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--corpus', default=DEFAULT_CORPUS)
    ap.add_argument('--quiet', action='store_true',
                    help='only print the verdict line')
    args = ap.parse_args()

    try:
        recs = [json.loads(l) for l in open(args.corpus) if l.strip()]
    except OSError as e:
        print('url-delim: ERROR %s' % e)
        return 2

    raw = collections.defaultdict(list)
    for i, r in enumerate(recs, 1):
        for u in r.get('sources', []) or []:
            raw[u].append(i)

    n_raw_dups = {u: v for u, v in raw.items() if len(v) > 1}
    groups = collections.defaultdict(set)
    for u in raw:
        groups[norm_full(u)].add(u)
    n2 = {k: sorted(v) for k, v in groups.items() if len(v) > 1}

    n3 = collections.Counter()
    query_urls = []
    for u in raw:
        if u.endswith('/'):
            n3['trailing-slash'] += 1
        if '?' in u:
            n3['has-query'] += 1
            query_urls.append(u)

    if not args.quiet:
        print('url-delim census: records=%d urls=%d distinct_raw=%d '
              'distinct_norm=%d' % (len(recs),
                                    sum(len(r.get('sources', []) or []) for r in recs),
                                    len(raw), len(groups)))
        print('N1 raw-exact dup groups: %d' % len(n_raw_dups))
        for u, v in sorted(n_raw_dups.items()):
            print('  %s %s' % (v, u[:100]))
        print('N2 delimiter-collision groups: %d' % len(n2))
        for k in sorted(n2):
            print('  norm=%s' % k)
            for u in n2[k]:
                print('    raw=%s recs=%s' % (u[:120], sorted(set(raw[u]))))
        print('N3 classes: %s' % dict(n3))
        print('N4 query-bearing URLs: %d' % len(query_urls))
        for u in query_urls:
            print('  %s' % u[:120])

    verdict = 'COLLISION' if n2 else 'QUIET'
    line = ('url-delim: %s n=%d coll=%d rawdups=%d tslash=%d query=%d'
            % (verdict, len(recs), len(n2), len(n_raw_dups),
               n3['trailing-slash'], n3['has-query']))
    print(line)
    return 1 if n2 else 0


if __name__ == '__main__':
    sys.exit(main())