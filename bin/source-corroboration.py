#!/usr/bin/env python3
"""source-corroboration.py — distinct-domain corroboration census for incidents.jsonl.

Stdlib only. Read-only. Reports how many INDEPENDENT publisher domains stand
behind each record (distinct netloc count), the pseudo-multi-source class
(multi-URL but single-domain records), and vendor-blog mention counts.
Memo: proposals/source-corroboration-census-2026-12-24.md

Usage: source-corroboration.py [--json] [path-to-incidents.jsonl]
Exit 0 always (info line for build-archive.py; never gates).
"""
import json
import sys
from collections import Counter
from urllib.parse import urlparse

CANDIDATES = [
    "/home/makise/.hermes/cache/threat-dataset/incidents.jsonl",
    "/home/hermes/lab-archive/data/incidents.jsonl",
    "/home/hermes/lab-archive/site/data/incidents.jsonl",
]

# vendor/security-blog domains observed in corpus (memo finding 4); used for
# an informational mention count only, not a classification claim.
VENDOR_DOMAINS = {
    "protego.me", "appqora.com", "namiq.io", "uspasecurity.com",
    "blog.zaramis.se", "cybersixt.com", "threatmap24.com",
    "breachticker.com", "isitahack.com", "cyberattacktracker.com",
    "fmcybersecurity.com", "zerodayfeed.com",
}


def load(path=None):
    cands = [path] if path else CANDIDATES
    for p in cands:
        try:
            with open(p, encoding="utf-8") as f:
                return p, [json.loads(l) for l in f if l.strip()]
        except FileNotFoundError:
            continue
    sys.exit("no incidents.jsonl found in " + " / ".join(cands))


def domains_of(rec):
    out = []
    for u in rec.get("sources") or []:
        if isinstance(u, str) and u.startswith("http"):
            try:
                d = urlparse(u).netloc.lower()
            except ValueError:
                continue
            if d:
                out.append(d)
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    path, recs = load(args[0] if args else None)
    dist = Counter()
    pseudo = []
    vendor = 0
    dom_total = Counter()
    for i, r in enumerate(recs):
        ds = domains_of(r)
        dist[len(set(ds))] += 1
        if len(ds) > 1 and len(set(ds)) == 1:
            pseudo.append((i, r.get("date"), ds[0]))
        for d in ds:
            dom_total[d] += 1
            if d in VENDOR_DOMAINS:
                vendor += 1
    n = len(recs)
    single = dist.get(1, 0)
    if as_json:
        print(json.dumps({
            "path": path, "records": n,
            "distinct_domain_distribution": dict(sorted(dist.items())),
            "single_domain": single,
            "pseudo_multi_source": [list(p) for p in pseudo],
            "vendor_blog_mentions": vendor,
            "distinct_domains": len(dom_total),
        }, indent=1))
        return 0
    print("CORROBORATION census: %d records, %d distinct domains, %d URL mentions"
          % (n, len(dom_total), sum(dom_total.values())))
    print("  distinct-domain distribution: %s"
          % ", ".join("%d-dom:%d" % (k, v) for k, v in sorted(dist.items())))
    print("  single-publisher share: %d/%d (%.0f%%); pseudo-multi (multi-URL "
          "single-domain): %d %s"
          % (single, n, 100.0 * single / n if n else 0, len(pseudo),
             [p[0] for p in pseudo]))
    print("  vendor-blog mentions: %d" % vendor)
    return 0


if __name__ == "__main__":
    sys.exit(main())