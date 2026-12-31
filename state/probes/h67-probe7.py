
import json, collections
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
n=len(recs)
by_url=collections.defaultdict(set)
for i,r in enumerate(recs):
    for s in (r.get('sources') or []): by_url[s.strip()].add(i)
shared={u:v for u,v in by_url.items() if len(v)>1}

# classify each shared URL: digest/feed page (N unrelated events) vs alert page (N CVE records of one announcement)
def classify(u, idxs):
    if 'cisa.gov/news-events/alerts' in u or 'known-exploited-vulnerabilities' in u or u.endswith('known_exploited_vulnerabilities.json'):
        return 'kev-alert-fanout'
    markers=['/news/2026-','/briefings/','/day/2026-','zerodayfeed.com','/daily-threat-watch','/who-got-hacked/','/daily/2026-','/daily-briefing','/podcasts/','/veckobrev','/insights/attacks/','/archive/','/tlpclear-weekly']
    if any(m in u for m in markers): return 'digest-page'
    return 'single-article'

cls=collections.Counter()
pairs_by_cls=collections.Counter()
recs_in=collections.Counter()
for u,v in shared.items():
    c=classify(u,sorted(v)); cls[c]+=1
    ii=sorted(v); k=len(ii)
    pairs_by_cls[c]+= k*(k-1)//2
    for i in ii: recs_in[c]+=1
print('shared-URL classes:', dict(cls))
print('pair counts by class:', dict(pairs_by_cls))
print('records touched by class (may double count):', dict(recs_in))
print()
tot_pairs=sum(len(v)*(len(v)-1)//2 for v in shared.values())
print('total same-URL pairs:', tot_pairs)
print('  digest/kev fanout share: %.1f%%' % (100.0*(tot_pairs-pairs_by_cls['single-article'])/tot_pairs))
print()
# how many records carry >=1 source URL that is shared with an UNRELATED-category record
unrel=0
for u,v in shared.items():
    ii=sorted(v)
    cats={recs[i]['category'] for i in ii}
    if len(cats)>1:
        for i in ii: unrel+=1
print('records whose source URL is shared across DIFFERENT categories:', unrel)
print()
# the operative claim: source-URL is a BATCH anchor, not a record identity anchor
print('== identity-anchor verdict inputs ==')
print(f'  shared URLs: {len(shared)} / {len(by_url)} distinct URLs ({100.0*len(shared)/len(by_url):.1f}%)')
print(f'  of those, digest-or-KEV-fanout pages: {cls["digest-page"]+cls["kev-alert-fanout"]} ({100.0*(cls["digest-page"]+cls["kev-alert-fanout"])/len(shared):.1f}%)')
print(f'  => a naive "same source URL => duplicate" rule would fire on {tot_pairs} pairs,')
print(f'     of which only the single-article class ({pairs_by_cls["single-article"]} pairs) is dup-candidate.')
