#!/usr/bin/env python3
"""vulnmap-focus.py — in-focus vulnerability registry + Swedish exposure via Shodan.

Builds the data the threatmap needs to answer "where are the potentially
vulnerable systems for the vulnerabilities we are tracking":

  1. IN-FOCUS REGISTRY  every CVE in the lab threat-dataset that is either on
     the CISA KEV catalogue or has EPSS >= 0.5, with vendor/product from KEV.
  2. EXPOSURE           for each product family tied to an in-focus CVE, the
     count of Swedish internet-facing hosts, broken down by city, via the
     Shodan host/count + facets=city endpoint (works on the free OSS tier;
     per-host banners need a membership plan).
  3. CACHING            results cached in state/shodan-cache.json with a TTL so
     repeated builds do not burn the free-tier query quota.

Output: ~/lab-archive/site/data/vulnmap-focus.json
Consumed by build-vulnmap.py (exposure layer).

Stdlib only. Key resolution matches shodan-se-fetch.py (--key > $SHODAN_API_KEY
> ~/.shodan_key); without a key the registry is still written and the exposure
counts are left null.
"""
import json, os, sys, time, datetime, urllib.parse, urllib.request

HOME = os.path.expanduser("~")
DS = os.path.join(HOME, ".hermes/cache/threat-dataset/incidents.jsonl")
EPSS = os.path.join(HOME, "lab-archive/state/epss-cache.json")
KEV_CANDIDATES = [
    os.path.join(HOME, ".hermes/cache/kev-watch/kev.json"),
    os.path.join(HOME, ".hermes/cache/scratch/kev.json"),
    os.path.join(HOME, "lab-recon/cache/kev.json"),
]
SITE_DATA = os.path.join(HOME, "lab-archive/site/data")
STATE = os.path.join(HOME, "lab-archive/state")
CACHE = os.path.join(STATE, "shodan-cache.json")
OUT = os.path.join(SITE_DATA, "vulnmap-focus.json")
UA = {"User-Agent": "MakiseLab-vulnmap/1.0"}
CACHE_TTL_H = 168  # re-query after 7 days

# ---------------------------------------------------------------- in-focus registry
def load_jsonl(p):
    return [json.loads(l) for l in open(p) if l.strip()]

def epss_val(v):
    if isinstance(v, dict):
        return v.get("epss", 0) or 0
    return v or 0

def load_kev():
    best, mt = None, -1
    for p in KEV_CANDIDATES:
        if os.path.exists(p) and os.path.getmtime(p) > mt:
            best, mt = p, os.path.getmtime(p)
    if not best:
        return {}
    d = json.load(open(best))
    return {v["cveID"]: v for v in d.get("vulnerabilities", [])}

def build_registry():
    recs = load_jsonl(DS)
    ds_cves = set()
    for r in recs:
        for c in (r.get("cve_ids") or []):
            ds_cves.add(c)
    epss = json.load(open(EPSS)) if os.path.exists(EPSS) else {}
    kev = load_kev()
    focus = {}
    for cve in sorted(ds_cves):
        k = kev.get(cve)
        e = epss_val(epss.get(cve, {}))
        if k or e >= 0.5:
            focus[cve] = {
                "cve": cve,
                "in_kev": bool(k),
                "epss": round(e, 4),
                "vendor": (k or {}).get("vendorProject"),
                "product": (k or {}).get("product"),
                "kev_date_added": (k or {}).get("dateAdded"),
            }
    return focus

