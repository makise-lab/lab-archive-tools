
import json
recs=[json.loads(l) for l in open('/home/makise/lab-archive/site/data/incidents.jsonl') if l.strip()]
def tok(s):
    return set(w.lower() for w in ''.join(c if c.isalnum() else ' ' for c in (s or '')).split())
def contain(a,b):
    ta,tb=tok(a),tok(b)
    return len(ta&tb)/min(len(ta),len(tb)) if ta and tb else 0.0
cands=[(96,109),(177,191),(132,142)]
for (a,b) in cands:
    ra,rb=recs[a],recs[b]
    c_title=contain(ra['title'],rb['title'])
    c_sum=contain(ra.get('summary'),rb.get('summary'))
    c_both=contain(ra['title']+' '+ra.get('summary',''), rb['title']+' '+rb.get('summary',''))
    same_url=set(ra['sources'])&set(rb['sources'])
    print(f'({a},{b}) title_contain={c_title:.3f} summary_contain={c_sum:.3f} combined={c_both:.3f} '
          f'same_date={ra["date"]==rb["date"]} same_cat={ra["category"]==rb["category"]} '
          f'same_url={bool(same_url)} sector_overlap={bool(set(ra.get("sector") or [])&set(rb.get("sector") or []))}')
    print(f'   A: {ra["title"]}')
    print(f'   B: {rb["title"]}')
    print(f'   Asum: {(ra.get("summary") or "")[:200]}')
    print(f'   Bsum: {(rb.get("summary") or "")[:200]}')
    print()
# aggregate class: shared-URL pairs by source type
import collections
by_url=collections.defaultdict(set)
for i,r in enumerate(recs):
    for s in (r.get('sources') or []): by_url[s.strip()].add(i)
digest_markers=('cisa.gov','protego.me','0daynews.com','thewarrecord.com','zerodayfeed.com','waterisac.org','cert.se','fmcybersecurity.com','namiq.io','appqora.com','therecord.media','buttondown.com','sanuvarghese.co.uk','thecyberwire.com','svt.se')
agg_urls=[u for u,v in by_url.items() if len(v)>1 and any(m in u for m in ('cisa.gov/sites','protego.me/news/','0daynews.com/briefings','thewarrecord.com/cyber-war/day','zerodayfeed.com','waterisac.org/tlpclear','cert.se/2026/12/ncsc','fmcybersecurity.com/en/insights','namiq.io/insights/daily','appqora.com/news/who-got','buttondown.com/SecurityIntel','sanuvarghese.co.uk/daily','thecyberwire.com/podcasts'))]
article_urls=[u for u,v in by_url.items() if len(v)>1 and u not in agg_urls]
print('shared-URL count total:', sum(1 for v in by_url.values() if len(v)>1))
print('  digest/feed/aggregator class:', len(agg_urls))
print('  article class:', len(article_urls))
for u in article_urls: print('   ARTICLE', sorted(by_url[u]), u[:100])
