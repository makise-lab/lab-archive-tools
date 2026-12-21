#!/usr/bin/env python3
"""citation-extract.py — digest citation-format drift monitor (stdlib, read-only).

Project: citation-format-hardening (backlog #26, from coverage-gap-forensics step 2).

The daily digest job's source-list format DRIFTS across runs: '[n] URL' (most
runs), 'N. URL' (2026-12-15 12:00 run), and inline body citations (2026-12-19
run). A naive ^\\[\\d+\\] parser silently under-joins; whole-file extraction +
boilerplate filter is the robust method (see proposals/coverage-inclusion-lag-
2026-12-21.md, "Parser hazard found").

Modes:
  --catalog  Per-transcript format-variant census + naive-parser loss count.
             Makes drift OBSERVABLE instead of silently breaking joins.
  --join     Reproduce the memo's URL-join: for each incidents.jsonl record,
             earliest digest run citing any of its source URLs. Prints pinned
             count + lag distribution; self-checks against memo headline
             (n=76, median 1d) and exits nonzero on mismatch.

Default (no args): both modes. Exit 0 = healthy, 1 = drift alarm or join
mismatch. Never writes anything.
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import median

HOME = Path.home()
TRANSCRIPTS = HOME / '.hermes' / 'cron' / 'output' / 'f4e3df0aaee7'
DATASET = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'

URL_RE = re.compile(r'https?://[^\s)\]>"\']+')
BRACKET_RE = re.compile(r'^\s*\[\d+\]')
NUMBERED_RE = re.compile(r'^\s*\d+\.\s*https?://')
MDLINK_RE = re.compile(r'^\s*\[[^\]]+\]\(\s*https?://')
BULLET_RE = re.compile(r'^\s*[-*+]\s+')
LABEL_RE = re.compile(r'^\s*[A-Za-z][\w .-]{0,24}:\s+')
BOILERPLATE_MIN_FILES = 4

# Drift forms a naive ^\[\d+\] parser misses that are DOCUMENTED (so they do
# not re-alarm every build). 'numbered' = the 2026-12-15 12:00 digest run,
# catalogued in proposals/coverage-inclusion-lag-2026-12-21.md. Any NEW
# loss-bearing form must be added here only after it is understood.
ACKNOWLEDGED_DRIFT = {'numbered'}

# Memo headline (coverage-inclusion-lag-2026-12-21.md) - join self-check.
MEMO_PINNED = 76
MEMO_MEDIAN_DAYS = 1


def norm_url(u):
    """Same normalization as inclusion-lag.py: transcripts cite WITHOUT the
    trailing slash the dataset carries."""
    return u.rstrip('.,;:').rstrip('/')


def parse_date(s):
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None


def transcript_files():
    out = []
    if not TRANSCRIPTS.is_dir():
        return out
    for p in sorted(TRANSCRIPTS.glob('*.md')):
        m = re.match(r'(\d{4}-\d{2}-\d{2})_', p.name)
        if m:
            d = parse_date(m.group(1))
            if d:
                out.append((p, d))
    return out


def classify_line(line):
    if BRACKET_RE.match(line):
        return 'bracket'
    if NUMBERED_RE.match(line):
        return 'numbered'
    if MDLINK_RE.match(line):
        return 'md-link'
    if BULLET_RE.match(line):
        return 'bullet'
    if LABEL_RE.match(line):
        return 'label'
    return None


def catalog(files):
    """Per-file variant census + naive-parser loss. Returns (rows, url_file_count)."""
    url_file_count = Counter()
    per_file = {}
    for p, d in files:
        text = p.read_text(errors='replace')
        variants = Counter()
        for line in text.splitlines():
            v = classify_line(line)
            urls_on_line = URL_RE.findall(line)
            if not urls_on_line:
                continue
            if v:
                variants[v] += 1
            else:
                variants['inline-or-prose'] += 1
        all_urls = {norm_url(u) for u in URL_RE.findall(text)}
        per_file[p] = (d, variants, all_urls)
        for u in all_urls:
            url_file_count[u] += 1
    boilerplate = {u for u, c in url_file_count.items() if c >= BOILERPLATE_MIN_FILES}

    rows = []
    for p, (d, variants, all_urls) in per_file.items():
        real = all_urls - boilerplate
        # naive loss: URLs on lines a ^\[\d+\]-only parser would never see
        text = p.read_text(errors='replace')
        bracket_urls = set()
        lost_forms = Counter()
        for line in text.splitlines():
            if BRACKET_RE.match(line):
                for u in URL_RE.findall(line):
                    bracket_urls.add(norm_url(u))
            else:
                urls_here = URL_RE.findall(line)
                if urls_here and ({norm_url(u) for u in urls_here} & real):
                    lost_forms[classify_line(line) or 'inline-or-prose'] += 1
        naive_real = (bracket_urls & real)
        rows.append({
            'file': p.name, 'date': str(d),
            'variants': dict(variants),
            'urls_total': len(all_urls), 'urls_real': len(real),
            'boilerplate': len(all_urls & boilerplate),
            'naive_bracket_urls': len(naive_real),
            'naive_loss': len(real - naive_real),
            'lost_forms': dict(lost_forms),
        })
    return rows, boilerplate


def join(files, boilerplate):
    """Memo method: record -> earliest digest run citing any source URL."""
    recs = []
    with open(DATASET) as f:
        for i, line in enumerate(f):
            line = line.strip()
            if line:
                try:
                    recs.append((i, json.loads(line)))
                except json.JSONDecodeError:
                    pass

    file_urls = {}
    for p, d in files:
        text = p.read_text(errors='replace')
        file_urls[p] = (d, {norm_url(u) for u in URL_RE.findall(text)} - boilerplate)
    ordered = sorted(file_urls.items(), key=lambda kv: kv[1][0])

    lags = []
    pinned = 0
    for idx, r in recs:
        d = parse_date(r.get('date'))
        srcs = {norm_url(s) for s in r.get('sources', []) if s}
        if d is None or not srcs:
            continue
        for p, (fd, us) in ordered:
            if srcs & us:
                pinned += 1
                lags.append((fd - d).days)
                break
    return pinned, lags, len(recs)


def main():
    args = set(sys.argv[1:])
    do_catalog = not args or '--catalog' in args
    do_join = not args or '--join' in args
    files = transcript_files()
    if not files:
        print('citation-extract: no transcripts found under', TRANSCRIPTS)
        return 1
    rc = 0

    if do_catalog:
        rows, boilerplate = catalog(files)
        print('== citation-format catalog (%d transcripts) ==' % len(rows))
        variants_seen = Counter()
        for r in rows:
            variants_seen.update(r['variants'])
            print('%s %s variants=%s real=%d boiler=%d naive_loss=%d' % (
                r['date'], r['file'], r['variants'], r['urls_real'],
                r['boilerplate'], r['naive_loss']))
        print('variant census:', dict(variants_seen))
        known = {'bracket', 'numbered', 'inline-or-prose',
                 'md-link', 'bullet', 'label'}
        new = set(variants_seen) - known
        if new:
            print('DRIFT ALARM: unrecognized citation form(s):', sorted(new))
            rc = 1
        # Enforceable drift alarm: naive-parser loss in any form NOT in
        # ACKNOWLEDGED_DRIFT. The 12-15 numbered run is documented, so it
        # passes; any NEW loss-bearing form escalates instead of being
        # absorbed (interfaces-without-enforcement pattern).
        unack = Counter()
        for r in rows:
            for f, n in r['lost_forms'].items():
                if f not in ACKNOWLEDGED_DRIFT:
                    unack[f] += n
        if unack:
            print('DRIFT ALARM: naive-parser loss in unacknowledged form(s):',
                  dict(unack))
            rc = 1
        total_loss = sum(r['naive_loss'] for r in rows)
        print('naive ^[\\d+] parser would miss %d real URLs across corpus' % total_loss)

    if do_join:
        _, boilerplate = (catalog(files) if do_catalog else (None, None))
        if boilerplate is None:
            _, boilerplate = catalog(files)
        pinned, lags, n = join(files, boilerplate)
        med = median(lags) if lags else None
        dist = Counter(lags)
        print('== URL join (memo method) ==')
        print('records=%d pinned=%d lag_dist=%s median=%s' % (n, pinned, dict(sorted(dist.items())), med))
        if pinned != MEMO_PINNED or med != MEMO_MEDIAN_DAYS:
            print('JOIN MISMATCH vs memo headline (n=%d median=%s d): corpus changed or '
                  'method drift - re-baseline memo' % (MEMO_PINNED, MEMO_MEDIAN_DAYS))
            rc = 1
        else:
            print('self-check PASS: reproduces memo headline (n=%d, median %dd)' % (pinned, med))
    return rc


if __name__ == '__main__':
    sys.exit(main())