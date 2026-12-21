#!/usr/bin/env python3
"""incident-profile.py - reproducible corpus profile for incidents.jsonl.

Promotes the manual 2026-12-19 scan (proposals/incident-corpus-archaeology-
2026-12-19.md, incident-corpus-archaeology project step 3) to a standing
tool. READ-ONLY: never writes the dataset.

Default mode: human-readable report.
--json: compact JSON for the build-archive.py informational line
        (same non-fatal pattern as citation-index / note-citation-index).

Classification notes (documented, deterministic):
- Actor drift classes follow the memo's taxonomy (A family-variants,
  B embedded role/status annotation, D institution-as-actor, E clean)
  with priority B > A > D > E. Class C (victim-as-actor) is semantic,
  not mechanically detectable; it stays manual per the memo. Because of
  the priority order, counts may differ slightly from the memo's table
  (the memo pre-assigned some strings to A that this tool assigns to B);
  the tool's counts are canonical going forward.
- Country-vocab debt: code/full-name splits are detected against a
  fixed KNOWN_PAIRS table (no external country database - stdlib only).
  Pseudo-countries are a fixed lexical set. A sweden-category record
  whose countries exclude both 'SE' and 'Sweden' is a category mismatch.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

DATASET = Path.home() / '.hermes/cache' / 'threat-dataset' / 'incidents.jsonl'

KNOWN_PAIRS = {
    'SE': 'Sweden', 'US': 'United States', 'KR': 'South Korea',
    'GB': 'United Kingdom', 'DE': 'Germany', 'FR': 'France',
    'NL': 'Netherlands', 'CA': 'Canada', 'AU': 'Australia',
    'JP': 'Japan', 'CN': 'China', 'FI': 'Finland', 'NO': 'Norway',
    'DK': 'Denmark', 'PL': 'Poland', 'IN': 'India', 'IL': 'Israel',
    'SG': 'Singapore', 'BR': 'Brazil', 'IE': 'Ireland',
    'CH': 'Switzerland', 'AT': 'Austria', 'BE': 'Belgium',
    'ES': 'Spain', 'IT': 'Italy', 'EE': 'Estonia', 'LV': 'Latvia',
    'LT': 'Lithuania', 'ZA': 'South Africa', 'NZ': 'New Zealand',
}
PSEUDO = {'global', 'europe', 'worldwide', 'world', 'nordic', 'nordics',
          'baltics', 'asia', 'africa', 'americas', 'latin america',
          'middle east', 'international', 'scandinavia'}
INSTITUTION_KW = ('panel', 'committee', 'academy', 'academies',
                  'institute', 'council', 'ministry', 'commission',
                  'university', 'board of')
ANNOT_RE = re.compile(r'\([^)]*\)|per (?:researchers|reports?|officials|sources)\b',
                      re.IGNORECASE)


def core(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def load():
    recs = []
    for line in DATASET.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line:
            recs.append(json.loads(line))
    return recs


def classify_actors(strings):
    """Return {string: class} with priority B > A > D > E."""
    cores = {s: core(s) for s in strings}
    cls = {}
    # B: embedded role/status annotation
    for s in strings:
        if ANNOT_RE.search(s):
            cls[s] = 'B'
    # A: family surface variants (one core contained in another's)
    for s in strings:
        if s in cls:
            continue
        for t in strings:
            if t != s and t not in cls and cores[t] and cores[s] \
                    and (cores[s] in cores[t] or cores[t] in cores[s]):
                cls[s] = 'A'
                break
    # D: institution-as-actor
    for s in strings:
        if s in cls:
            continue
        low = s.lower()
        if any(k in low for k in INSTITUTION_KW):
            cls[s] = 'D'
    for s in strings:
        cls.setdefault(s, 'E')
    return cls


def profile(recs):
    dates = sorted(r.get('date', '') for r in recs)
    per_day = Counter(r.get('date', '?') for r in recs)
    cats = Counter(r.get('category', '?') for r in recs)
    empty = {f: sum(1 for r in recs if not r.get(f))
             for f in ('actors', 'cve_ids', 'countries', 'sector', 'sources')}

    actor_strings = sorted({a.strip() for r in recs for a in (r.get('actors') or []) if a.strip()})
    acls = classify_actors(actor_strings)
    acls_count = Counter(acls.values())

    country_strings = sorted({c for r in recs for c in (r.get('countries') or []) if c.strip()})
    country_lset = {c.lower() for c in country_strings}
    splits = [f'{code}/{name}' for code, name in KNOWN_PAIRS.items()
              if code in country_strings and name in country_strings]
    pseudo = [c for c in country_strings if c.lower() in PSEUDO]
    sweden_mismatch = sum(
        1 for r in recs
        if r.get('category') == 'sweden'
        and not ({'SE', 'Sweden'} & set(r.get('countries') or [])))

    return {
        'total': len(recs),
        'date_min': dates[0] if dates else None,
        'date_max': dates[-1] if dates else None,
        'per_day': dict(sorted(per_day.items())),
        'categories': dict(cats),
        'empty': empty,
        'actor_strings': len(actor_strings),
        'actor_classes': {k: acls_count.get(k, 0) for k in 'ABDE'},
        'actor_classified': {s: acls[s] for s in actor_strings},
        'country_splits': splits,
        'country_pseudo': pseudo,
        'sweden_country_mismatch': sweden_mismatch,
    }


def main():
    as_json = '--json' in sys.argv
    recs = load()
    p = profile(recs)
    if as_json:
        p.pop('actor_classified', None)
        p.pop('per_day', None)
        print(json.dumps(p, ensure_ascii=False))
        return
    # human-readable report
    drift = sum(p['actor_classes'][k] for k in 'ABD')
    print('incident corpus profile - %s' % DATASET)
    print('records: %d  window: %s..%s' % (p['total'], p['date_min'], p['date_max']))
    print('per-day: %s' % p['per_day'])
    print('categories: %s' % p['categories'])
    print('empty fields: %s' % p['empty'])
    print('actor strings: %d - drift %d (A family=%d B annotated=%d D inst=%d E clean=%d)'
          % (p['actor_strings'], drift, p['actor_classes']['A'],
             p['actor_classes']['B'], p['actor_classes']['D'],
             p['actor_classes']['E']))
    for s, c in sorted(p['actor_classified'].items(), key=lambda kv: (kv[1], kv[0])):
        print('  [%s] %s' % (c, s))
    print('country code/name splits: %s' % (p['country_splits'] or 'none'))
    print('pseudo-countries: %s' % (p['country_pseudo'] or 'none'))
    print('sweden-cat records w/o SE/Sweden in countries: %d'
          % p['sweden_country_mismatch'])


if __name__ == '__main__':
    main()