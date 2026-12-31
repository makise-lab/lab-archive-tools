
import json, collections
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
by_url=collections.defaultdict(set)
for i,r in enumerate(recs):
    for s in (r.get('sources') or []): by_url[s.strip()].add(i)
shared={u:v for u,v in by_url.items() if len(v)>1}
def digest(u):
    markers=['/news/2026-','/briefings/','/day/2026-','zerodayfeed.com','/daily-threat-watch','/who-got-hacked/','/daily/2026-','/daily-briefing','/podcasts/','/veckobrev','/insights/attacks/','/archive/','/tlpclear-weekly','cisa.gov/news-events/alerts','known-exploited-vulnerabilities','known_exploited_vulnerabilities.json']
    return any(m in u for m in markers)
queue={(0,10),(1,9),(11,20),(12,22),(100,112),(115,139),(24,83),(49,68),(92,149),(121,134),(141,148),(151,165),(161,172),(168,179),(173,184)}
# candidate rule: same URL (single-article class) + same date + same category + (sector|country) overlap
cands=[]
for u,v in shared.items():
    if digest(u): continue
    ii=sorted(v)
    for a in ii:
        for b in ii:
            if a>=b: continue
            ra,rb=recs[a],recs[b]
            if ra['date']!=rb['date'] or ra['category']!=rb['category']: continue
            sa=set(ra.get('sector') or []); sb=set(rb.get('sector') or [])
            ca={str(x).lower() for x in (ra.get('countries') or [])}
            cb={str(x).lower() for x in (rb.get('countries') or [])}
            if (sa&sb) or (ca&cb):
                cands.append((a,b,u))
print('URL-axis candidates (single-article URL + same date + same cat + sector/country overlap):', len(cands))
known_prior={(96,109),(132,142),(126,136),(144,145),(112,113),(171,183),(63,78),(64,80),(2,3),(23,30),(29,30),(4,7),(16,17),(56,66),(62,67),(0,1),(76,77),(117,119),(120,123),(161,162),(164,165),(133,155),(175,189)}
for (a,b,u) in sorted(cands):
    tag=[]
    if (a,b) in queue: tag.append('IN-QUEUE')
    if (a,b) in known_prior: tag.append('PRIOR-CYCLE')
    print(f'  ({a:>3},{b:>3}) {" ".join(tag) or "*** UNADJUDICATED ***"}  {u[:70]}')
    print(f'         A: {recs[a]["title"][:78]}')
    print(f'         B: {recs[b]["title"][:78]}')
un=[(a,b) for (a,b,u) in cands if (a,b) not in queue and (a,b) not in known_prior]
print()
print('UNADJUDICATED by both queue and prior cycles:', sorted(un))
