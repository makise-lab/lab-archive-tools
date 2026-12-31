#!/usr/bin/env python3
"""H67-2 refined census + H67-1 falsifier detail.

H67-2 (label reification): how many records carry identity on a single
VOLATILE LABEL rather than on entity anchors? Operationalised as:
  anchor = cve_ids | actors | source-domain set  (objective, non-linguistic)
  label  = category | sector | countries         (controlled vocab labels)
  A record is LABEL-REIFIED iff it has zero anchors and exactly one label
  value on every populated label field (nothing to triangulate against).

Also: distribution of identity-support counts per record.
"""
import json

CORPUS = '/home/makise/lab-archive/site/data/incidents.jsonl'
recs = [json.loads(l) for l in open(CORPUS) if l.strip()]
n = len(recs)
print('corpus n =', n)
print()


def dom(s):
    return s.split('/')[2] if '/' in s and len(s.split('/')) > 2 else s


print('== anchor / label population per record ==')
no_anchor = []
support_dist = {}
for i, r in enumerate(recs):
    cve = r.get('cve_ids') or []
    actors = r.get('actors') or []
    srcs = {dom(s) for s in (r.get('sources') or [])}
    anchor_n = (1 if cve else 0) + (1 if actors else 0) + (len(srcs) > 1)
    labels = [r.get('category')] + list(r.get('sector') or []) + list(r.get('countries') or [])
    label_n = len([x for x in labels if x])
    support_dist[anchor_n + label_n] = support_dist.get(anchor_n + label_n, 0) + 1
    if anchor_n == 0:
        no_anchor.append((i, r.get('category'), r.get('sector'), r.get('countries'),
                          len(srcs), (r.get('title') or '')[:70]))

print(f'  records with ZERO entity anchors (no CVE, no actor, single source): {len(no_anchor)} / {n} '
      f'({100.0*len(no_anchor)/n:.1f}%)')
print('  identity-support distribution (anchors+labels):',
      dict(sorted(support_dist.items())))
print()

# label-reified = zero anchors AND a single sector AND single country AND one source
label_reified = [x for x in no_anchor if len(x[2] or []) <= 1 and len(x[3] or []) <= 1 and x[4] <= 1]
print(f'  LABEL-REIFIED (zero anchors, <=1 sector, <=1 country, <=1 source): {len(label_reified)} / {n}')
for x in label_reified[:12]:
    print(f'    idx{x[0]:>3} cat={x[1]} sector={x[2]} country={x[3]} srcs={x[4]} | {x[5]}')
print()

# H67-1 falsifier detail: pair (161,172) - the category-only pair
print('== H67-1 falsifier detail: pair (161,172) ==')
for i in (161, 172):
    r = recs[i]
    print(f'  idx{i}: date={r.get("date")} cat={r.get("category")} sector={r.get("sector")} '
          f'countries={r.get("countries")} cve={r.get("cve_ids")} actors={r.get("actors")}')
    print(f'         srcs={[dom(s) for s in (r.get("sources") or [])]}')
    print(f'         title={(r.get("title") or "")[:120]}')
print()
print('== H67-1 falsifier detail: pair (173,184) - category + cve only ==')
for i in (173, 184):
    r = recs[i]
    print(f'  idx{i}: date={r.get("date")} cat={r.get("category")} sector={r.get("sector")} '
          f'countries={r.get("countries")} cve={r.get("cve_ids")}')
print()
print('== conclusion inputs ==')
print(f'  pairs with >=2 support fields: 14/15')
print(f'  pairs resting on a single controlled-vocab label: 1/15 -> idx (161,172)')
print(f'  that pair is the BRIEF SECTION-B pending item (not auto-included,')
print(f'  below probe threshold) - independent machinery already flagged it.')
print(f'  label-reified records: {len(label_reified)}/{n}')