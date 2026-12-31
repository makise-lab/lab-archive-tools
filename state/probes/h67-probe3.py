
import json
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
def dom(s): return s.split('/')[2] if '/' in s and len(s.split('/')[2])>2 else s
lr=[]
for i,r in enumerate(recs):
    cve=r.get('cve_ids') or []; act=r.get('actors') or []; srcs={dom(s) for s in (r.get('sources') or [])}
    anchor=(1 if cve else 0)+(1 if act else 0)+(len(srcs)>1)
    if anchor==0 and len(r.get('sector') or [])<=1 and len(r.get('countries') or [])<=1 and len(srcs)<=1:
        lr.append(i)
print('label-reified n=',len(lr))
print(lr)
print()
# category vs country consistency check within the label-reified class
for i in lr:
    r=recs[i]
    print(f'idx{i:>3} cat={r.get("category"):<12} countries={r.get("countries")} sector={r.get("sector")} title={(r.get("title") or "")[:60]}')
print()
# global: category=sweden but countries lacks Sweden/SE
bad=[]
for i,r in enumerate(recs):
    if r.get('category')=='sweden':
        c={str(x).lower() for x in (r.get('countries') or [])}
        if not (c & {'sweden','se'}): bad.append((i, r.get('countries'), (r.get('title') or '')[:60]))
print('category=sweden but no Sweden/SE in countries:', len(bad))
for b in bad: print('  ', b)
bad2=[]
for i,r in enumerate(recs):
    if r.get('category') not in (None,'sweden','government','vuln'):
        bad2.append((i, r.get('category')))
print('unexpected category values:', bad2[:10], 'n=',len(bad2))
