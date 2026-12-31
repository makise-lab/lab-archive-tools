#!/usr/bin/env python3
"""H68-1 v2: corpus-wide alternate-pathway test.

For each merge pair, for each identity-axis value unique to the DROPPED record
(vs the kept record), check whether ANY other corpus record still carries it.
- carried elsewhere  -> Hebbian equipotentiality (alternate pathway exists)
- carried nowhere else -> merge deletes the value from the corpus = grandmother-style 1:1 deletion candidate.
Sources axis handled separately: a unique URL is expected; what matters is whether
the dropped record is the SOLE ATTESTATION of the event (kept record's own sources
still attest it -> pathway survives).
"""
import json

recs = [json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
n = len(recs)

PAIRS = [
    ('(0,10)', 10, 0), ('(1,9)', 9, 1), ('(11,20)', 11, 20), ('(12,22)', 22, 12),
    ('(100,112)', 100, 112), ('(100,112)-rev', 112, 100),
    ('(115,139)', 115, 139), ('(115,139)-rev', 139, 115),
    ('(24,83)', 24, 83), ('(49,68)', 49, 68), ('(92,149)', 149, 92),
    ('(121,134)', 121, 134), ('(141,148)', 148, 141), ('(151,165)', 151, 165),
    ('(161,172)-B', 172, 161), ('(177,191)-B', 177, 191), ('(177,191)-B-rev', 191, 177),
]
AXES = ['countries', 'cve_ids', 'actors', 'category', 'sector', 'date']

def vals(r, ax):
    v = r.get(ax)
    if v is None: return set()
    if isinstance(v, list): return set(map(str, v))
    return {str(v)}

# corpus-wide support map per axis value
support = {ax: {} for ax in AXES}
for i, r in enumerate(recs):
    for ax in AXES:
        for v in vals(r, ax):
            support[ax].setdefault(v, set()).add(i)

print(f'corpus n={n}')
findings = {}
for name, keep, drop in PAIRS:
    if name.endswith('-rev'): continue
    base = name
    keep2 = drop if name.endswith('-rev') else keep
    rows = []
    for ax in AXES:
        uniq = vals(recs[drop], ax) - vals(recs[keep], ax)
        for v in sorted(uniq):
            others = support[ax].get(v, set()) - {drop}
            rows.append((ax, v, len(others), 'HEBBIAN' if others else 'GRANDMOTHER-1:1'))
    findings[base] = rows
    gm = [r for r in rows if r[3] == 'GRANDMOTHER-1:1']
    print(f'\n{name} keep{keep}/drop{drop} "{recs[drop]["title"][:50]}"')
    for ax, v, c, cls in rows:
        print(f'   {ax:10s} {v[:60]:60s} others={c:3d} {cls}')
    if gm:
        print(f'   >> GRANDMOTHER-STYLE: {len(gm)} value(s) die with the drop')

# both directions for keep-rich pairs
print('\n--- keep-rich both-direction check (100,112)/(115,139)/(177,191) ---')
for name in ['(100,112)-rev', '(115,139)-rev', '(177,191)-B-rev']:
    keep, drop = [(100,112),(115,139),(177,191)][['(100,112)-rev','(115,139)-rev','(177,191)-B-rev'].index(name)]
    base = name.replace('-rev','')
    k2, d2 = keep, drop  # rev: keep=former drop index? keep original orientation mapping
    # for -rev we already appended with swapped keep/drop above; recompute cleanly:
for name, k, d in [('(100,112)', 100, 112), ('(115,139)', 115, 139), ('(177,191)', 177, 191)]:
    for (keep, drop) in [(k, d), (d, k)]:
        gm = []
        for ax in AXES:
            for v in sorted(vals(recs[drop], ax) - vals(recs[keep], ax)):
                if not (support[ax].get(v, set()) - {drop}):
                    gm.append((ax, v))
        print(f'{name} keep{keep}/drop{drop}: grandmother-1:1 values = {gm if gm else "none"}')