# ---------------------------------------------------------------- product families
# family key -> (label, shodan_query, category, colour, [in-focus CVE ids])
# Queries verified to resolve non-zero in Sweden on the OSS tier (2026-12-21).
FAMILIES = {
    "tomcat":   ("Apache Tomcat", 'country:SE product:"Apache Tomcat"', "web-server", "#58a6ff",
                 ["CVE-2023-45648", "CVE-2026-145705", "CVE-2026-105519"]),
    "apache":   ("Apache httpd", 'country:SE product:"Apache httpd"', "web-server", "#58a6ff",
                 ["CVE-2024-38474"]),
    "iis":      ("Microsoft IIS", 'country:SE product:"Microsoft IIS"', "web-server", "#58a6ff",
                 ["CVE-2026-145705", "CVE-2026-105519", "CVE-2026-142748"]),
    "aspnet":   ("ASP.NET / .NET", 'country:SE http.component:"ASP.NET"', "web-framework", "#58a6ff",
                 ["CVE-2026-142748"]),
    "windows":  ("Windows", 'country:SE os:"Windows"', "operating-system", "#a371f7",
                 ["CVE-2026-105519", "CVE-2026-145705"]),
    "grafana":  ("Grafana", 'country:SE product:"Grafana"', "application", "#3fb950",
                 ["CVE-2025-4123"]),
    "nextjs":   ("Next.js", 'country:SE http.component:"Next.js"', "web-framework", "#58a6ff",
                 ["CVE-2025-29927"]),
    "cisco-asa":("Cisco ASA/FTD", 'country:SE product:"Cisco ASA"', "network", "#d29922",
                 ["CVE-2026-131524"]),
    "zyxel":    ("Zyxel", 'country:SE product:"Zyxel"', "network", "#d29922",
                 ["CVE-2022-0342"]),
    "paloalto": ("Palo Alto PAN-OS", 'country:SE org:"Palo Alto"', "network", "#d29922",
                 ["CVE-2026-0342"]),
    "sap":      ("SAP NetWeaver", 'country:SE product:"SAP NetWeaver"', "application", "#3fb950",
                 ["CVE-2026-120017"]),
    "barracuda":("Barracuda", 'country:SE product:"Barracuda"', "network", "#d29922",
                 ["CVE-2026-151754"]),
    "bigip":    ("F5 BIG-IP", 'country:SE product:"BIG-IP"', "network", "#d29922",
                 ["CVE-2026-41225", "CVE-2026-145717"]),
    "esxi":     ("VMware ESXi", 'country:SE product:"VMware ESXi"', "virtualisation", "#a371f7",
                 ["CVE-2023-20867"]),
    "filemaker":("FileMaker Server", 'country:SE product:"FileMaker"', "application", "#3fb950",
                 ["CVE-2026-86934"]),
    # --- 2026-12-21 tightening: 22 previously-unmapped in-focus CVEs assigned.
    # Queries verified non-zero in Sweden on the OSS tier (host/count + facets=city).
    # Raw-text quoted queries replace product: filters where product: returns 0.
    "vcenter":   ("VMware vCenter Server", 'country:SE "vCenter"', "virtualisation", "#a371f7",
                 ["CVE-2023-34048", "CVE-2026-123903"]),
    "drupal":    ("Drupal", 'country:SE http.component:"Drupal"', "web-framework", "#58a6ff",
                 ["CVE-2026-154269"]),
    "teamcity":  ("JetBrains TeamCity", 'country:SE "TeamCity"', "application", "#3fb950",
                 ["CVE-2026-136858"]),
    "onlyoffice":("ONLYOFFICE", 'country:SE "ONLYOFFICE"', "application", "#3fb950",
                 ["CVE-2026-142119"]),
    "vite":      ("Vite", 'country:SE product:"Vite"', "web-framework", "#58a6ff",
                 ["CVE-2026-140097"]),
    "veeam":     ("Veeam", 'country:SE "Veeam"', "application", "#3fb950",
                 ["CVE-2026-58072", "CVE-2026-58073"]),
    "argocd":    ("Argo CD", 'country:SE "Argo CD"', "application", "#3fb950",
                 ["CVE-2024-37152"]),
    "liferay":   ("Liferay Portal", 'country:SE http.component:"Liferay"', "application", "#3fb950",
                 ["CVE-2024-25608", "CVE-2025-4388", "CVE-2025-4576"]),
    "acronis":   ("Acronis Backup", 'country:SE "Acronis"', "application", "#3fb950",
                 ["CVE-2026-152070", "CVE-2026-152079"]),
    "micollab":  ("Mitel MiCollab", 'country:SE "MiCollab"', "application", "#3fb950",
                 ["CVE-2026-146857", "CVE-2026-146859", "CVE-2026-146868", "CVE-2026-146879",
                  "CVE-2026-146888", "CVE-2026-155111", "CVE-2026-155112", "CVE-2026-155117"]),
}
# Documented-unmappable in-focus CVEs (OSS-tier limits, probed 2026-12-21):
#   Apple x2 (product "Multiple Products", no single-product query)
#   Adobe Experience Manager, Chromium, ADOdb, FortiWeb/FortiManager (0 SE hosts, 2 query syntaxes)
#   PingFederate (1 host, below map threshold), F5 "AI Guardrails" (distinct from BIG-IP family)

