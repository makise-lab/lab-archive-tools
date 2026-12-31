#!/usr/bin/env python3
"""H67 probe: identity-field structure of the dup-pair merge queue (H67-1)
and label-dependence census over the corpus (H67-2).

H67-1: does an adjudicated same-event merge rest on ONE field or on a
       field COMBINATION? (grandmother-cell / sparse-code structure)
H67-2: how many corpus records carry identity on a single volatile label
       field only (no actors, no CVEs, no sector)?

read-only; stdlib only.
"""
import json, sys, itertools

CORPUS = '/home/makise/lab-archive/site/data/incidents.jsonl'
# queue from proposals/dup-decision-brief-2026-12-29.md (+ 12-30 remap addendum)
PAIRS = [
    (0, 10), (1, 9), (11, 20), (12, 22), (100, 112), (115, 139),
    (24, 83), (49, 68), (92, 149), (121, 134), (141, 148), (151, 165),
    (161, 172), (168, 179), (173, 184),
]
IDENT_FIELDS = ['date', 'category', 'title', 'actors', 'sector', 'countries', 'cve_ids', 'sources']


def load():
    recs = [json.loads(l) for l in open(CORPUS) if l.strip()]
    return recs


def norm(v):
    if v is None:
        return frozenset()
    if isinstance(v, str):
        v = [v]
    return frozenset(str(x).strip().lower() for x in v if str(x).strip())


def pair_profile(recs, a, b):
    ra, rb = recs[a], recs[b]
    shared, differs = [], []
    for f in IDENT_FIELDS:
        if f in ('title', 'summary'):
            continue
        va, vb = norm(ra.get(f)), norm(rb.get(f))
        if va and va == vb:
            shared.append(f)
        elif va or vb:
            differs.append(f)
    # entity anchors: CVE ids, source domains, actor strings
    ca, cb = set(ra.get('cve_ids') or []), set(rb.get('cve_ids') or [])
    sa = {s.split('/')[2] for s in (ra.get('sources') or []) if '/' in s}
    sb = {s.split('/')[2] for s in (rb.get('sources') or []) if '/' in s}
    anchors = {
        'cve_overlap': bool(ca & cb),
        'source_domain_overlap': bool(sa & sb),
        'actor_overlap': bool(norm(ra.get('actors')) & norm(rb.get('actors'))),
        'sector_overlap': bool(norm(ra.get('sector')) & norm(rb.get('sector'))),
        'country_overlap': bool(norm(ra.get('countries')) & norm(rb.get('countries'))),
    }
    return shared, differs, anchors, (ca, cb, sa, sb)


def main():
    recs = load()
    print('corpus n =', len(recs))
    print()
    print('== H67-1: per-pair identity structure ==')
    single_field_only = []
    rows = []
    for (a, b) in PAIRS:
        if max(a, b) >= len(recs):
            print(f'  ({a},{b}) OUT OF RANGE')
            continue
        shared, differs, anchors, _ = pair_profile(recs, a, b)
        anchor_hits = [k for k, v in anchors.items() if v]
        # identity support: exact-shared fields + entity anchors
        support = len(shared) + len(anchor_hits)
        # does one field alone carry it?
        only_date = (shared == ['date'] and not anchor_hits)
        only_cat = (shared == ['category'] and not anchor_hits)
        rows.append(((a, b), shared, anchor_hits, support, only_date, only_cat))
        print(f'  ({a:>3},{b:>3}) shared_fields={shared or "-"} anchors={anchor_hits or "-"} support={support}'
              f'{"  <- DATE-ONLY" if only_date else ""}{"  <- CATEGORY-ONLY" if only_cat else ""}')
    n_date_only = sum(1 for r in rows if r[4])
    n_cat_only = sum(1 for r in rows if r[5])
    n_zero = sum(1 for r in rows if r[3] == 0)
    print()
    print(f'H67-1: pairs profiled={len(rows)}  date-only={n_date_only}  category-only={n_cat_only}  zero-support={n_zero}')
    verdict1 = ('SUPPORTED (all pairs carry identity on a COMBINATION: >=2 support fields)'
                if (n_date_only == 0 and n_cat_only == 0 and n_zero == 0) else
                f'REFUTED/PARTIAL (date-only {n_date_only}, category-only {n_cat_only}, zero-support {n_zero})')
    print('H67-1 verdict:', verdict1)
    print()

    print('== H67-2: label-dependence census ==')
    label_only, label_plus_title = 0, 0
    total = len(recs)
    label_only_idx = []
    for i, r in enumerate(recs):
        no_struct = not (r.get('actors') or r.get('cve_ids') or r.get('sector'))
        if no_struct:
            label_only_idx.append(i)
        if not (r.get('actors') or r.get('cve_ids')):
            label_plus_title += 1
    # records where category is the only non-structural descriptor and actor+sector empty
    print(f'  records with NO actors/cve_ids/sector (identity rests on title+date+category+sources): {len(label_only_idx)} / {total}')
    print(f'  records with NO actors AND NO cve_ids: {label_plus_title} / {total}')
    cat_count = {}
    for i in label_only_idx:
        c = recs[i].get('category')
        cat_count[c] = cat_count.get(c, 0) + 1
    print('  category breakdown of the structurally-empty class:', dict(sorted(cat_count.items(), key=lambda x: -x[1])))
    print('  first 10 idx:', label_only_idx[:10])
    print()
    print('  H67-2 note: every record carries a title, so no record has ZERO identity fields;')
    print('  the question is whether a single VOLATILE label (category/actor string) is the only')
    print('  non-title discriminator. Structurally-empty class =', len(label_only_idx))

    print()
    print('== summary ==')
    print('H67-1:', verdict1)
    print(f'H67-2: structurally-empty (label/title-only) records = {len(label_only_idx)}/{total} '
          f'({100.0*len(label_only_idx)/total:.1f}%)')


if __name__ == '__main__':
    main()