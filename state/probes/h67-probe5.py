
import json, collections
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
n=len(recs)
by_url=collections.defaultdict(list)
for i,r in enumerate(recs):
    for s in (r.get('sources') or []):
        by_url[s.strip()].append(i)
multi={u:v for u,v in by_url.items() if len(set(v))>1}
print('corpus n=',n,' distinct source urls=',len(by_url))
print('URLs shared by >1 record:',len(multi))
print()
pairs=set()
for u,v in sorted(multi.items(), key=lambda x:-len(x[1])):
    idxs=sorted(set(v))
    for a,b in zip(idxs,idxs[1:]): pairs.add((a,b))
    print(f'  {len(idxs)} records {idxs} <- {u[:95]}')
print()
print('distinct same-URL adjacent pairs:',len(pairs))
queue={(0,10),(1,9),(11,20),(12,22),(100,112),(115,139),(24,83),(49,68),(92,149),(121,134),(141,148),(151,165),(161,172),(168,179),(173,184)}
# also non-adjacent combos
allpairs=set()
for u,v in multi.items():
    ii=sorted(set(v))
    for a in ii:
        for b in ii:
            if a<b: allpairs.add((a,b))
print('all same-URL pairs:',sorted(allpairs))
print('already in merge queue:',sorted(allpairs&queue))
print('NOT in queue:',sorted(allpairs-queue))
print()
for (a,b) in sorted(allpairs):
    ra,rb=recs[a],recs[b]
    print(f'({a},{b}) date {ra["date"]}/{rb["date"]} cat {ra["category"]}/{rb["category"]} '
          f'sector {ra.get("sector")}/{rb.get("sector")}')
    print(f'   A: {ra["title"][:85]}')
    print(f'   B: {rb["title"][:85]}')