# ---------------------------------------------------------------- Swedish city geocoding
CITY_COORDS = {
    "Stockholm": (59.3293, 18.0686), "Göteborg": (57.7089, 11.9746),
    "Gothenburg": (57.7089, 11.9746), "Malmö": (55.6050, 13.0038),
    "Uppsala": (59.8586, 17.6389), "Solna": (59.3611, 17.9931),
    "Linköping": (58.4108, 15.6214), "Linkoping": (58.4108, 15.6214),
    "Örebro": (59.2741, 15.2066), "Orebro": (59.2741, 15.2066),
    "Västerås": (59.6099, 16.5448), "Vasteras": (59.6099, 16.5448),
    "Helsingborg": (56.0465, 12.6944), "Jönköping": (57.3603, 14.1557),
    "Jonkoping": (57.3603, 14.1557), "Norrköping": (58.5877, 16.1924),
    "Norrkoping": (58.5877, 16.1924), "Lund": (55.7047, 13.1910),
    "Umeå": (63.8257, 20.2631), "Umea": (63.8257, 20.2631),
    "Gävle": (60.6749, 17.1413), "Gavle": (60.6749, 17.1413),
    "Växjö": (56.8777, 14.8091), "Vaxjo": (56.8777, 14.8091),
    "Borås": (57.7214, 12.9404), " Boras": (57.7214, 12.9404),
    "Sundsvall": (62.3908, 17.3069), "Karlstad": (59.4076, 13.5114),
    "Östersund": (63.1792, 14.6357), "Ostersund": (63.1792, 14.6357),
    "Falun": (60.6075, 15.6344), "Eskilstuna": (59.3667, 16.5083),
    "Trollhättan": (58.2842, 12.2882), "Trollhattan": (58.2842, 12.2882),
    "Luleå": (65.5848, 22.1567), "Lulea": (65.5848, 22.1567),
    "Skellefteå": (64.7502, 20.9534), "Skelleftea": (64.7502, 20.9534),
    "Sollentuna": (59.4344, 17.9489), "Huddinge": (59.2318, 17.9828),
    "Järfälla": (59.4139, 17.8728), "Jarfalla": (59.4139, 17.8728),
    "Nacka": (59.3139, 18.1564), "Kista": (59.4024, 17.9434),
    "Haninge": (59.1864, 17.9850), "Botkyrka": (59.2786, 17.8685),
    "Sundbyberg": (59.3589, 17.9843), "Kista": (59.4024, 17.9434),
    "Årjäng": (59.3486, 12.5197), "Falkenberg": (56.6397, 12.6423),
    "Nyköping": (58.7533, 16.9877), "Nykoping": (58.7533, 16.9877),
    "Katrineholm": (58.9953, 16.2094), "Strängnäs": (59.4164, 17.0379),
    "Strangnas": (59.4164, 17.0379), "Örebrö": (59.2741, 15.2066),
    "Köping": (59.5123, 16.0083), "Koping": (59.5123, 16.0083),
    "Sala": (59.9139, 16.6014), "Fagersta": (60.0053, 15.7947),
    "Avesta": (60.1358, 15.8847), "Ludvika": (60.1497, 15.3786),
    "Borlänge": (60.4859, 15.4337), "Borlange": (60.4859, 15.4337),
    "Mora": (60.9645, 15.2605), "Malung": (60.6833, 13.7167),
    "Torsby": (60.1347, 12.7071), "Sunne": (59.8423, 13.1611),
    "Kil": (59.8423, 12.9358), "Forshaga": (59.3667, 13.5167),
    "Grums": (59.3667, 13.5167), "Hammarö": (59.3667, 13.5167),
    "HAMMARO": (59.3667, 13.5167), "Värmland": (59.4076, 13.5114),
    "Piteå": (65.3167, 21.4810), "Pitea": (65.3167, 21.4810),
    "Kalix": (65.8539, 23.1417), "Överkalix": (66.1333, 22.5667),
    "Ängelholm": (56.2464, 12.8686), "Angelholm": (56.2464, 12.8686),
    "Hässleholm": (56.1433, 13.7667), "Hassleholm": (56.1433, 13.7667),
    "Landskrona": (55.8706, 12.8264), "Kristianstad": (56.0294, 14.1557),
    "Ystad": (55.4295, 13.8194), "Trelleborg": (55.4350, 13.1556),
    "Malmö": (55.6050, 13.0038), "Eslöv": (55.5056, 13.3039),
    "Eslod": (55.5056, 13.3039), "Staffanstorp": (55.6333, 13.2667),
    "Burlöv": (55.6667, 13.2333), "Lund": (55.7047, 13.1910),
}

