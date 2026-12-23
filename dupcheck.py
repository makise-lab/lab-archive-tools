
import json, collections
rows=[json.loads(l) for l in open('/home/hermes/lab-archive/data/aggregates.jsonl')]
c=collections.Counter((r['source'],r['table'],r['variable_code'],r['period_start'],r['record_type']) for r in rows)
dups=[(k,v) for k,v in c.items() if v>1]
print('dup keys:', len(dups))
for k,v in dups[:10]: print(v, k)
# are any ei?
ei_dups=[k for k,v in dups if k[0]=='ei']
print('ei dup keys:', ei_dups)
