#!/usr/bin/env python3
"""source-concentration.py - reproducible source-concentration profile of
incidents.jsonl.

Promotes the manual 2026-12-21 quantification (proposals/source-concentration-
audit-2026-12-21.md, source-concentration-audit project steps 1-2) to a
standing tool. READ-ONLY; never writes. Stdlib only.

Method (deterministic replay of the memo):
  - Domains normalized: lowercase, 'www.' stripped, port stripped.
  - Headline HHI = over URL shares (squared domain shares across ALL source
    URLs); uniform floor = 1/distinct-domains; top-5 domain share.
  - F1 single-source = records citing exactly ONE DISTINCT DOMAIN (memo
    semantics; distribution {1:57, 2:24, 3:3, 4:2} reproduces the memo's
    '57/24/3/2'). NOTE: raw len(sources) differs ({1:53,...}) - 4 records
    carry >=2 URLs on the SAME domain; both distributions are reported.
  - F2 cisa.gov hub: records citing cisa.gov, split by category (memo
    expectation: all 'vuln' -> provenance signature, not editorial bias).
  - F3 half-window: index-order halves (append-only dataset, so index order
    is stable); per-half HHI over RECORD-DOMAIN shares (each record
    contributes its unique-domain set once; HHI over mention shares).
    Reproduces memo 0.0323/45-domains vs 0.0519/36-domains.
  - F4 domestic share: DOMESTIC set per memo {svt.se, cert.se, polisen.se,
    af.se, dn.se, gp.se, msb.se, ir.se, smhi.se}. Subdomain-inclusive
    matching reproduces the memo's 9/127 = 7.1% URL share. MEMO DELTA:
    the memo's record count (7/86) matches EXACT-domain matching only;
    subdomain-inclusive matching yields 8/86 (the extra record cites
    reserv-onprem.polisen.se, 12-18). Both counts are reported.

SC-CONC falsifiable check (registered in prediction-registry.py):
  "Dec-2026 second-half narrowing (record-domain HHI 0.0323 -> 0.0519) is
  real: on/after 2027-01-01 a fresh 2-week window shows record-domain HHI
  >= 0.05; if it reverts toward the 0.032 baseline the narrowing was noise."
  --recent-days N evaluates the check over the freshest N days of records
  (relative to the corpus max date). Before the 2027-01-01 deadline the
  status line reads PENDING.

Default mode: human-readable report. --json: compact dict for the
build-archive.py informational line (same non-fatal pattern as
inclusion-lag.py / kev-cadence.py). --recent-days N: SC-CONC evaluation.
Exit 0 always (informational).
"""
import json
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

HOME = Path.home()
DATASET = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'

DOMESTIC = {'svt.se', 'cert.se', 'polisen.se', 'af.se', 'dn.se', 'gp.se',
            'msb.se', 'ir.se', 'smhi.se'}
SC_CONC_DEADLINE = date(2027, 1, 1)
SC_CONC_THRESHOLD = 0.05
SC_CONC_BASELINE = 0.0323


def norm_domain(u):
    """Lowercase host, strip www. and port. None on unparseable."""
    try:
        u = u.strip()
        if not re.match(r'https?://', u, re.I):
            return None
        h = urlparse(u).hostname
        if not h:
            return None
        h = h.lower()
        if h.startswith('www.'):
            h = h[4:]
        return h
    except Exception:
        return None


def is_domestic(d, subdomain_inclusive=True):
    if not d:
        return False
    return any(d == m or (subdomain_inclusive and d.endswith('.' + m))
               for m in DOMESTIC)


def load_records():
    recs = []
    for line in DATASET.read_text().splitlines():
        line = line.strip()
        if line:
            recs.append(json.loads(line))
    return recs


def rec_sources(r):
    s = r.get('sources') or []
    return s if isinstance(s, list) else [s]


def rec_domains(r):
    """Unique normalized domains cited by one record."""
    return {d for d in (norm_domain(u) for u in rec_sources(r)) if d}


def hhi(counts, total):
    if not total:
        return 0.0
    return sum((v / total) ** 2 for v in counts.values())


def recdom_hhi(recs):
    """Memo F3 method: per-record unique-domain sets, HHI over mention
    shares. Returns (hhi, n_domains, n_mentions)."""
    rc = Counter()
    for r in recs:
        for d in rec_domains(r):
            rc[d] += 1
    tot = sum(rc.values())
    return hhi(rc, tot), len(rc), tot


