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
  --r2             secondary paraphrase channel (added 2026-12-24 09:2x,
                 dedup-paraphrase-recall step 4): pairs that FAIL the
                 containment gate but satisfy the R2 rule
                   cont>=0.75 OR (cont>=0.60 AND diff>=0.40)
                        OR (diff>=0.50 AND cont>=0.35)
                 (diff = difflib SequenceRatio on normalized titles) are
                 emitted as CHECK-TITLE-PARAPHRASE advisory lines with
                 both scores. Containment stays PRIMARY: R2 never removes
                 or downgrades a primary advisory, it only adds. In
                 --check-title mode --r2 additionally scans for any R2
                 match when the containment best is below threshold.
                 Benchmarked on the 20-pair labeled set (bin/
                 dedup-benchmark.py): fixes the Ivanti {104,118}
                 paraphrase miss, kills the KEV-boilerplate {16,116} FP,
                 drops only the user-judgment Akira edge (8,106).

  --cve            CVE-overlap channel (added 2026-12-25 04:1x CET,
                 dup-rescan-120 residual): pairs sharing >=1 cve_id AND
                 dates within 2 days AND containment >= 0.3 are emitted
                 as CVE-OVERLAP advisories. Catches the CROSS-DATE
                 CVE-ANCHORED PARAPHRASE class ({92,102} Apple
                 MobileBackup, containment 0.36 - below both primary
                 and R2 gates; found only by an ad-hoc CVE scan on
                 2026-12-25 03:4x). Additive like R2: never removes or
                 downgrades primary advisories. In --check-title mode
                 --cve extracts CVE ids from the candidate title (regex)
                 and reports corpus records sharing any of them (date
                 window not applicable pre-append; noted in output).
Exit codes (advisory gate semantics, same class as notebook-lint/vocab-drift):
  0 = clean (no advisory clusters)
  1 = advisory clusters found (WARN, never fails a build)
  2 = error (missing file, bad args)

