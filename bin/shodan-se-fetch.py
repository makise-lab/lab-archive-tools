#!/usr/bin/env python3
"""shodan-se-fetch.py — live Swedish endpoint scan via the Shodan API.

Upgrade path for the vulnerability-exposure map. Replaces/augments the curated
asset layer in build-vulnmap.py with real internet-wide scan endpoints
(IP / port / banner / product / version) for hosts located in Sweden.

Key handling (in order):
  1. --key *** CLI argument
  2. $SHODAN_API_KEY environment variable
  3. ~/.shodan_key file (first non-empty line)
Without a key the script prints free-tier signup instructions and exits 0
(so it is safe to leave in a cron/tick loop); the dashboard simply keeps
showing the seed layers.

Free tier note: 100 queries/month, search results paginated 100/page. The
queries below are kept few and targeted to stay inside the free quota.

Sector zone is classified heuristically from organisation / hostname strings
(kommun, universitet, rio, region, ... -> public; company/bank/retail ->
private). This is a best-effort label, not an authoritative registry.

Output: ~/lab-archive/site/data/vulnmap-shodan.geojson
build-vulnmap.py merges that file automatically when present.

Stdlib only.
"""
import json, os, re, sys, urllib.parse, urllib.request, datetime

SITE_DATA = os.path.expanduser("~/lab-archive/site/data")
OUT = os.path.join(SITE_DATA, "vulnmap-shodan.geojson")
UA = {"User-Agent": "MakiseLab-vulnmap/1.0"}

# Indicative product-family -> CVE mapping. Conservative: only pairs we hold
# from the lab's KEV / threat-feed data. Empty list => tag with no CVE.
CVE_KB = {
    "tomcat": ["CVE-2026-145705", "CVE-2026-105519"],          # IIS2Bleed / IIS bypass cluster
    "iis": ["CVE-2026-145705", "CVE-2026-105519"],
    "microsoft-iis": ["CVE-2026-145705", "CVE-2026-105519"],
    "next.js": ["CVE-2025-29927"],
    "veeam": ["CVE-2026-58072", "CVE-2026-58073"],
    "fortiweb": ["CVE-2026-142383"],
    "big-ip": ["CVE-2026-41225"],
    "netweaver": ["CVE-2026-120017"],
    "barracuda": ["CVE-2026-151754"],
}

# Targeted searches: few, high-value, free-tier friendly.
QUERIES = [
    'country:SE port:22,80,443,3389,8080',          # common exposed services
    'country:SE product:"Apache Tomcat"',
    'country:SE product:"nginx"',
    'country:SE product:"OpenSSH"',
    'country:SE net:"telia" OR net:"bahnhof" OR net:"sweden"',  # backbone-ish
]

PUBLIC_KEYS = ["kommun", "komun", "universitet", "university", "högskola",
               "hogskola", "region", "riksidrott", "skatte", "försäkringskassan",
               "forsakringskassan", "polismyndigheten", "domstol", "riksdag",
               "regeringskansliet", "verk", "myndighet", ".se (stat)", "län"]
PRIVATE_KEYS = ["ab ", "aktiebolag", "bank", "forsakring", "insurance", "consult",
                "tech", "solutions", "group", "holding", "retail", "handel"]


def get_key():
    for i, a in enumerate(sys.argv):
        if a == "--key" and i + 1 < len(sys.argv):
            return sys.argv[i + 1].strip()
        if a.startswith("--key="):
            return a.split("=", 1)[1].strip()
    k = os.environ.get("SHODAN_API_KEY", "").strip()
    if k:
        return k
    kf = os.path.expanduser("~/.shodan_key")
    if os.path.exists(kf):
        with open(kf) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    return line
    return None


