#!/usr/bin/env python3
"""inclusion-lag.py - reproducible inclusion-lag profile of incidents.jsonl.

Promotes the manual 2026-12-21 quantification (proposals/coverage-inclusion-
lag-2026-12-21.md, coverage-gap-forensics project step 2/3) to a standing
tool. READ-ONLY; never writes. Stdlib only.

Method (deterministic replay of the memo):
  1. Extract every http(s) URL from each digest transcript under
     ~/.hermes/cron/output/f4e3df0aaee7/ (whole-file extraction - the digest
     source-list FORMAT DRIFTS across runs: '[n] URL', 'N. URL', inline body
     cites; a naive '^\\[\\d+\\]' parser silently misclassifies ~18 records).
     Boilerplate filter: URLs appearing in >=4 transcript files are dropped
     (skill-text examples only).
  2. Record ingestion date = earliest transcript date citing ANY of the
     record's `sources` URLs (trailing-slash-normalized on both sides -
     transcripts cite without the trailing slash the dataset carries;
     raw-string matching under-joins by ~11 records). Records whose TITLE
     matches a bak-snapshot record are PRE-SNAPSHOT (bak records carry
     sources=None, so title is the only join key): ingestion capped at
     the bak date, excluded from headline stats.
  3. Negative lags (source date > record date keyword-join artifacts,
     memo rec-59/62 class) are excluded and counted.

Mechanical class split of lag >= 3 (approximates the memo's judgement
classes; reported as counts, not verdicts):
  STRUCTURAL-FIRST-RUN : first covered by the inaugural digest run
  LATE-SOURCE-BOUNDED  : a cited source URL embeds a date later than the
                         record date (source availability floor)
  OPERATIONAL-GAP      : otherwise (missed/excluded by an in-window run)

P-GAP falsifiable check (registered in prediction-registry.py):
  ">=80% of records enter at lag <=2 d absent an outage" - evaluated
  against the raw URL-joined distribution; the memo's outage pricing
  (12-20 failure added ~+1d to that day's 8 recs) is reported separately.

Default mode: human-readable report. --json: compact dict for the
build-archive.py informational line (same non-fatal pattern as
kev-cadence.py / prediction-registry.py). Exit 0 always (informational).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

HOME = Path.home()
DATASET = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'
BAK = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl.bak-20261215'
BAK_DATE = date(2026, 12, 15)
# Index-order analysis (memo step 2b): idx 0-7 = first digest runs;
# idx 8-33 = the 12-15 18:02 backfill bulk (26 recs); idx 34+ = daily
# appends. Append-only dataset, so these bounds are stable.
BACKFILL_RANGE = (8, 33)
BACKFILL_INGEST = date(2026, 12, 15)
TRANSCRIPTS = HOME / '.hermes' / 'cron' / 'output' / 'f4e3df0aaee7'
URL_RE = re.compile(r'https?://[^\s)\]>"\']+')
EMBEDDED_DATE_RE = re.compile(r'(20\d{2})-(\d{2})-(\d{2})')
BOILERPLATE_MIN_FILES = 4


def norm_url(u):
    """Trailing-slash/punct normalized URL - transcripts cite WITHOUT the
    trailing slash the dataset carries; raw matching under-joins ~11 recs."""
    return u.rstrip('.,;:').rstrip('/')


def parse_date(s):
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def transcript_dates():
    """Map transcript path -> date, sorted oldest first."""
    out = []
    if not TRANSCRIPTS.is_dir():
        return out
    for p in sorted(TRANSCRIPTS.glob('*.md')):
        m = re.match(r'(\d{4}-\d{2}-\d{2})_', p.name)
        if m:
            out.append((p, parse_date(m.group(1))))
    return [(p, d) for p, d in out if d]


def extract_urls(text):
    urls = set()
    for u in URL_RE.findall(text):
        urls.add(u.rstrip('.,;:'))
    return urls


def main():
    recs = []
    with open(DATASET) as f:
        for i, line in enumerate(f):
            line = line.strip()
            if line:
                try:
                    recs.append((i, json.loads(line)))
                except json.JSONDecodeError:
                    pass

    # transcript URL index (normalized, with boilerplate filter)
    files = transcript_dates()
    file_urls = {}
    url_file_count = Counter()
    for p, d in files:
        us = {norm_url(u) for u in extract_urls(p.read_text(errors='replace'))}
        file_urls[p] = (d, us)
        for u in us:
            url_file_count[u] += 1
    boiler = {u for u, n in url_file_count.items() if n >= BOILERPLATE_MIN_FILES}

    # url -> earliest transcript date that cites it (boilerplate dropped)
    url_first = {}
    for p, (d, us) in file_urls.items():
        for u in us:
            if u in boiler:
                continue
            if u not in url_first or d < url_first[u]:
                url_first[u] = d

    # pre-snapshot membership: bak records carry sources=None, so the
    # title is the only join key (verified: bak idx 0-7 == rec idx 0-7)
    bak_titles = set()
    if BAK.exists():
        for line in BAK.read_text(errors='replace').splitlines():
            line = line.strip()
            if line:
                try:
                    t = json.loads(line).get('title')
                    if t:
                        bak_titles.add(t)
                except json.JSONDecodeError:
                    pass

    first_run = min((d for _, d in files), default=None)

    results = []
    excluded = Counter()
    for idx, r in recs:
        rd = parse_date(r.get('date'))
        if r.get('title') in bak_titles:
            excluded['pre-snapshot'] += 1
            results.append({'idx': idx, 'cls': 'PRE-SNAPSHOT', 'lag': None,
                            'ingest': BAK_DATE, 'record_date': rd})
            continue
        srcs = [norm_url(s) for s in r.get('sources', []) if s]
        if not srcs:
            excluded['no-sources'] += 1
            continue
        cited = [(u, url_first[u]) for u in srcs if u in url_first]
        if not cited:
            if BACKFILL_RANGE[0] <= idx <= BACKFILL_RANGE[1]:
                # backfill-bulk block: entered via the 12-15 backfill, not
                # any digest run (memo rec-32/33 class) - structural lag
                results.append({'idx': idx, 'cls': 'JOINED',
                                'lag': (BACKFILL_INGEST - rd).days if rd else None,
                                'ingest': BACKFILL_INGEST, 'record_date': rd,
                                'via': 'backfill-inferred'})
                continue
            excluded['keyword-only'] += 1
            results.append({'idx': idx, 'cls': 'KEYWORD-ONLY', 'lag': None,
                            'ingest': None, 'record_date': rd})
            continue
        ingest = min(d for _, d in cited)
        if rd is None:
            excluded['bad-record-date'] += 1
            continue
        lag = (ingest - rd).days
        if lag < 0:
            excluded['negative-lag'] += 1
            results.append({'idx': idx, 'cls': 'NEGATIVE-LAG', 'lag': lag,
                            'ingest': ingest, 'record_date': rd})
            continue
        results.append({'idx': idx, 'cls': 'JOINED', 'lag': lag,
                        'ingest': ingest, 'record_date': rd})

    joined = [r for r in results if r['cls'] == 'JOINED']
    lags = sorted(r['lag'] for r in joined)
    n = len(lags)

    def pct(k):
        return sum(1 for x in lags if x <= k) / n if n else 0.0

    median = lags[n // 2] if n else None
    mean = round(sum(lags) / n, 2) if n else None
    p90 = lags[int(n * 0.9)] if n else None
    dist = dict(Counter(lags))

    # mechanical class split of lag >= 3
    classes = Counter()
    for r in joined:
        if r['lag'] < 3:
            continue
        if first_run and r['ingest'] == first_run:
            classes['STRUCTURAL-FIRST-RUN'] += 1
            continue
        late = False
        rec = recs_by_idx = None
        for i2, rec2 in recs:
            if i2 == r['idx']:
                rec = rec2
                break
        for s in rec.get('sources', []):
            m = EMBEDDED_DATE_RE.search(s)
            if m:
                sd = parse_date('%s-%s-%s' % m.groups())
                if sd and r['record_date'] and sd > r['record_date']:
                    late = True
                    break
        classes['LATE-SOURCE-BOUNDED' if late else 'OPERATIONAL-GAP'] += 1

    # P-GAP falsifiable check
    p_le2 = pct(2)
    p_gap = 'PASS' if p_le2 >= 0.80 else 'FAIL'

    # outage pricing: recs ingested the day AFTER a transcript-less failed
    # run day would have entered ~1d earlier (memo: 12-20 outage, +1d to 8 recs)
    failed_run_days = set()
    for p, d in files:
        txt = p.read_text(errors='replace')
        if 'RuntimeError' in txt or 'Traceback' in txt:
            failed_run_days.add(d)
    outage_adj = sum(1 for r in joined
                     if r['ingest'] and (r['ingest'].toordinal() - 1)
                     in {d.toordinal() for d in failed_run_days})

    if '--json' in sys.argv:
        print(json.dumps({
            'n_records': len(recs),
            'n_joined': n,
            'lag_distribution': dist,
            'median_days': median,
            'mean_days': mean,
            'p90_days': p90,
            'pct_le1': round(pct(1), 3),
            'pct_le2': round(p_le2, 3),
            'p_gap': p_gap,
            'classes_lag_ge3': dict(classes),
            'excluded': dict(excluded),
            'outage_adjacent_recs': outage_adj,
            'first_digest_run': str(first_run) if first_run else None,
        }))
        return 0

    print('inclusion-lag profile (replay of coverage-inclusion-lag-2026-12-21.md)')
    print('  records: %d | url-joined: %d | excluded: %s'
          % (len(recs), n, dict(excluded)))
    if n:
        print('  lag distribution: %s' % dist)
        print('  median %sd | mean %.2fd | p90 %sd | <=1d %.0f%% | <=2d %.0f%%'
              % (median, mean, p90, pct(1) * 100, p_le2 * 100))
        print('  lag>=3 classes: %s' % dict(classes))
        print('  P-GAP (>=80%% at <=2d absent outage): %s (%.1f%%)'
              % (p_gap, p_le2 * 100))
        print('  outage-adjacent recs (ingested day after a failed run): %d'
              % outage_adj)
    return 0


if __name__ == '__main__':
    sys.exit(main())