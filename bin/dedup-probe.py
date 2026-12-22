#!/usr/bin/env python3
"""dedup-probe.py — advisory near-duplicate probe for incidents.jsonl.

Project dedup-at-ingest (backlog #35, seeded 2026-12-22 08:3x CET tick).
Origin: dup-pair-merge addendum 2026-12-22 08:16 found a NEW duplication
class (RE-COVERAGE: cross-day digest re-reporting) and a detector gap
(pairwise Jaccard undercounts transitive clusters, e.g. KEV {47,64,82}).

Method: title-token similarity (lowercased, punctuation split, small
stopword set). DEFAULT metric = containment (|A&B| / min(|A|,|B|)) at
threshold >= 0.6 — this reproduces the dup-scan convention verified
2026-12-17 and the sim values recorded in the dup-pair-merge addendum
(2026-12-22 08:16: sim(24,83)=0.89, sim(49,68)=0.71, sim(64,82)=0.33 are
all containment values; Jaccard gives 0.67/0.38/0.15). --metric jaccard
is available for the stricter symmetric variant. Pairs >= threshold are
unioned; clusters are reported transitively (fixes the pairwise
undercount of the KEV {47,64,82} class). Indices are 0-based line
numbers of the canonical file
(~/.hermes/cache/threat-dataset/incidents.jsonl).

Modes:
  default        full-corpus scan (advisory report)
  --since N      ingestion-probe mode: only report clusters containing at
                 least one of the last N records (what a pre-append probe
                 or post-append build gate needs)
  --check-title T  pre-append mode (added 2026-12-22 08:5x, dedup-at-ingest
                 step 3): compare candidate title T against the corpus;
                 rc=1 + best-match line if containment >= threshold, else
                 rc=0 CLEAN. Advisory only — corpus never modified.

Exit codes (advisory gate semantics, same class as notebook-lint/vocab-drift):
  0 = clean (no advisory clusters)
  1 = advisory clusters found (WARN, never fails a build)
  2 = error (missing file, bad args)

Stdlib only. Read-only. Append-only data never modified.
"""
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
CANON = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'

STOP = set('a an the of on in at to for from with using uses use per '
           'its is are was were be been new after amid reports report'.split())


def tokens(title):
    toks = [t for t in re.split(r'[^a-z0-9]+', title.lower())
            if len(t) >= 3 and t not in STOP]
    return set(toks)


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def containment(a, b):
    """|A&B| / min(|A|,|B|) — the dup-scan convention (asymmetric; short
    titles are dominated by their token overlap with longer ones)."""
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def main():
    args = sys.argv[1:]
    threshold = 0.6
    since = None
    metric = containment
    metric_name = 'containment'
    check_title = None
    i = 0
    while i < len(args):
        if args[i] == '--threshold' and i + 1 < len(args):
            threshold = float(args[i + 1]); i += 2
        elif args[i] == '--check-title' and i + 1 < len(args):
            check_title = args[i + 1]; i += 2
        elif args[i] == '--since' and i + 1 < len(args):
            since = int(args[i + 1]); i += 2
        elif args[i] == '--metric' and i + 1 < len(args):
            if args[i + 1] == 'jaccard':
                metric, metric_name = jaccard, 'jaccard'
            else:
                print('dedup-probe: bad --metric: %s' % args[i + 1])
                return 2
            i += 2
        else:
            print('dedup-probe: bad args: %s' % ' '.join(args[i:]))
            return 2
    if not CANON.exists():
        print('dedup-probe: ERROR missing %s' % CANON)
        return 2

    recs = []
    for line in CANON.read_text().splitlines():
        line = line.strip()
        if line:
            recs.append(json.loads(line))
    n = len(recs)
    tsets = [tokens(r.get('title', '')) for r in recs]

    if check_title is not None:
        ct = tokens(check_title)
        best, bi = 0.0, -1
        for idx, ts in enumerate(tsets):
            s = metric(ct, ts)
            if s > best:
                best, bi = s, idx
        if best >= threshold:
            print('dedup-probe: CHECK-TITLE candidate ~ rec %d sim=%.2f '
                  '[metric=%s threshold=%.2f]' % (bi, best, metric_name,
                                                  threshold))
            print('    cand: %s' % check_title[:90])
            print('    rec%d: %s' % (bi, recs[bi].get('title', '?')[:90]))
            return 1
        print('dedup-probe: CHECK-TITLE CLEAN (best sim %.2f < %.2f '
              'over %d recs)' % (best, threshold, n))
        return 0

    # pairwise scan -> union-find (transitive clusters)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    pairs = []  # (i, j, sim) for reporting
    for i in range(n):
        for j in range(i + 1, n):
            s = metric(tsets[i], tsets[j])
            if s >= threshold:
                pairs.append((i, j, s))
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b

    clusters = {}
    for i, j, s in pairs:
        clusters.setdefault(find(i), []).append((i, j, s))
    if not clusters:
        print('dedup-probe: CLEAN %d recs, 0 advisory pairs '
              '(threshold %.2f)' % (n, threshold))
        return 0

    # membership per root (full transitive closure)
    members = {}
    for i in range(n):
        members.setdefault(find(i), []).append(i)

    def in_scope(members_idx):
        if since is None:
            return True
        return any(m >= n - since for m in members_idx)

    shown = 0
    drops = 0
    for root in sorted(clusters, key=lambda r: min(members[r])):
        mem = members[root]
        if not in_scope(mem):
            continue
        shown += 1
        drops += len(mem) - 1
        ps = ', '.join('sim(%d,%d)=%.2f' % p for p in clusters[root])
        titles = ' | '.join(recs[m].get('title', '?')[:60] for m in mem)
        tag = 'CLUSTER' if len(mem) > 2 else 'PAIR'
        print('dedup-probe: %s {%s} %s' % (tag, ','.join(map(str, mem)), ps))
        print('    %s' % titles)
    scope = ('last %d recs' % since) if since is not None else 'full corpus'
    print('dedup-probe: %d recs, %d advisory cluster(s) over %s '
          '[metric=%s threshold=%.2f], merge arithmetic would drop %d'
          % (n, shown, scope, metric_name, threshold, drops))
    return 1


if __name__ == '__main__':
    sys.exit(main())