#!/usr/bin/env python3
"""source-stats.py — aggregate source domains, CVE ids and actors from incidents.jsonl.

Stdlib only. Read-only. Usage: source-stats.py [path-to-incidents.jsonl]
Default path: /home/hermes/lab-archive/data/incidents.jsonl (falls back to site/data).
"""
import json
import sys
from collections import Counter
from urllib.parse import urlparse

CANDIDATES = [
    "/home/hermes/lab-archive/data/incidents.jsonl",
    "/home/hermes/lab-archive/site/data/incidents.jsonl",
]


def load(path=None):
    if path:
        cands = [path]
    else:
        cands = CANDIDATES
    for p in cands:
        try:
            with open(p, encoding="utf-8") as f:
                return p, [json.loads(l) for l in f if l.strip()]
        except FileNotFoundError:
            continue
    sys.exit("no incidents.jsonl found in " + " / ".join(cands))


def main():
    path, recs = load(sys.argv[1] if len(sys.argv) > 1 else None)
    doms, cves, actors, cats = Counter(), Counter(), Counter(), Counter()
    for r in recs:
        for s in r.get("sources") or []:
            if isinstance(s, str) and s.startswith("http"):
                d = urlparse(s).netloc.lower()
                if d:
                    doms[d] += 1
        for c in r.get("cve_ids") or []:
            cves[c] += 1
        for a in r.get("actors") or []:
            actors[str(a)] += 1
        cats[str(r.get("category"))] += 1

    print(f"# source-stats  ({path}, {len(recs)} records)")
    print(f"\n## source domains ({sum(doms.values())} links)")
    for d, n in doms.most_common():
        print(f"{n:3d}  {d}")
    print(f"\n## cve_ids ({len(cves)} distinct)")
    for c, n in cves.most_common():
        print(f"{n:3d}  {c}")
    print(f"\n## actors ({len(actors)} distinct)")
    for a, n in actors.most_common():
        print(f"{n:3d}  {a}")
    print(f"\n## categories")
    for c, n in cats.most_common():
        print(f"{n:3d}  {c}")


if __name__ == "__main__":
    main()
