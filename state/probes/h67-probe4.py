
import json
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
def show(i):
    r=recs[i]
    print(f'--- idx{i} date={r["date"]} cat={r["category"]} sector={r.get("sector")} countries={r.get("countries")}')
    print('   srcs:', r.get('sources'))
    print('   title:', r.get('title'))
    print('   summary:', (r.get('summary') or '')[:300])
for i in (0,10,96,109):
    show(i)
print()
# overlap of label-reified class with merge-queue members
queue = {0,10,1,9,11,20,12,22,100,112,115,139,24,83,49,68,92,149,121,134,141,148,151,165,161,172,168,179,173,184}
lr=[0,1,10,20,35,42,44,45,50,51,54,55,58,59,75,96,109,111,113,118,123,128,167,180,199]
print('label-reified ∩ queue members:', sorted(set(lr)&queue))
print('label-reified pairs where BOTH members are queue members:',
      [(a,b) for (a,b) in [(0,10),(1,9),(11,20)] if a in lr and b in lr])
print()
# 96 vs 109 similarity (token jaccard on title)
def tok(s): return set(w.lower() for w in ''.join(c if c.isalnum() else ' ' for c in s).split())
for (a,b) in [(96,109),(0,10)]:
    ta,tb=tok(recs[a]['title']),tok(recs[b]['title'])
    print(f'({a},{b}) title jaccard={len(ta&tb)/len(ta|tb):.3f} same_date={recs[a]["date"]==recs[b]["date"]} '
          f'same_cat={recs[a]["category"]==recs[b]["category"]} src_overlap={set(recs[a]["sources"])&set(recs[b]["sources"])}')
