#!/usr/bin/env python3
"""H78-1 probe: post-ingest vs flat-build derived-surface deltas (memo#78).
Verdict 2027-01-02: SUPPORTED (post-ingest 3.73 changed counters vs flat 0.07, t=10.67)."""
import json, os, statistics as st, math

hp = os.path.expanduser('~/lab-archive/state/build-history.jsonl')
rows = []
with open(hp) as f:
    for line in f:
        line = line.strip()
        if line:
            try: rows.append(json.loads(line))
            except Exception: pass

DERIVED = ['n_cves','n_kev','n_epss_hot','n_ssvc_hot','n_week','exp_mean','exp_max']
post_ingest, flat = [], []
for a, b in zip(rows, rows[1:]):
    if 'n_incidents' not in a or 'n_incidents' not in b: continue
    ingested = b['n_incidents'] > a['n_incidents']
    changed = sum(1 for k in DERIVED if a.get(k) != b.get(k))
    deltas = [abs(b[k]-a[k])/abs(a[k]) for k in DERIVED
              if isinstance(a.get(k),(int,float)) and isinstance(b.get(k),(int,float)) and a[k] != 0]
    md = st.mean(deltas) if deltas else 0.0
    (post_ingest if ingested else flat).append((changed, md, a.get('ts'), b.get('ts')))

def summ(name, grp):
    if not grp: print(name, 'n=0'); return None
    ch = [g[0] for g in grp]; md = [g[1] for g in grp]
    print(f'{name}: n={len(grp)} mean_changed={st.mean(ch):.3f} mean_rel_delta={st.mean(md):.4f} max_changed={max(ch)}')
    return st.mean(ch), st.mean(md)

pi = summ('POST-INGEST', post_ingest); fl = summ('FLAT', flat)
if pi and fl:
    a = [g[0] for g in post_ingest]; b = [g[0] for g in flat]
    ma, mb = st.mean(a), st.mean(b)
    va = st.pvariance(a) if len(a)>1 else 0; vb = st.pvariance(b) if len(b)>1 else 0
    se = math.sqrt(va/len(a)+vb/len(b)) if (va or vb) else 0
    t = (ma-mb)/se if se else float('nan')
    print(f'diff_changed = {ma-mb:+.4f}  se={se:.4f}  t={t:.2f}')
