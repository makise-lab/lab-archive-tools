#!/usr/bin/env python3
"""enrich-vulnrichment.py — refresh the CISA Vulnrichment cache for every CVE
in the dataset.

CISA Vulnrichment is published as the CISA-ADP container inside each CVE's
record and answers the BOD 22-04/26-04 questions per CVE via SSVC decision
points — Exploitation, Automatable, Technical Impact — plus KEV-addition
status. Source: the CVE Services API (cveawg.mitre.org), the canonical feed
behind cvelistV5 (vulnrichment.cisa.gov itself is not reliably reachable).

Kept in a cache (state/vulnrichment-cache.json), not written to the canonical
dataset — CISA updates Vulnrichment continuously; the dataset stays stable and
the builder joins the cache at build time.

- Collects unique cve_ids from the dataset.
- Loads state/vulnrichment-cache.json; refetches entries missing or older
  than the TTL (default 20h — CISA refreshes Vulnrichment, not daily).
- One GET per CVE with retry + backoff; HTTP 404 is cached as a miss record
  and re-checked when the TTL expires.
- Atomic cache write; graceful on network failure (keeps old cache).

Usage: enrich-vulnrichment.py [--dataset PATH] [--cache PATH] [--ttl-hours N]
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

DATASET = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
CACHE = os.path.expanduser("~/lab-archive/state/vulnrichment-cache.json")
API = "https://cveawg.mitre.org/api/cve/"

SSVC_KEYS = {
    "Exploitation": "exploitation",
    "Automatable": "automatable",
    "Technical Impact": "technical_impact",
}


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


def extract(record):
    """Pull the CISA-ADP Vulnrichment payload out of a CVE record.

    Returns None when the record carries no CISA-ADP container.
    """
    adps = [a for a in (record.get("containers", {}).get("adp") or [])
            if (a.get("providerMetadata") or {}).get("shortName") == "CISA-ADP"]
    if not adps:
        return None
    out = {"updated": ""}
    for a in adps:
        out["updated"] = max(out["updated"],
                             (a.get("providerMetadata") or {}).get("dateUpdated", ""))
        for m in (a.get("metrics") or []):
            other = m.get("other") or {}
            if other.get("type") == "ssvc":
                content = other.get("content") or {}
                opts = {}
                for opt in (content.get("options") or []):
                    if isinstance(opt, dict):
                        for k, v in opt.items():
                            if k in SSVC_KEYS:
                                opts[SSVC_KEYS[k]] = v
                if opts:
                    out["ssvc"] = opts
                    out["ssvc_ts"] = content.get("timestamp", "")
            elif other.get("type") == "kev":
                content = other.get("content") or {}
                kev = {"reference": content.get("reference", "")}
                if content.get("dateAdded"):
                    kev["dateAdded"] = content["dateAdded"]
                out["kev"] = kev
        # CISA-quoted CVSS (when the ADP container carries one)
        for m in (a.get("metrics") or []):
            for key in ("cvssV3_1", "cvssV4_0", "cvssV3_0"):
                cv = m.get(key)
                if isinstance(cv, dict) and cv.get("baseScore") is not None:
                    try:
                        out["cvss_cisa"] = float(cv["baseScore"])
                    except (TypeError, ValueError):
                        pass
                    break
    return out


def fetch_one(cve):
    """Return the extracted Vulnrichment payload, or None on HTTP 404.

    Raises on transient errors so the caller can retry/backoff.
    """
    req = urllib.request.Request(API + cve, headers={"User-Agent": "lab-archive/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            record = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return extract(record)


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
    missed = 0
    errors = 0
    for i, cve in enumerate(stale):
        attempt = 0
        while True:
            try:
                got = fetch_one(cve)
                rec = got if got is not None else {"miss": True}
                if got is None:
                    missed += 1
                rec["_fetched"] = now
                cache[cve] = rec
                fetched += 1
                break
            except Exception as e:  # noqa: BLE001 — report and back off
                attempt += 1
                errors += 1
                if attempt >= 3:
                    print("%s failed after 3 tries: %s" % (cve, e))
                    break
                time.sleep(2 * attempt)
        if i < len(stale) - 1:
            time.sleep(0.15)  # be polite to the public API

    tmp = a.cache + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1, sort_keys=True)
    os.replace(tmp, a.cache)
    print("fetched/updated: %d (404 misses: %d) | cache size: %d | errors: %d"
          % (fetched, missed, len(cache), errors))
    return 0


if __name__ == "__main__":
    sys.exit(main())