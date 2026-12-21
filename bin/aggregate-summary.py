#!/usr/bin/env python3
"""aggregate-summary.py - read-only summary of the aggregates side dataset.

Side dataset: ~/lab-archive/data/aggregates.jsonl (ci-aggregate-ingestion,
2026-12-19). SCB statistics + SvK operational aggregates live HERE, not in
incidents.jsonl - a different record class (aggregate-form CI disclosure vs
event-form news; see proposals/synthesis-aggregates-vs-events-2026-12-19.md).

This tool makes that side dataset build-visible: it prints row counts,
source coverage, period spans and freshness. Informational only - like
citation-index.py / title-anchor.py it never fails the build.

Usage:
  aggregate-summary.py          # human summary
  aggregate-summary.py --json   # machine-readable (build line consumes this)

Exit codes: 0 = ok (including empty dataset), 2 = dataset missing/unreadable.
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DATA = Path.home() / 'lab-archive' / 'data' / 'aggregates.jsonl'


def summarize():
    rows = []
    bad = 0
    if DATA.exists():
        with DATA.open() as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    bad += 1
    by_source = {}
    for r in rows:
        src = r.get('source') or '?'
        d = by_source.setdefault(src, {
            'rows': 0, 'tables': set(), 'variables': set(),
            'record_types': Counter(), 'period_min': None, 'period_max': None,
            'latest_retrieved': None,
        })
        d['rows'] += 1
        if r.get('table'):
            d['tables'].add(r['table'])
        if r.get('variable_code'):
            d['variables'].add(r['variable_code'])
        if r.get('record_type'):
            d['record_types'][r['record_type']] += 1
        ps, pe = r.get('period_start'), r.get('period_end')
        if ps:
            d['period_min'] = ps if d['period_min'] is None else min(d['period_min'], ps)
        if pe:
            d['period_max'] = pe if d['period_max'] is None else max(d['period_max'], pe)
        rt = r.get('retrieved_utc')
        if rt and (d['latest_retrieved'] is None or rt > d['latest_retrieved']):
            d['latest_retrieved'] = rt
    out = {
        'dataset': str(DATA),
        'total_rows': len(rows),
        'malformed_lines': bad,
        'sources': {},
    }
    now = datetime.now(timezone.utc)
    for src, d in sorted(by_source.items()):
        age_h = None
        if d['latest_retrieved']:
            try:
                dt = datetime.fromisoformat(d['latest_retrieved'].replace('Z', '+00:00'))
                age_h = round((now - dt).total_seconds() / 3600.0, 1)
            except ValueError:
                pass
        out['sources'][src] = {
            'rows': d['rows'],
            'tables': sorted(d['tables']),
            'n_tables': len(d['tables']),
            'n_variables': len(d['variables']),
            'record_types': dict(d['record_types']),
            'period_min': d['period_min'],
            'period_max': d['period_max'],
            'latest_retrieved': d['latest_retrieved'],
            'age_hours': age_h,
        }
    return out


def main():
    as_json = '--json' in sys.argv[1:]
    if not DATA.exists():
        print('aggregate-summary: dataset missing: %s' % DATA, file=sys.stderr)
        return 2
    s = summarize()
    if as_json:
        print(json.dumps(s, indent=1))
        return 0
    print('aggregates side dataset: %s' % s['dataset'])
    print('  rows=%d malformed=%d' % (s['total_rows'], s['malformed_lines']))
    for src, d in s['sources'].items():
        print('  %s: rows=%d tables=%d variables=%d span=%s..%s latest=%s (age %.1fh)' % (
            src, d['rows'], d['n_tables'], d['n_variables'],
            d['period_min'], d['period_max'],
            d['latest_retrieved'], d['age_hours'] if d['age_hours'] is not None else -1))
    return 0


if __name__ == '__main__':
    sys.exit(main())