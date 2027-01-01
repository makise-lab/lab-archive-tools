#!/usr/bin/env python3
"""h75-1-label-reified-dup.py — read-only probe for memo#75 H75-1.

H75-1 (interpreter analogy): records whose ONLY attribution channel is a
free-text label (label-reified class, memo#67 H67-2 definition) should show
HIGHER dup-queue membership than multi-channel (anchored) records.

Definition (memo#67 / synthesis-grandmother-cell-identity-2026-12-31.md:85):
  anchor  = CVE id, actor string, or >=2 distinct source domains
  label-reified = zero anchors AND <=1 value on each populated label field
                  (category/sector/countries) AND <=1 source.

Dup-queue membership proxy: record appears in >=1 dedup-probe pair/cluster
(containment >= 0.6 union-find, the standing dup convention).

Read-only: never writes the corpus. Exit 0 = ran; verdict printed.
"""
import json, re, subprocess, sys, os

LA = os.path.expanduser('~/lab-archive')
CORPUS = os.path.expanduser('~/.hermes/cache/threat-dataset/incidents.jsonl')

def domains(src):
    ds = set()
    for s in src:
        s = str(s)
        m = re.search(r'https?://([^/]+)', s)
        if m: ds.add(m.group(1).lower())
        elif '.' in s: ds.add(s.lower().split('/')[0])
    return ds

def is_label_reified(r):
    anchors = (len(r.get('cve_ids') or []) > 0
               or len(r.get('actors') or []) > 0
               or len(domains(r.get('sources') or [])) >= 2)
    if anchors: return False
    for f in ('category', 'sector', 'countries'):
        v = r.get(f)
        if isinstance(v, list) and len(v) > 1: return False
        if isinstance(v, str) and v and f == 'countries': pass
    return len(r.get('sources') or []) <= 1

def dup_clusters():
    out = subprocess.run([sys.executable, os.path.join(LA, 'bin/dedup-probe.py')],
                         capture_output=True, text=True, cwd=LA)
    members = set()
    for m in re.finditer(r'(?:PAIR|CLUSTER) \{([\d,]+)\}', out.stdout):
        for i in m.group(1).split(','):
            members.add(int(i))
    return members

def main():
    recs = [json.loads(l) for l in open(CORPUS)]
    n = len(recs)
    lr = {i for i, r in enumerate(recs) if is_label_reified(r)}
    dup = dup_clusters()
    in_dup = {i for i in range(n) if i in dup}
    lr_dup = len(lr & in_dup)
    other = (set(range(n)) - lr)
    other_dup = len(other & in_dup)
    lr_rate = lr_dup / len(lr) if lr else 0.0
    ot_rate = other_dup / len(other) if other else 0.0
    print(f"corpus n={n}")
    print(f"label-reified: {len(lr)} records, {lr_dup} in dup clusters -> rate {lr_rate:.1%}")
    print(f"multi-channel: {len(other)} records, {other_dup} in dup clusters -> rate {ot_rate:.1%}")
    verdict = 'SUPPORTED' if lr_rate > ot_rate else ('NOT-SUPPORTED' if lr_rate < ot_rate else 'TIE')
    print(f"H75-1 verdict: {verdict} (label-reified rate {'>' if lr_rate>ot_rate else '<='} multi-channel rate)")
    # cross-check vs memo#67 pinned index list at n=200 (first 200 lines)
    pinned67 = [0,1,10,20,35,42,44,45,50,51,54,55,58,59,75,96,109,111,113,118,123,128,167,180,199]
    cur200 = {i for i in lr if i < 200}
    agree = len(cur200 & set(pinned67))
    print(f"cross-check vs memo#67 pinned 25 (n<200 subset): current {len(cur200)}, overlap {agree}")
    print(f"lr indices: {sorted(lr)}")
    return 0

if __name__ == '__main__':
    sys.exit(main())