Stdlib only. Read-only. Append-only data never modified.
"""
import json
import re
import sys
from datetime import date
from difflib import SequenceMatcher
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


def norm_title(title):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', title.lower())).strip()


def diff_ratio(ta, tb):
    """difflib SequenceRatio on normalized titles (character-level
    paraphrase signal; convention pinned in bin/dedup-benchmark.py)."""
    return SequenceMatcher(None, norm_title(ta), norm_title(tb)).ratio()


def parse_date(s):
    """ISO date -> date object; None on missing/garbage (never raises)."""
    if not s or not isinstance(s, str):
        return None
    try:
        y, m, d = s.strip()[:10].split('-')
        return date(int(y), int(m), int(d))
    except (ValueError, TypeError):
        return None


def shared_cves(a, b):
    """Intersection of cve_ids lists; tolerant of missing/garbage fields."""
    ca, cb = a.get('cve_ids') or [], b.get('cve_ids') or []
    if not isinstance(ca, list) or not isinstance(cb, list):
        return set()
    return {c for c in ca if isinstance(c, str)} & \
           {c for c in cb if isinstance(c, str)}


def r2(cont, diff):
    """R2 combined rule (dedup-paraphrase-recall step 2, 2026-12-24):
    flag iff cont>=0.75 OR (cont>=0.60 AND diff>=0.40) OR (diff>=0.50
    AND cont>=0.35). Benchmark: fixes Ivanti {104,118} miss, kills KEV
    boilerplate {16,116} FP, drops only user-judgment Akira edge."""
    return cont >= 0.75 or (cont >= 0.60 and diff >= 0.40) \
        or (diff >= 0.50 and cont >= 0.35)


def main():
    args = sys.argv[1:]
    threshold = 0.6
    since = None
    metric = containment
    metric_name = 'containment'
    check_title = None
    r2_mode = False
    cve_mode = False
    i = 0
    while i < len(args):
        if args[i] == '--threshold' and i + 1 < len(args):
            threshold = float(args[i + 1]); i += 2
        elif args[i] == '--check-title' and i + 1 < len(args):
            check_title = args[i + 1]; i += 2
        elif args[i] == '--since' and i + 1 < len(args):
            since = int(args[i + 1]); i += 2
        elif args[i] == '--r2':
            r2_mode = True; i += 1
        elif args[i] == '--cve':
            cve_mode = True; i += 1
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
        # --r2 secondary scan (opt-in; default behavior unchanged):
        # containment best is below threshold, but an R2 paraphrase match
        # may exist. R2 can only fire at cont >= 0.35 (all three clauses
        # require it), so skip difflib below that.
        fired = False
        if r2_mode:
            r2hits = []
            for idx, ts in enumerate(tsets):
                c = metric(ct, ts)
                if c < 0.35:
                    continue
                d = diff_ratio(check_title, recs[idx].get('title', ''))
                if r2(c, d):
                    r2hits.append((idx, c, d))
            if r2hits:
                r2hits.sort(key=lambda h: -h[2])
                print('dedup-probe: CHECK-TITLE-PARAPHRASE %d R2 match(es) '
                      'below containment threshold %.2f [R2 secondary]'
                      % (len(r2hits), threshold))
                for idx, c, d in r2hits[:5]:
                    print('    rec %d cont=%.2f diff=%.2f' % (idx, c, d))
                    print('    cand: %s' % check_title[:90])
                    print('    rec%d: %s' % (idx,
                                             recs[idx].get('title',
                                                           '?')[:90]))
                fired = True
        # --cve channel (opt-in): CVE ids extracted from the candidate
        # title matched against corpus cve_ids. Date window is NOT
        # applicable pre-append (the candidate's date is unknown here);
        # output says so. Additive: cannot downgrade a primary hit.
        if cve_mode:
            cand_cves = set(re.findall(r'CVE-\d{4}-\d+', check_title))
            if cand_cves:
                cvehits = []
                for idx, rec in enumerate(recs):
                    shared = cand_cves & {c for c in (rec.get('cve_ids') or [])
                                          if isinstance(c, str)}
                    if shared:
                        cvehits.append((idx, sorted(shared),
                                        metric(ct, tsets[idx])))
                if cvehits:
                    cvehits.sort(key=lambda h: -h[2])
                    print('dedup-probe: CHECK-TITLE-CVE %d corpus record(s) '
                          'share CVE id(s) with candidate [no date window '
                          'pre-append]' % len(cvehits))
                    for idx, shared, c in cvehits[:5]:
                        print('    rec %d shares %s cont=%.2f'
                              % (idx, ','.join(shared), c))
                        print('    rec%d: %s' % (idx,
                                                 recs[idx].get('title',
                                                               '?')[:90]))
                    fired = True
        if fired:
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

    # --r2 secondary channel (opt-in): pairs BELOW the containment
    # threshold that satisfy R2. Given the R2 clauses, a sub-threshold
    # pair can only fire via (diff >= 0.50 AND cont >= 0.35), so the
    # scan window is 0.35 <= cont < threshold. These are reported as
    # CHECK-TITLE-PARAPHRASE advisories; containment clusters above are
    # never removed or downgraded (primary stays primary).
    r2_pairs = []
    if r2_mode:
        for i in range(n):
            for j in range(i + 1, n):
                c = metric(tsets[i], tsets[j])
                if c >= threshold or c < 0.35:
                    continue
                d = diff_ratio(recs[i].get('title', ''),
                               recs[j].get('title', ''))
                if r2(c, d):
                    r2_pairs.append((i, j, c, d))

    # --cve channel (opt-in): pairs sharing >=1 cve_id AND dates within
    # 2 days AND containment >= 0.3 (rule pinned in
    # proposals/dup-rescan-120-2026-12-25.md). Catches the CROSS-DATE
    # CVE-ANCHORED PARAPHRASE class that token methods miss. Pairs
    # already above the containment threshold are marked primary-covered
    # (additive channel: never removes or downgrades a primary advisory).
    cve_pairs = []
    if cve_mode:
        cve_min_cont = 0.3
        cve_date_window = 2
        dates = [parse_date(r.get('date')) for r in recs]
        for i in range(n):
            for j in range(i + 1, n):
                shared = shared_cves(recs[i], recs[j])
                if not shared:
                    continue
                di, dj = dates[i], dates[j]
                if di is not None and dj is not None:
                    if abs((di - dj).days) > cve_date_window:
                        continue
                c = metric(tsets[i], tsets[j])
                if c < cve_min_cont:
                    continue
                cve_pairs.append((i, j, c, sorted(shared),
                                  c >= threshold))

    def in_scope_idx(idx):
        return since is None or idx >= n - since

    clusters = {}
    for i, j, s in pairs:
        clusters.setdefault(find(i), []).append((i, j, s))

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

    r2_shown = 0
    for i, j, c, d in r2_pairs:
        if not (in_scope_idx(i) or in_scope_idx(j)):
            continue
        r2_shown += 1
        print('dedup-probe: CHECK-TITLE-PARAPHRASE {%d,%d} cont=%.2f '
              'diff=%.2f [R2 secondary, below containment %.2f]'
              % (i, j, c, d, threshold))
        print('    %s' % recs[i].get('title', '?')[:60])
        print('    %s' % recs[j].get('title', '?')[:60])

    cve_shown = 0
    for i, j, c, shared, primary_covered in cve_pairs:
        if not (in_scope_idx(i) or in_scope_idx(j)):
            continue
        cve_shown += 1
        tag = 'primary-covered' if primary_covered else 'below both gates'
        print('dedup-probe: CVE-OVERLAP {%d,%d} shares %s cont=%.2f '
              '[%s]' % (i, j, ','.join(shared), c, tag))
        print('    %s' % recs[i].get('title', '?')[:60])
        print('    %s' % recs[j].get('title', '?')[:60])

    if not shown and not r2_shown and not cve_shown:
        print('dedup-probe: CLEAN %d recs, 0 advisory pairs '
              '(threshold %.2f)' % (n, threshold))
        return 0
    scope = ('last %d recs' % since) if since is not None else 'full corpus'
    print('dedup-probe: %d recs, %d advisory cluster(s) + %d R2 '
          'paraphrase + %d CVE-overlap advisory(ies) over %s '
          '[metric=%s threshold=%.2f], merge arithmetic would drop %d'
          % (n, shown, r2_shown, cve_shown, scope, metric_name, threshold,
             drops))
    return 1


if __name__ == '__main__':
    sys.exit(main())