#!/usr/bin/env python3
"""anchor-leak-census.py — advisory anchor-leak census for incidents.jsonl.

Project anchor-leak-lint-candidate (menu-e, seeded 2027-01-01 05:31 CET tick).
Origin: memo #71 payload-2 (37 divergent-countries CVE ids, spatial-scaffold
memo) + step-1 probe state/probes/h74-anchor-leak-probe.py, which showed the
as-specified per-CVE-id check OVER-FLAGS at 37 and the sound instrument is
PAIRWISE: same CVE AND title-sim >= gate, then classify.

Method (pairwise, gate-first per step-1 design implication):
  For every record pair sharing >=1 CVE id:
    - title-sim gate (difflib ratio, default 0.5) separates same-event pairs
      from CVE co-occurrence artifacts.
    - GATED pairs are classified:
        anchor-leak  : one side countries empty, other anchored (WARN class;
                       memo#71 per-record anchoring mechanism)
        signal       : both non-empty and divergent (true same-event conflict)
    - UNGATED non-empty-divergent pairs are counted as co-occurrence
      artifacts (digest fanout / distinct events sharing a CVE), not flagged.

Exit codes (advisory gate semantics, same class as url-delim-census):
  0 = QUIET   (no gated pairs at all)
  1 = WARN    (gated pairs found; never fails a build)
Stdlib only. Reads the canonical corpus path; --corpus overrides.
"""
import argparse
import collections
import difflib
import json
import sys

DEFAULT_CORPUS = '/home/hermes/lab-archive/site/data/incidents.jsonl'
DEFAULT_GATE = 0.5


def cvec(r):
    v = r.get('cve_ids') or []
    if isinstance(v, str):
        v = [v]
    return set(x.strip().upper() for x in v if x)


def ctry(r):
    c = r.get('countries') or []
    if isinstance(c, str):
        c = [c]
    return frozenset(c)


def title(r):
    return (r.get('title') or '').lower()


def sim(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--corpus', default=DEFAULT_CORPUS)
    ap.add_argument('--gate', type=float, default=DEFAULT_GATE,
                    help='title-similarity gate (default %.1f)' % DEFAULT_GATE)
    ap.add_argument('--quiet', action='store_true',
                    help='only print the verdict line')
    args = ap.parse_args()

    try:
        recs = [json.loads(l) for l in open(args.corpus) if l.strip()]
    except FileNotFoundError:
        print('anchor-leak: WARN corpus not found: %s' % args.corpus)
        return 2

    bycve = collections.defaultdict(list)
    for i, r in enumerate(recs):
        for c in cvec(r):
            bycve[c].append((i, r))

    # Raw per-CVE-id divergent groups (memo#71 figure, reproduced for context)
    raw_div_groups = 0
    for c, members in bycve.items():
        if len(members) < 2:
            continue
        cs = set(ctry(r) for _, r in members)
        if len(cs) > 1:
            raw_div_groups += 1

    anchor_leak = []       # gated pairs, one side empty
    signal = []            # gated pairs, both non-empty divergent
    cooccur = 0            # ungated non-empty-divergent pairs
    seen_pairs = set()
    for c, members in bycve.items():
        for a in range(len(members)):
            for b in range(a + 1, len(members)):
                (i, ri), (j, rj) = members[a], members[b]
                key = (min(i, j), max(i, j))
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                ci, cj = ctry(ri), ctry(rj)
                if ci == cj:
                    continue
                if not (ci and cj):
                    cls = 'anchor-leak'
                else:
                    cls = 'nonempty-divergent'
                s = sim(title(ri), title(rj))
                if s >= args.gate:
                    if cls == 'anchor-leak':
                        anchor_leak.append((i, j, c, round(s, 2)))
                    else:
                        signal.append((i, j, c, round(s, 2)))
                elif cls == 'nonempty-divergent':
                    cooccur += 1

    if not args.quiet:
        print('corpus n=%d gate=%.2f' % (len(recs), args.gate))
        print('raw per-CVE-id divergent groups (memo#71 figure): %d'
              % raw_div_groups)
        print('gated pairs (same CVE + title-sim >= %.2f): %d'
              % (args.gate, len(anchor_leak) + len(signal)))
        print('  anchor-leak class (empty vs anchored): %d' % len(anchor_leak))
        for i, j, c, s in anchor_leak:
            print('    rec %d vs rec %d  %s  sim=%.2f' % (i, j, c, s))
        print('  signal class (same-event non-empty divergence): %d'
              % len(signal))
        for i, j, c, s in signal:
            print('    rec %d vs rec %d  %s  sim=%.2f' % (i, j, c, s))
        print('co-occurrence artifacts (ungated non-empty divergent): %d'
              % cooccur)

    total = len(anchor_leak) + len(signal)
    if total == 0:
        print('anchor-leak: QUIET (0 gated pairs, raw-div %d, cooccur %d)'
              % (raw_div_groups, cooccur))
        return 0
    print('anchor-leak: WARN (%d gated pairs: %d anchor-leak + %d signal; '
          'raw-div %d, cooccur %d)'
          % (total, len(anchor_leak), len(signal), raw_div_groups, cooccur))
    return 1


if __name__ == '__main__':
    sys.exit(main())