#!/usr/bin/env python3
"""digest-source-join.py — reproducible digest->dataset ingestion-join (stdlib only).

Productizes the method documented in proposals/coverage-inclusion-lag-2026-12-21.md:
the digest job's source-list FORMAT DRIFTS across runs ('[n] URL', 'N. URL',
inline body citations), so a naive '^\\[\\d+\\]' parser silently misclassifies
records. The robust join is WHOLE-FILE URL EXTRACTION + BOILERPLATE FILTER.

For each incident record in incidents.jsonl, find the earliest digest run whose
transcript cites ANY of the record's source URLs = ingestion date. Records in
the pre-snapshot backup (incidents.jsonl.bak-*) are reported as bak-capped
(ingestion <= backup mtime date); records with no URL match are unjoined.

Usage:
  digest-source-join.py [--json] [--dir DIR] [--dataset FILE] [--min-files N]

Defaults: dir = ~/.hermes/cron/output/f4e3df0aaee7/ (daily digest job),
dataset = ~/.hermes/cache/threat-dataset/incidents.jsonl,
min-files = 4 (URL appearing in >= N transcripts is boilerplate; the memo
validated this threshold empirically - skill-text examples repeat across runs).

Exit 0 = join completed (regardless of pin rate). Exit 2 = bad inputs.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

URL_RE = re.compile(r'https?://[^\s\)\]\>"\'<>]+')
TRAILING = '.,;:)]>\'"'


def norm_url(u: str) -> str:
    u = u.rstrip(TRAILING)
    # strip a single trailing slash for join tolerance
    if u.endswith('/') and len(u) > 8:
        u = u[:-1]
    return u


def extract_urls(text: str):
    return {norm_url(m) for m in URL_RE.findall(text)}


def load_transcripts(d: Path):
    """Return list of (run_date, url_set) sorted by date, plus per-url file counts."""
    runs = []
    file_counts = Counter()
    per_file = {}
    for f in sorted(d.glob('*.md')):
        m = re.match(r'(\d{4})-(\d{2})-(\d{2})_', f.name)
        if not m:
            continue
        run_date = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        urls = extract_urls(f.read_text(errors='replace'))
        per_file[f.name] = urls
        for u in urls:
            file_counts[u] += 1
        runs.append((run_date, urls))
    runs.sort(key=lambda r: r[0])
    return runs, file_counts, per_file


def load_dataset(p: Path):
    recs = []
    for i, line in enumerate(p.read_text(errors='replace').splitlines()):
        line = line.strip()
        if not line:
            continue
        try:
            recs.append((i, json.loads(line)))
        except json.JSONDecodeError:
            recs.append((i, None))
    return recs


def find_bak(dataset: Path):
    """Pre-snapshot backup(s): positional records present there are bak-capped."""
    for bak in sorted(dataset.parent.glob(dataset.name + '.bak-*')):
        m = re.search(r'bak-(\d{4})(\d{2})(\d{2})', bak.name)
        if m:
            return bak, date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None, None


def median(xs):
    s = sorted(xs)
    n = len(s)
    if not n:
        return None
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def p90(xs):
    s = sorted(xs)
    if not s:
        return None
    k = max(0, min(len(s) - 1, int(round(0.9 * (len(s) - 1)))))
    return s[k]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--dir', default=os.path.expanduser('~/.hermes/cron/output/f4e3df0aaee7/'))
    ap.add_argument('--dataset', default=os.path.expanduser('~/.hermes/cache/threat-dataset/incidents.jsonl'))
    ap.add_argument('--min-files', type=int, default=4)
    a = ap.parse_args()

    d, ds = Path(a.dir), Path(a.dataset)
    if not d.is_dir() or not ds.is_file():
        print(f'ERROR: dir={d} dataset={ds} missing', file=sys.stderr)
        return 2

    runs, file_counts, _ = load_transcripts(d)
    recs = load_dataset(ds)
    bak, bak_date = find_bak(ds)
    bak_idx = set()
    if bak is not None:
        for i, line in enumerate(bak.read_text(errors='replace').splitlines()):
            if line.strip():
                bak_idx.add(i)

    pinned, unjoined, bakcapped = [], [], []
    for i, rec in recs:
        if rec is None:
            unjoined.append((i, 'PARSE-ERROR', None, None))
            continue
        srcs = {norm_url(u) for u in rec.get('sources', []) if u}
        srcs = {u for u in srcs if file_counts.get(u, 0) < a.min_files}
        first = None
        if srcs:
            for run_date, urls in runs:
                if srcs & urls:
                    first = run_date
                    break
        rdate = None
        try:
            rdate = date.fromisoformat(str(rec.get('date'))[:10])
        except (ValueError, TypeError):
            pass
        if first is not None:
            lag = (first - rdate).days if rdate else None
            pinned.append((i, first.isoformat(), lag, rdate.isoformat() if rdate else None))
        elif i in bak_idx:
            bakcapped.append((i, bak_date.isoformat() if bak_date else None))
        else:
            unjoined.append((i, 'NO-URL-MATCH', None, rdate.isoformat() if rdate else None))

    lags = [p[2] for p in pinned if p[2] is not None]
    dist = Counter(l for l in lags)
    neg = [p for p in pinned if p[2] is not None and p[2] < 0]

    result = {
        'runs': len(runs),
        'records': len(recs),
        'pinned_by_url': len(pinned),
        'bak_capped': len(bakcapped),
        'unjoined': len(unjoined),
        'boilerplate_urls_dropped': sum(1 for u, c in file_counts.items() if c >= a.min_files),
        'lag_distribution': {f'{k}d': v for k, v in sorted(dist.items())},
        'median_days': median(lags),
        'mean_days': round(sum(lags) / len(lags), 2) if lags else None,
        'p90_days': p90(lags),
        'negative_lag_records': [f'rec-{p[0]}' for p in neg],
        'pinned_detail': [f'rec-{p[0]}:{p[1]}:lag={p[2]}' for p in pinned],
        'bak_capped_detail': [f'rec-{p[0]}:<={p[1]}' for p in bakcapped],
        'unjoined_detail': [f'rec-{p[0]}:{p[1]}' for p in unjoined],
    }

    if a.json:
        print(json.dumps(result, indent=1))
        return 0

    print(f'transcript runs scanned : {result["runs"]}')
    print(f'dataset records         : {result["records"]}')
    print(f'pinned by URL join      : {result["pinned_by_url"]}')
    print(f'bak-capped (pre-snapshot): {result["bak_capped"]}')
    print(f'unjoined                : {result["unjoined"]}')
    print(f'boilerplate URLs dropped (>= {a.min_files} files): {result["boilerplate_urls_dropped"]}')
    print(f'lag distribution        : {result["lag_distribution"]}')
    print(f'median {result["median_days"]} d | mean {result["mean_days"]} d | p90 {result["p90_days"]} d')
    if neg:
        print(f'negative-lag records    : {result["negative_lag_records"]} (cited before record date - suspect join)')
    for line in result['unjoined_detail']:
        print(f'  unjoined: {line}')
    return 0


if __name__ == '__main__':
    sys.exit(main())