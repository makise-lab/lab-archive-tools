#!/usr/bin/env python3
"""enrich-epss.py — refresh the EPSS cache for every CVE in the dataset.

EPSS (FIRST) = probability a CVE is exploited in the wild in the next 30
days. It is the exploitation-probability signal CVSS lacks, and the
keystone join for the TI-platform rubric. Kept in a cache (not written to
the canonical dataset) because EPSS re-scores daily — the dataset stays
stable, the builder joins the cache at build time.

- Collects unique cve_ids from the dataset.
- Loads state/epss-cache.json; refetches entries missing or older than
  the TTL (default 20h — EPSS re-scores ~daily).
- Batched queries (<=100 CVEs/request) with retry + backoff.
- Atomic cache write; graceful on network failure (keeps old cache).

Usage: enrich-epss.py [--dataset PATH] [--cache PATH] [--ttl-hours N]
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

DATASET = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
CACHE = os.path.expanduser("~/lab-archive/state/epss-cache.json")
API = "https://api.first.org/data/v1/epss"


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def cve_ids(dataset):
    ids = set()
    with open(dataset, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            for c in (r.get("cve_ids") or []):
                if isinstance(c, str) and c.startswith("CVE-"):
                    ids.add(c)
    return sorted(ids)


def fetch_batch(cves):
    """Return {cve: {epss, percentile, date}} for one batch (<=100)."""
    q = urllib.parse.urlencode({"cve": ",".join(cves)})
    req = urllib.request.Request(API + "?" + q, headers={"User-Agent": "lab-archive/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read())
    out = {}
    for d in body.get("data", []):
        try:
            out[d["cve"]] = {
                "epss": float(d["epss"]),
                "percentile": float(d.get("percentile", 0) or 0),
                "date": d.get("date", ""),
            }
        except (KeyError, ValueError, TypeError):
            continue
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default=DATASET)
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--ttl-hours", type=float, default=20.0)
    a = ap.parse_args()

    ids = cve_ids(a.dataset)
    if not ids:
        print("no CVE ids in dataset — nothing to fetch")
        return 0

    cache = load_json(a.cache, {})
    now = time.time()
    ttl = a.ttl_hours * 3600
    stale = [c for c in ids
             if c not in cache or (now - cache[c].get("_fetched", 0)) > ttl]

    print("dataset CVEs: %d | cached: %d | to fetch: %d"
          % (len(ids), len([c for c in ids if c in cache]), len(stale)))
    if not stale:
        print("cache fresh — no fetch")
        return 0

    fetched = 0
    errors = 0
    for i in range(0, len(stale), 100):
        chunk = stale[i:i + 100]
        attempt = 0
        while attempt < 3:
            try:
                got = fetch_batch(chunk)
                for cve, rec in got.items():
                    rec["_fetched"] = now
                    cache[cve] = rec
                    fetched += 1
                break
            except Exception as e:  # noqa: BLE001 — report and back off
                attempt += 1
                errors += 1
                if attempt == 3:
                    print("batch %d failed after 3 tries: %s" % (i // 100, e))
                else:
                    time.sleep(2 * attempt)

    tmp = a.cache + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
    os.replace(tmp, a.cache)
    print("fetched/updated: %d | cache size: %d | errors: %d"
          % (fetched, len(cache), errors))
    return 0


if __name__ == "__main__":
    sys.exit(main())