def measure():
    recs = load_records()
    all_urls = [u for r in recs for u in rec_sources(r)]
    doms = [d for d in (norm_domain(u) for u in all_urls) if d]
    dc = Counter(doms)
    n_urls = len(doms)
    n_domains = len(dc)

    out = {
        'n_records': len(recs),
        'n_urls': n_urls,
        'n_domains': n_domains,
        'hhi_url_share': round(hhi(dc, n_urls), 4),
        'uniform_floor': round(1.0 / n_domains, 4) if n_domains else None,
        'top5_share_pct': round(100.0 * sum(v for _, v in dc.most_common(5))
                                / n_urls, 1) if n_urls else None,
        # F1 - memo semantics (unique-domain) + raw variant
        'single_source_recs': sum(1 for r in recs if len(rec_domains(r)) == 1),
        'domain_dist': {str(k): v for k, v in
                        sorted(Counter(len(rec_domains(r)) for r in recs).items())},
        'raw_dist': {str(k): v for k, v in
                     sorted(Counter(len(rec_sources(r)) for r in recs).items())},
        # F2 - cisa hub
        'cisa_recs': sum(1 for r in recs
                         if 'cisa.gov' in rec_domains(r)),
        'cisa_categories': dict(Counter(
            r.get('category') for r in recs if 'cisa.gov' in rec_domains(r))),
        # F3 - half-window record-domain HHI (index order)
        'half1': None, 'half2': None,
        # F4 - domestic
        'domestic_urls': sum(1 for d in doms if is_domestic(d, True)),
        'domestic_urls_exact': sum(1 for d in doms if is_domestic(d, False)),
        'domestic_recs': sum(1 for r in recs
                             if any(is_domestic(d, True) for d in rec_domains(r))),
        'domestic_recs_exact': sum(1 for r in recs
                                   if any(is_domestic(d, False)
                                          for d in rec_domains(r))),
    }
    half = len(recs) // 2
    h1, nd1, nm1 = recdom_hhi(recs[:half])
    h2, nd2, nm2 = recdom_hhi(recs[half:])
    out['half1'] = {'hhi': round(h1, 4), 'domains': nd1, 'mentions': nm1,
                    'records': half}
    out['half2'] = {'hhi': round(h2, 4), 'domains': nd2, 'mentions': nm2,
                    'records': len(recs) - half}

    # single-source spread (memo F1 narrative)
    sing = [r for r in recs if len(rec_domains(r)) == 1]
    out['single_by_category'] = dict(
        Counter(r.get('category') for r in sing).most_common())
    dcs = Counter(r.get('date') for r in sing)
    out['single_peak_dates'] = dcs.most_common(2)

    # SC-CONC status
    today = date.today()
    if today < SC_CONC_DEADLINE:
        out['sc_conc'] = 'PENDING (due %s)' % SC_CONC_DEADLINE.isoformat()
    else:
        out['sc_conc'] = 'EVALUATE: run --recent-days 14'
    out['_recs'] = recs  # internal; stripped in json mode
    return out


def sc_conc_eval(recs, days):
    """Evaluate SC-CONC over the freshest `days` days of records."""
    dates = [r.get('date') for r in recs if r.get('date')]
    if not dates:
        return None
    max_d = date.fromisoformat(max(dates))
    cutoff = max_d - timedelta(days=days - 1)
    window = [r for r in recs if r.get('date')
              and date.fromisoformat(r['date']) >= cutoff]
    h, nd, nm = recdom_hhi(window)
    confirmed = h >= SC_CONC_THRESHOLD
    return {
        'window_days': days,
        'cutoff': cutoff.isoformat(),
        'n_records': len(window),
        'hhi': round(h, 4),
        'domains': nd,
        'mentions': nm,
        'threshold': SC_CONC_THRESHOLD,
        'baseline': SC_CONC_BASELINE,
        'verdict': ('CONFIRMED (narrowing real: hhi >= %.2f)' % SC_CONC_THRESHOLD
                    if confirmed else
                    'NOISE (reverted toward %.4f baseline)' % SC_CONC_BASELINE),
    }


def main():
    args = sys.argv[1:]
    as_json = '--json' in args
    recent_days = None
    if '--recent-days' in args:
        try:
            recent_days = int(args[args.index('--recent-days') + 1])
        except (ValueError, IndexError):
            print('usage: source-concentration.py [--json] '
                  '[--recent-days N]')
            return 0

    m = measure()
    recs = m.pop('_recs')

    if recent_days is not None:
        ev = sc_conc_eval(recs, recent_days)
        if as_json:
            print(json.dumps({'sc_conc_eval': ev}, indent=None))
        else:
            print('SC-CONC evaluation over freshest %d days '
                  '(cutoff %s, n=%d):' % (recent_days, ev['cutoff'],
                                          ev['n_records']))
            print('  record-domain HHI = %.4f over %d domains '
                  '(threshold %.2f, baseline %.4f)'
                  % (ev['hhi'], ev['domains'], ev['threshold'],
                     ev['baseline']))
            print('  verdict: %s' % ev['verdict'])
        return 0

    if as_json:
        slim = {k: v for k, v in m.items() if k != 'sc_conc'}
        slim['sc_conc'] = m['sc_conc']
        print(json.dumps(slim))
        return 0

    print('source-concentration audit (replay of '
          'proposals/source-concentration-audit-2026-12-21.md)')
    print('records=%d urls=%d domains=%d' %
          (m['n_records'], m['n_urls'], m['n_domains']))
    print('HHI(url-share)=%.4f (uniform floor %.4f) top5=%.1f%%' %
          (m['hhi_url_share'], m['uniform_floor'], m['top5_share_pct']))
    print('F1 single-source (unique-domain) %d/%d (%.1f%%) by cat %s '
          'peaks %s' % (m['single_source_recs'], m['n_records'],
                        100.0 * m['single_source_recs'] / m['n_records'],
                        m['single_by_category'], m['single_peak_dates']))
    print('   domain-count dist %s | raw len(sources) dist %s' %
          (m['domain_dist'], m['raw_dist']))
    print('F2 cisa.gov hub %d recs, categories %s' %
          (m['cisa_recs'], m['cisa_categories']))
    print('F3 half-window record-domain HHI: h1=%.4f (%d dom) vs '
          'h2=%.4f (%d dom)' % (m['half1']['hhi'], m['half1']['domains'],
                                m['half2']['hhi'], m['half2']['domains']))
    print('F4 domestic urls %d/%d (%.1f%%; exact-match %d) | recs %d '
          '(exact-match %d; memo said 7 - subdomain-inclusive adds '
          'reserv-onprem.polisen.se)' %
          (m['domestic_urls'], m['n_urls'],
           100.0 * m['domestic_urls'] / m['n_urls'], m['domestic_urls_exact'],
           m['domestic_recs'], m['domestic_recs_exact']))
    print('SC-CONC: %s' % m['sc_conc'])
    return 0


if __name__ == '__main__':
    sys.exit(main())