def geocode_city(name):
    if not name:
        return None
    n = name.strip()
    if n in CITY_COORDS:
        return CITY_COORDS[n]
    # normalise: strip diacritics fallback, title-case match
    low = {k.lower(): v for k, v in CITY_COORDS.items()}
    if n.lower() in low:
        return low[n.lower()]
    return None

# ---------------------------------------------------------------- shodan
def get_key():
    for i, a in enumerate(sys.argv):
        if a == "--key" and i + 1 < len(sys.argv):
            return sys.argv[i + 1].strip()
        if a.startswith("--key="):
            return a.split("=", 1)[1].strip()
    k = os.environ.get("SHODAN_API_KEY", "").strip()
    if k:
        return k
    kf = os.path.join(HOME, ".shodan_key")
    if os.path.exists(kf):
        for line in open(kf):
            line = line.strip()
            if line and not line.startswith("#"):
                return line
    return None

def http_json(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

def load_cache():
    if os.path.exists(CACHE):
        try:
            return json.load(open(CACHE))
        except Exception:
            pass
    return {}

def save_cache(c):
    os.makedirs(STATE, exist_ok=True)
    tmp = CACHE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(c, f, indent=1)
    os.replace(tmp, CACHE)

def cache_fresh(entry):
    if not entry:
        return False
    age_h = (time.time() - entry.get("ts", 0)) / 3600.0
    return age_h < CACHE_TTL_H

def fetch_family(key, fam_key, query):
    """Return {total, cities:[{city,count,lat,lon}]} from host/count + facets=city."""
    cache = load_cache()
    ent = cache.get(fam_key)
    if cache_fresh(ent):
        return ent["data"], "cache"
    url = "https://api.shodan.io/shodan/host/count?" + urllib.parse.urlencode(
        {"key": key, "query": query, "facets": "city"})
    try:
        d = http_json(url)
    except Exception as e:
        print(f"  {fam_key}: query failed: {e}", file=sys.stderr)
        if ent:
            return ent["data"], "stale-cache"
        return {"total": None, "cities": []}, "error"
    total = d.get("total")
    cities = []
    for f in (d.get("facets", {}) or {}).get("city", []) or []:
        cname = f.get("value")
        cnt = f.get("count")
        if not cname or cnt is None:
            continue
        coord = geocode_city(cname)
        cities.append({"city": cname, "count": cnt,
                       "lat": coord[0] if coord else None,
                       "lon": coord[1] if coord else None})
    data = {"total": total, "cities": cities}
    cache[fam_key] = {"ts": time.time(), "data": data}
    save_cache(cache)
    return data, "live"

# ---------------------------------------------------------------- main
def main():
    key = get_key()
    focus = build_registry()
    print(f"in-focus CVEs: {len(focus)} (KEV or EPSS>=0.5)")

    families_out = []
    n_live = n_cache = n_err = 0
    for fam_key, (label, query, cat, colour, cves) in FAMILIES.items():
        if key:
            data, src = fetch_family(key, fam_key, query)
            if src == "live":
                n_live += 1
            elif src == "cache":
                n_cache += 1
            else:
                n_err += 1
        else:
            data = {"total": None, "cities": []}
            src = "no-key"
        total = data.get("total")
        cities = [c for c in data.get("cities", []) if c.get("lat") is not None]
        families_out.append({
            "family": fam_key, "label": label, "category": cat, "colour": colour,
            "query": query, "source": src,
            "total_se": total,
            "cities": cities[:8],
            "cves": cves,
        })
        print(f"  {fam_key:12s} total_se={total}  cities={len(cities)}  [{src}]")

    out = {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "shodan host/count + facets=city (country:SE); per-host banners need membership",
        "in_focus_count": len(focus),
        "focus_cves": sorted(focus.values(), key=lambda x: (-x["epss"], x["cve"])),
        "families": families_out,
        "city_geocoded": sum(1 for f in families_out for c in f["cities"] if c["lat"] is not None),
    }
    os.makedirs(SITE_DATA, exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"\nwrote {OUT}")
    print(f"families: {len(families_out)}  live:{n_live} cache:{n_cache} err:{n_err} no-key:{len(families_out)-n_live-n_cache-n_err}")
    print(f"in-focus CVEs: {len(focus)}  geocoded city points: {out['city_geocoded']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())