def http_json(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def classify_zone(org, hostnames):
    blob = ((org or "") + " " + " ".join(hostnames or [])).lower()
    if any(k in blob for k in PUBLIC_KEYS):
        return "public"
    if any(k in blob for k in PRIVATE_KEYS):
        return "private"
    return "unknown"


def match_cves(products):
    """Return indicative CVE ids matching any product family present."""
    blob = " ".join((p or "") for p in products).lower()
    hits = []
    for fam, cves in CVE_KB.items():
        if fam in blob:
            for c in cves:
                if c not in hits:
                    hits.append(c)
    return hits


def fetch_search(key, query, pages=1):
    """Shodan search API; returns list of banner dicts (paginated)."""
    out = []
    base = "https://api.shodan.io/shodan/host/search"
    for page in range(1, pages + 1):
        q = urllib.parse.urlencode({"key": key, "query": query, "page": str(page)})
        try:
            data = http_json(base + "?" + q)
        except Exception as e:
            print(f"  query failed ({query!r} p{page}): {e}", file=sys.stderr)
            break
        out.extend(data.get("matches") or [])
        total = data.get("total", 0)
        if page * 100 >= total:
            break
    return out


def main():
    key = get_key()
    if not key:
        print("No Shodan API key found.")
        print("  Free signup: https://account.shodan.io/register  (100 queries/month)")
        print("  Then either:")
        print("    export SHODAN_API_KEY=***")
        print("    echo '<key>' > ~/.shodan_key")
        print("    python3 bin/shodan-se-fetch.py --key <key>")
        print("Dashboard keeps showing seed layers until a key is provided.")
        return 0

    print("Shodan key found; querying Swedish endpoints (free-tier friendly)...")
    by_ip = {}
    for q in QUERIES:
        print(f"  query: {q}")
        for m in fetch_search(key, q, pages=1):
            ip = m.get("ip_str")
            if not ip:
                continue
            rec = by_ip.setdefault(ip, {
                "ip": ip, "ports": set(), "products": [], "org": m.get("org"),
                "isp": m.get("isp"), "lat": m.get("latitude"), "lon": m.get("longitude"),
                "hostnames": set(), "city": m.get("city"),
            })
            if m.get("port"):
                rec["ports"].add(m["port"])
            prod = (m.get("product") or "").strip()
            ver = (m.get("version") or "").strip()
            if prod:
                rec["products"].append(prod + (" " + ver if ver else ""))
            for h in (m.get("hostnames") or []):
                rec["hostnames"].add(h)
            if not rec["org"] and m.get("org"):
                rec["org"] = m.get("org")
            if rec["lat"] is None and m.get("latitude") is not None:
                rec["lat"], rec["lon"] = m.get("latitude"), m.get("longitude")

    hosts = [r for r in by_ip.values() if r["lat"] is not None and r["lon"] is not None]
    print(f"  unique hosts with geo: {len(hosts)} (of {len(by_ip)} total)")

    features = []
    zones = {"public": 0, "private": 0, "unknown": 0}
    for r in hosts:
        zone = classify_zone(r["org"], list(r["hostnames"]))
        zones[zone] += 1
        cves = match_cves(r["products"])
        name = r["org"] or (sorted(r["hostnames"])[0] if r["hostnames"] else r["ip"])
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
            "properties": {
                "layer": "shodan",
                "name": name[:120],
                "zone": zone,
                "ip": r["ip"],
                "city": r["city"],
                "ports": sorted(r["ports"]),
                "products": r["products"][:6],
                "cve_ids": cves,
                "approx": True,
                "heuristic_zone": True,
            },
        })

    fc = {
        "type": "FeatureCollection",
        "source": "shodan",
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {"total": len(features), **zones},
        "features": features,
    }
    os.makedirs(SITE_DATA, exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(fc, f, ensure_ascii=False, indent=1)
    print(f"wrote {OUT} ({len(features)} live endpoints)")
    print("zones:", json.dumps(zones))
    print("Re-run bin/build-vulnmap.py to merge live endpoints into the dashboard.")
    return 0


if __name__ == "__main__":
    sys.exit(main())