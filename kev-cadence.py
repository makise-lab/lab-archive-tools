#!/usr/bin/env python3
"""kev-cadence.py - reproducible cadence/concentration profile of the CISA KEV catalog.

Promotes the manual 2026-12-19 scan (proposals/kev-cadence-archaeology-2026-12-19.md,
kev-cadence-archaeology project step 3) to a standing tool. READ-ONLY over the
daily-refreshed catalog cache (~/.hermes/cache/kev-watch/kev.json); never writes.

Reproduces memo findings F1-F6 deterministically:
  F1 monthly dateAdded cadence + YTD pace vs prior year
  F2 knownRansomwareCampaignUse=="Known" share by addition year
  F3 retro-additions (CVE year < dateAdded year) + batch dates (>=5 entries/day)
  F4 vendor concentration (all-time top 10 + current-year top 5); batch-
     corrected view (per-batch top vendor) so single-vendor campaigns do not
     dominate the per-entry ranking
  F5 schema drift counters: dueDate presence, forensicTriage split,
     BOD 26-04 mentions
  F6 Swedish-vendor probes (fixed lexical set)

Default mode: human-readable report.
--json: compact JSON for the build-archive.py informational line
        (same non-fatal pattern as incident-profile / note-citation-index).
"""
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

KEV = Path.home() / '.hermes' / 'cache' / 'kev-watch' / 'kev.json'

SWEDISH_PROBES = ['ericsson', 'perplexity', 'saab', 'klarna', 'spotify',
                  'tele2', 'telia', 'iorena', 'axis communications',
                  'totalmind', 'levelink']


def month_key(d):
    return d[:7]


def year_of(d):
    return d[:4]


def analyze(entries):
    now = date.today()
    this_year = str(now.year)
    last_year = str(now.year - 1)

    monthly = Counter(month_key(e['dateAdded']) for e in entries)
    by_year = Counter(year_of(e['dateAdded']) for e in entries)

    # F2 ransomware-flag share by addition year
    rw = Counter()
    for e in entries:
        if e.get('knownRansomwareCampaignUse') == 'Known':
            rw[year_of(e['dateAdded'])] += 1
    rw_share = {y: rw[y] / by_year[y] for y in by_year if by_year[y]}

    # F3 retro-additions + batches. A retro-addition carries an OLD CVE
    # (cveID year < dateAdded year): dateAdded is the INCLUSION date, not
    # the discovery date (memo F3).
    retro = sum(1 for e in entries
                if e['cveID'].split('-')[1][:4] < e['dateAdded'][:4])
    batch_days = Counter(e['dateAdded'] for e in entries)
    batches = {d: c for d, c in batch_days.items() if c >= 5}
    batch_vendor_top = {}
    for d in batches:
        vs = Counter(e['vendorProject'] for e in entries
                     if e['dateAdded'] == d)
        batch_vendor_top[d] = vs.most_common(1)[0]

    # F4 vendor concentration
    vend_all = Counter(e['vendorProject'] for e in entries)
    vend_year = Counter(e['vendorProject'] for e in entries
                        if year_of(e['dateAdded']) == this_year)

    # F5 schema drift
    due = sum(1 for e in entries if e.get('dueDate'))
    tri = Counter(e.get('forensicTriage', 'absent') for e in entries)
    bod = 0
    for e in entries:
        blob = ' '.join(str(e.get(k, '')) for k in
                        ('requiredAction', 'notes', 'vulnerabilityName',
                         'shortDescription'))
        if 'BOD 26-04' in blob:
            bod += 1

    # F6 Swedish probes
    hits = []
    for e in entries:
        blob = (e['vendorProject'] + ' ' + e.get('product', '')).lower()
        for p in SWEDISH_PROBES:
            if p in blob:
                hits.append(e['cveID'])
                break

    ytd_this = sum(c for m, c in monthly.items() if m.startswith(this_year))
    same_window_last = sum(c for m, c in monthly.items()
                           if m == '%s-%s' % (last_year, month_key(
                               now.isoformat())[5:]))
    full_last = by_year.get(last_year, 0)

    return {
        'n': len(entries),
        'this_year': this_year,
        'monthly_this_year': {m: monthly[m] for m in sorted(monthly)
                              if m.startswith(this_year)},
        'ytd_this': ytd_this,
        'same_window_last_year': same_window_last,
        'full_last_year': full_last,
        'ransom_share_by_year': {y: round(rw_share[y], 3) for y in sorted(rw_share)},
        'retro_additions': retro,
        'batch_dates': dict(sorted(batches.items())),
        'batch_top_vendor': {d: batch_vendor_top[d][0] for d in sorted(batches)},
        'vendor_top_all': vend_all.most_common(10),
        'vendor_top_this_year': vend_year.most_common(5),
        'dueDate_present': due,
        'forensicTriage': dict(tri),
        'bod2604_mentions': bod,
        'swedish_vendor_hits': hits,
    }


def main():
    as_json = '--json' in sys.argv
    d = json.loads(KEV.read_text())
    entries = d['vulnerabilities']
    r = analyze(entries)

    if as_json:
        out = {
            'catalog': d.get('catalogVersion'),
            'n': r['n'],
            'ytd': r['ytd_this'],
            'retro': r['retro_additions'],
            'batches': len(r['batch_dates']),
            'bod2604': r['bod2604_mentions'],
            'swedish_hits': len(r['swedish_vendor_hits']),
        }
        print(json.dumps(out))
        return

    print('KEV cadence profile - catalog %s, %d entries' %
          (d.get('catalogVersion'), r['n']))
    print('F1 monthly %s:' % r['this_year'], r['monthly_this_year'])
    print('   YTD %d vs same month-window last year %d (full last year %d)' %
          (r['ytd_this'], r['same_window_last_year'], r['full_last_year']))
    print('F2 ransomware-flag share by year:', r['ransom_share_by_year'])
    print('F3 retro-additions (CVE year < added year): %d' % r['retro_additions'])
    print('   batch dates (>=5/day):', r['batch_dates'])
    print('   batch top vendors:', r['batch_top_vendor'])
    print('F4 vendors all-time:', r['vendor_top_all'])
    print('   vendors %s:' % r['this_year'], r['vendor_top_this_year'])
    print('F5 dueDate %d/%d | forensicTriage %s | BOD 26-04 mentions %d' %
          (r['dueDate_present'], r['n'], r['forensicTriage'],
           r['bod2604_mentions']))
    print('F6 Swedish-vendor probes:', r['swedish_vendor_hits'] or '0 hits')


if __name__ == '__main__':
    main()