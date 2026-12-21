#!/usr/bin/env python3
"""build-vulnmap.py — Sweden vulnerability-exposure map.

Builds an interactive Leaflet dashboard mapping potentially vulnerable
endpoints in Sweden, toggleable by sector zone (public / private / unknown).

Data layers:
  1. incidents  — Swedish security incidents from the lab threat dataset,
                  geocoded to city (title/summary match) or known org HQ.
  2. assets     — curated Swedish critical-infrastructure + major-endpoint
                  registry (airports, ports, nuclear plants, grid, universities,
                  agencies, municipalities, major companies). Coordinates are
                  approximate (city-level); sector classified by ownership/type.

Upgrade path: bin/shodan-se-fetch.py (needs a free Shodan API key) replaces the
curated asset layer with live internet-wide scan endpoints (IP/port/banner/version
-> CVE match). The dashboard consumes the same GeoJSON schema either way.

Outputs:
  ~/lab-archive/site/vulnmap.html          (self-contained dashboard)
  ~/lab-archive/site/data/vulnmap.geojson  (combined feature collection)

Stdlib only. No network required for the seed build.
"""
import json, os, re, sys, datetime, urllib.request

SITE = os.path.expanduser("~/lab-archive/site")
DATA_DIR = os.path.join(SITE, "data")
INCIDENTS = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")

# ---------------------------------------------------------------- geocoding
# Swedish city -> (lat, lon). Approximate, city-level.
CITY = {
    "stockholm": (59.3293, 18.0686), "göteborg": (57.7089, 11.9746),
    "goteborg": (57.7089, 11.9746), "malmö": (55.6050, 13.0038),
    "malmo": (55.6050, 13.0038), "uppsala": (59.8586, 17.6389),
    "linköping": (58.4109, 15.6216), "linkoping": (58.4109, 15.6216),
    "örebro": (59.2741, 15.2066), "orebro": (59.2741, 15.2066),
    "västerås": (59.6099, 16.5448), "vasteras": (59.6099, 16.5448),
    "lund": (55.7047, 13.1910), "helsingborg": (56.0465, 12.6945),
    "jönköping": (57.3613, 14.1562), "jonkoping": (57.3613, 14.1562),
    "norrköping": (58.5877, 16.1883), "norrkoping": (58.5877, 16.1883),
    "umeå": (63.8258, 20.2630), "umea": (63.8258, 20.2630),
    "sundsvall": (62.3908, 17.3069), "gävle": (60.6749, 17.1413),
    "gavle": (60.6749, 17.1413), "växjö": (56.8777, 14.8091),
    "vaxjo": (56.8777, 14.8091), "karlstad": (59.3793, 13.5036),
    "östersund": (63.1792, 14.6357), "ostersund": (63.1792, 14.6357),
    "borås": (57.7214, 12.9401), "boras": (57.7214, 12.9401),
    "karlskoga": (59.3245, 14.5213), "sjöbo": (55.6069, 13.8655),
    "sjobo": (55.6069, 13.8655), "oskarshamn": (57.2645, 16.4547),
    "nykvarn": (59.0771, 17.6145), "ale ": (55.6867, 13.1603),
    "älmhult": (56.5505, 14.1316), "almhult": (56.5505, 14.1316),
    "solna": (59.3666, 18.0210), "kista": (59.4066, 17.9640),
    "sundbyberg": (59.3666, 17.9884), "arlanda": (59.6519, 17.9186),
    "luleå": (65.5848, 22.1547), "lulea": (65.5848, 22.1547),
}

# Known org HQ geocodes for incidents that name an organisation, not a city.
ORG_GEO = {
    "atlas copco": ("Västerås", 59.6099, 16.5448),
    "ikea": ("Älmhult", 56.5505, 14.1316),
    "polismyndigheten": ("Stockholm", 59.3293, 18.0686),
    "polisen": ("Stockholm", 59.3293, 18.0686),
    "norce": ("Uppsala", 59.8586, 17.6389),
    "payex": ("Stockholm", 59.3293, 18.0686),
    "coop": ("Solna", 59.3666, 18.0210),
    "sas": ("Stockholm-Arlanda", 59.6519, 17.9186),
    "norr group": ("Malmö", 55.6050, 13.0038),
    "imy": ("Stockholm", 59.3293, 18.0686),
    "integritetsskyddsmyndigheten": ("Stockholm", 59.3293, 18.0686),
    "holy greens": ("Stockholm", 59.3293, 18.0686),
    "göta court of appeal": ("Jönköping", 57.3613, 14.1562),
    "göta hovrätt": ("Jönköping", 57.3613, 14.1562),
}


def _norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def geocode_incident(rec):
    """Return (place_label, lat, lon) or (None, None, None)."""
    txt = _norm((rec.get("title", "") or "") + " " + (rec.get("summary") or ""))
    # 1. explicit city in text
    for name, (lat, lon) in CITY.items():
        if re.search(r"\b" + re.escape(name.strip()) + r"\b", txt):
            return (name.strip().capitalize(), lat, lon)
    # 2. known org HQ
    for org, (place, lat, lon) in ORG_GEO.items():
        if org in txt:
            return (place, lat, lon)
    return (None, None, None)


def sector_zone(sector_val):
    """Map the dataset's sector vocabulary to a map zone."""
    if isinstance(sector_val, list):
        sector_val = " ".join(str(x) for x in sector_val)
    s = _norm(sector_val)
    if not s:
        return "unknown"
    pub_keys = ["public", "municipal", "kommun", "government", "justice",
                "police", "law enforcement", "education", "state", "region"]
    priv_keys = ["enterprise", "manufacturing", "retail", "industry", "industry",
                 "payments", "food service", "e-commerce", "transport",
                 "construction", "cosmetics", "cross-sector"]
    has_pub = any(k in s for k in pub_keys)
    has_priv = any(k in s for k in priv_keys)
    if has_pub and not has_priv:
        return "public"
    if has_priv and not has_pub:
        return "private"
    if has_pub and has_priv:
        return "mixed"
    return "unknown"


# ---------------------------------------------------------------- assets
# Curated Swedish critical-infrastructure + major-endpoint registry.
# (name, type, zone, city, lat, lon, note)
# zone: public | private | unknown. Coordinates approximate (city-level).
ASSETS = [
    # --- state / government / public broadcaster
    ("Riksdagen (Parliament)", "government", "public", "Stockholm", 59.3251, 18.0310, "National parliament; legislative endpoint."),
    ("Regeringskansliet", "government", "public", "Stockholm", 59.3293, 18.0686, "Government offices; central administration."),
    ("Utrikesdepartementet", "government", "public", "Stockholm", 59.3308, 18.0593, "Foreign ministry."),
    ("Polismyndigheten (HQ)", "law-enforcement", "public", "Stockholm", 59.3293, 18.0686, "National police; jaktregister system linked to a suspected ransomware incident (Dec 2026)."),
    ("Skatteverket", "agency", "public", "Sundbyberg", 59.3666, 17.9884, "Tax agency; large citizen-data estate."),
    ("Försäkringskassan", "agency", "public", "Stockholm", 59.3293, 18.0686, "Social insurance agency."),
    ("Kronofogden", "agency", "public", "Västerås", 59.6099, 16.5448, "Enforcement authority."),
    ("Domstolsverket", "agency", "public", "Växjö", 56.8777, 14.8091, "Courts administration."),
    ("Transportstyrelsen", "agency", "public", "Linköping", 58.4109, 15.6216, "Transport agency; vehicle/register systems."),
    ("Tillväxtverket", "agency", "public", "Stockholm", 59.3293, 18.0686, "Government agency."),
    ("Brottsförebyggande rådet (Brå)", "agency", "public", "Stockholm", 59.3293, 18.0686, "Crime-prevention agency."),
    ("Integritetsskyddsmyndigheten (IMY)", "agency", "public", "Stockholm", 59.3293, 18.0686, "Data-protection regulator; breach-notification surge Dec 2026."),
    ("Försvarsmakten", "defence", "public", "Stockholm", 59.3293, 18.0686, "Armed forces; Karlskoga (Bofors/Gefle) heritage site."),
    ("SVT", "broadcaster", "public", "Stockholm", 59.3293, 18.0686, "Public broadcaster."),
    ("Sveriges Radio", "broadcaster", "public", "Stockholm", 59.3293, 18.0686, "Public broadcaster."),
    # --- universities / research
    ("Kungliga Tekniska högskolan (KTH)", "university", "public", "Stockholm", 59.3490, 18.0710, "Research university."),
    ("Stockholms universitet", "university", "public", "Stockholm", 59.3666, 18.0593, "Research university."),
    ("Uppsala universitet", "university", "public", "Uppsala", 59.8586, 17.6389, "Research university."),
    ("Lunds universitet", "university", "public", "Lund", 55.7047, 13.1910, "Research university."),
    ("Göteborgs universitet", "university", "public", "Göteborg", 57.7089, 11.9746, "Research university."),
    ("Umeå universitet", "university", "public", "Umeå", 63.8258, 20.2630, "Research university."),
    ("Linköpings universitet", "university", "public", "Linköping", 58.4109, 15.6216, "Research university."),
    ("Luleå tekniska universitet", "university", "public", "Luleå", 65.5848, 22.1547, "Technical university."),
    ("Chalmers tekniska högskola", "university", "public", "Göteborg", 57.6889, 11.9746, "Technical university."),
    ("Karolinska Institutet", "university", "public", "Solna", 59.3490, 18.0210, "Medical university; hospital data."),
    # --- municipalities (public sector)
    ("Sundsvalls kommun", "municipality", "public", "Sundsvall", 62.3908, 17.3069, "Email-system intrusion Dec 2026; municipality unreachable."),
    ("Karlskoga kommun", "municipality", "public", "Karlskoga", 59.3245, 14.5213, "Insider data-access conviction upheld Dec 2026."),
    ("Sjöbo kommun", "municipality", "public", "Sjöbo", 55.6069, 13.8655, "Data intrusion under investigation Dec 2026."),
    ("Stockholms kommun", "municipality", "public", "Stockholm", 59.3293, 18.0686, "Capital municipality."),
    ("Göteborgs kommun", "municipality", "public", "Göteborg", 57.7089, 11.9746, "Largest municipal estate."),
    ("Malmö kommun", "municipality", "public", "Malmö", 55.6050, 13.0038, "Municipality."),
    ("Uppsala kommun", "municipality", "public", "Uppsala", 59.8586, 17.6389, "Municipality."),
    ("Oskarshamns kommun", "municipality", "public", "Oskarshamn", 57.2645, 16.4547, "Newsletter subscriber data possibly exposed Dec 2026."),
    ("Nykvarns kommun", "municipality", "public", "Nykvarn", 59.0771, 17.6145, "Ransomware in waste-management system Dec 2026; ransom demanded."),
    ("Ale kommun", "municipality", "public", "Ale", 55.6867, 13.1603, "School-taxi supplier (Cabonline) dataintrång Dec 2026."),
    # --- energy / grid / nuclear (critical infrastructure)
    ("Vattenfall", "energy", "public", "Stockholm", 59.3293, 18.0686, "State-owned energy; generation + distribution."),
    ("Svenska kraftnät", "grid-operator", "public", "Sundbyberg", 59.3666, 17.9884, "Transmission-grid operator (SPM)."),
    ("Forsmark nuclear plant", "nuclear", "public", "Forsmark", 60.4457, 17.9256, "Nuclear generation site (Vattenfall)."),
    ("Ringhals nuclear plant", "nuclear", "public", "Ringhals", 57.2669, 12.1772, "Nuclear generation site (Vattenfall)."),
    ("OKG (Oskarshamn nuclear)", "nuclear", "private", "Oskarshamn", 57.2645, 16.4547, "Nuclear generation site."),
    ("Fortum Sweden", "energy", "private", "Stockholm", 59.3293, 18.0686, "Energy utility."),
    ("E.ON Sweden", "energy", "private", "Stockholm", 59.3293, 18.0686, "Energy utility."),
    # --- transport (critical infrastructure)
    ("Arlanda (Swedavia)", "airport", "public", "Stockholm-Arlanda", 59.6519, 17.9186, "State-owned airport operator (Swedavia)."),
    ("Göteborg Landvetter (Swedavia)", "airport", "public", "Landvetter", 57.6628, 12.2924, "State-owned airport."),
    ("Malmö airport", "airport", "public", "Malmö", 55.5302, 13.3711, "Airport (Swedavia)."),
    ("Göteborgs hamn", "port", "private", "Göteborg", 57.7089, 11.9746, "Major container port."),
    ("Stockholms hamn", "port", "public", "Stockholm", 59.3293, 18.0686, "Municipal port operator."),
    ("PostNord", "logistics", "private", "Stockholm", 59.3293, 18.0686, "National postal/logistics."),
    ("Green Cargo", "rail-freight", "private", "Stockholm", 59.3293, 18.0686, "Freight rail operator."),
    ("Stena Line", "ferry", "private", "Göteborg", 57.7089, 11.9746, "Ro-paship ferry operator."),
    # --- telecom / ICT
    ("Ericsson", "telecom-ict", "private", "Kista", 59.4066, 17.9640, "Telecom equipment; 5G/core network."),
    ("Telia Company", "telecom", "private", "Stockholm", 59.3293, 18.0686, "Telecom operator."),
    ("Tele2", "telecom", "private", "Stockholm", 59.3293, 18.0686, "Telecom operator."),
    ("Telenor Sweden", "telecom", "private", "Stockholm", 59.3293, 18.0686, "Telecom operator."),
    # --- finance
    ("Nordea", "finance", "private", "Stockholm", 59.3293, 18.0686, "Universal bank."),
    ("Svenska Handelsbanken", "finance", "private", "Stockholm", 59.3293, 18.0686, "Universal bank."),
    ("Swedbank", "finance", "private", "Stockholm", 59.3293, 18.0686, "Bank."),
    ("SEB", "finance", "private", "Stockholm", 59.3293, 18.0686, "Bank."),
    ("Payex", "payments", "private", "Stockholm", 59.3293, 18.0686, "Payments provider; ~200k Coop Matkonto customers exposed Dec 2026."),
    # --- industry / manufacturing
    ("Atlas Copco", "manufacturing", "private", "Västerås", 59.6099, 16.5448, "Internet-facing applications disconnected worldwide Dec 2026 (ongoing incident)."),
    ("Saab", "defence-industry", "private", "Linköping", 58.4109, 15.6216, "Defence/aerospace; JAS, Gripen."),
    ("Sandvik", "industry", "private", "Stockholm", 59.3293, 18.0686, "Advanced materials / mining."),
    ("SKF", "manufacturing", "private", "Göteborg", 57.7089, 11.9746, "Bearings manufacturer."),
    ("ABB", "industry", "private", "Västerås", 59.6099, 16.5448, "Electrification/automation."),
    # --- retail / consumer
    ("IKEA (Ingka)", "retail", "private", "Älmhult", 56.5505, 14.1316, "Review-supplier (Yotpo) breach Dec 2026."),
    ("H & M", "retail", "private", "Vällingby", 59.3505, 17.9153, "Fast retail."),
    ("ICA MaxICA", "retail", "private", "Stockholm", 59.3293, 18.0686, "Largest grocery chain."),
    ("Coop Sweden", "retail", "private", "Solna", 59.3666, 18.0210, "Grocery cooperative; Matkonto exposure via Payex Dec 2026."),
    ("SAS (Scandinavian Airlines)", "aviation", "private", "Stockholm-Arlanda", 59.6519, 17.9186, "Flag carrier; Thegentlemen ransomware claim Dec 2026."),
    ("NORR Group", "construction", "private", "Malmö", 55.6050, 13.0038, "Construction; Thegentlemen claim Dec 2026."),
    ("Norce", "insure-tech", "private", "Uppsala", 59.8586, 17.6389, "Weather/insurance AI; AI-driven attack Dec 2026."),
    ("Caia Cosmetics", "retail", "private", "Stockholm", 59.3293, 18.0686, "Customer data exposed via review platform Dec 2026."),
    ("Holy Greens", "food-service", "private", "Stockholm", 59.3293, 18.0686, "Supplier breach exposed customer/order data Dec 2026."),
    # --- registry expansion 2026-12-21: national-transport + resource + research coverage (NIS2 sectors thin above)
    ("Trafikverket", "transport-agency", "public", "Borlänge", 60.4859, 15.4337, "National rail/road administrator; traffic-info and rail-system endpoints."),
    ("SJ AB", "rail", "public", "Stockholm", 59.3293, 18.0686, "State-owned national passenger rail operator."),
    ("SL (Storstockholms Lokaltrafik)", "transit", "public", "Stockholm", 59.3293, 18.0686, "Regional public-transit operator; travel-card data estate."),
    ("Västtrafik", "transit", "public", "Göteborg", 57.7089, 11.9746, "Regional public-transit operator (west Sweden)."),
    ("Öresundsbro Konsortiet", "infrastructure", "private", "Malmö", 55.6050, 13.0038, "Öresund bridge/tunnel consortium; Swedish-Danish fixed link."),
    ("Esrange / Swedish Space Corporation", "space", "public", "Kiruna", 67.8886, 21.0837, "Sounding-rocket range + space services; NIS2 space segment."),
    ("LKAB", "mining", "public", "Kiruna", 67.8558, 20.2254, "State-owned iron-ore producer; Kiruna/Gällivare operations."),
    ("SSAB", "steel", "private", "Stockholm", 59.3293, 18.0686, "Steel manufacturer; fossil-steel programs, large OT estate."),
    ("FOI (Totalforsvarsmyndigheten)", "defence-research", "public", "Stockholm", 59.3293, 18.0686, "Swedish defence research agency; cyber defence analysis."),
]


def load_sweden_incidents():
    recs = []
    if not os.path.exists(INCIDENTS):
        return recs
    with open(INCIDENTS) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            cs = [str(c).upper() for c in (r.get("countries") or [])]
            if "SWEDEN" in cs or "SE" in cs:
                recs.append(r)
    return recs


def fetch_sweden_border():
    """Sweden border GeoJSON for the tile-independent base outline.

    Fetched at build time (simple, public-domain source); cached to disk so
    later builds stay offline. Returns a compact FeatureCollection or None
    (the dashboard then simply omits the outline and relies on tiles).
    """
    cache = os.path.join(DATA_DIR, "sweden-border.geojson")
    if os.path.exists(cache):
        try:
            with open(cache) as f:
                return json.load(f)
        except Exception:
            pass
    urls = [
        "https://raw.githubusercontent.com/johan/world.geo.json/master/countries/SWE.geo.json",
        "https://cdn.jsdelivr.net/gh/johan/world.geo.json@master/countries/SWE.geo.json",
    ]
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "MakiseLab-vulnmap/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                j = json.loads(r.read().decode("utf-8", "replace"))
            if j.get("type") == "FeatureCollection" and j.get("features"):
                compact = {"type": "FeatureCollection", "features": [
                    {"type": "Feature", "geometry": f["geometry"], "properties": {}}
                    for f in j["features"] if f.get("geometry")
                ]}
                try:
                    os.makedirs(DATA_DIR, exist_ok=True)
                    with open(cache, "w") as f:
                        json.dump(compact, f, ensure_ascii=False)
                except Exception:
                    pass
                return compact
        except Exception:
            continue
    return None


def build():
    features = []
    # incidents
    inc_counts = {"public": 0, "private": 0, "mixed": 0, "unknown": 0}
    geocoded = 0
    for r in load_sweden_incidents():
        zone = sector_zone(r.get("sector"))
        inc_counts[zone] = inc_counts.get(zone, 0) + 1
        place, lat, lon = geocode_incident(r)
        if lat is not None:
            geocoded += 1
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat] if lat is not None else [15.0, 62.0]},
            "properties": {
                "layer": "incident",
                "name": (r.get("title") or "")[:120],
                "zone": zone,
                "place": place,
                "geocoded": lat is not None,
                "date": r.get("date"),
                "sector_raw": r.get("sector"),
                "cve_ids": r.get("cve_ids") or [],
                "summary": (r.get("summary") or "")[:300],
                "sources": r.get("sources") or [],
            },
        })
    # curated assets
    asst_counts = {"public": 0, "private": 0, "unknown": 0}
    for (name, typ, zone, city, lat, lon, note) in ASSETS:
        asst_counts[zone] = asst_counts.get(zone, 0) + 1
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {
                "layer": "asset",
                "name": name,
                "zone": zone,
                "type": typ,
                "place": city,
                "note": note,
                "approx": True,
            },
        })
    # live Shodan endpoints (present only after bin/shodan-se-fetch.py has run
    # with an API key); merged transparently so the dashboard picks them up.
    shodan_counts = {"public": 0, "private": 0, "unknown": 0}
    shodan_path = os.path.join(DATA_DIR, "vulnmap-shodan.geojson")
    shodan_total = 0
    if os.path.exists(shodan_path):
        try:
            with open(shodan_path) as f:
                sj = json.load(f)
            for feat in sj.get("features", []):
                features.append(feat)
                z = feat.get("properties", {}).get("zone", "unknown")
                shodan_counts[z] = shodan_counts.get(z, 0) + 1
                shodan_total += 1
            print(f"merged shodan layer: {shodan_total} live endpoints")
        except Exception as e:
            print(f"shodan merge skipped: {e}", file=sys.stderr)
    fc = {
        "type": "FeatureCollection",
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "incidents": {"total": sum(inc_counts.values()), "geocoded": geocoded, **inc_counts},
            "assets": {"total": sum(asst_counts.values()), **asst_counts},
            "shodan": {"total": shodan_total, **shodan_counts},
        },
        "features": features,
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, "vulnmap.geojson"), "w") as f:
        json.dump(fc, f, ensure_ascii=False, indent=1)
    print("geojson features:", len(features))
    print("counts:", json.dumps(fc["counts"], ensure_ascii=False))
    return fc


# ---------------------------------------------------------------- html
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Sweden Vulnerability-Exposure Map — Makise Lab</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  :root { --bg:#0d1117; --panel:#161b22; --border:#30363d; --text:#e6edf3; --muted:#8b949e;
          --pub:#4a9eff; --priv:#ff9f43; --unk:#8b949e; --mix:#a78bfa; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;
         background:var(--bg); color:var(--text); }
  #wrap { display:flex; height:100vh; }
  #side { width:340px; min-width:340px; background:var(--panel); border-right:1px solid var(--border);
          padding:16px; overflow-y:auto; }
  #map { flex:1; }
  /* narrow-screen pass (tier-3 item 3): stack sidebar above map instead of
     squeezing it to ~50px beside a fixed 340px column */
  @media (max-width:720px) {
    #wrap { flex-direction:column; height:auto; }
    #side { width:auto; min-width:0; border-right:none;
            border-bottom:1px solid var(--border); }
    #map { flex:none; height:62vh; min-height:400px; }
  }
  /* key-free dark basemap: invert OSM raster tiles for a dark look */
  #map .leaflet-tile { filter: invert(1) hue-rotate(180deg) brightness(0.82) saturate(0.6); }
  h1 { font-size:17px; margin:0 0 4px; }
  .sub { color:var(--muted); font-size:12px; margin:0 0 14px; line-height:1.5; }
  .panel { border:1px solid var(--border); border-radius:8px; padding:12px; margin-bottom:14px; }
  .panel h2 { font-size:13px; margin:0 0 10px; text-transform:uppercase; letter-spacing:.05em; color:var(--muted); }
  label.zone { display:flex; align-items:center; gap:8px; padding:6px 0; cursor:pointer; font-size:14px; }
  label.zone input { width:16px; height:16px; }
  .swatch { width:14px; height:14px; border-radius:50%; display:inline-block; }
  .count { margin-left:auto; color:var(--muted); font-size:12px; }
  .legend-row { display:flex; align-items:center; gap:8px; font-size:13px; padding:3px 0; }
  .note { font-size:11px; color:var(--muted); line-height:1.5; }
  .cve { font-family:ui-monospace,Menlo,monospace; font-size:11px; color:#79c0ff; }
  .leaflet-popup-content-wrapper, .leaflet-popup-tip { background:var(--panel); color:var(--text); }
  .leaflet-popup-content { font-size:13px; line-height:1.5; }
  .pop-name { font-weight:600; margin-bottom:4px; }
  .pop-meta { color:var(--muted); font-size:11px; margin-bottom:6px; }
  .pop-zone { display:inline-block; padding:1px 7px; border-radius:10px; font-size:11px; margin-bottom:6px; }
  .z-public { background:rgba(74,158,255,.2); color:var(--pub); }
  .z-private { background:rgba(255,159,67,.2); color:var(--priv); }
  .z-unknown { background:rgba(139,148,158,.2); color:var(--unk); }
  .z-mixed { background:rgba(167,139,250,.2); color:var(--mix); }
  a { color:#58a6ff; }
  .badge { display:inline-block; background:#21262d; border:1px solid var(--border); border-radius:6px;
           padding:2px 8px; font-size:11px; color:var(--muted); margin:2px 4px 2px 0; }
</style>
</head>
<body>
<div id="wrap">
  <div id="side">
    <h1>Sweden Vulnerability-Exposure Map</h1>
    <p class="sub" style="margin:0 0 10px">
      <a href="./index.html" style="color:var(--text)">&larr; Lab dashboard</a>
      &middot; <a href="https://github.com/makise-lab/sweden-vuln-map" style="color:var(--text)">repository</a></p>
    <p class="sub">Potentially vulnerable endpoints in Sweden, toggleable by sector zone.
       Seed data: lab threat-dataset incidents + curated critical-asset registry.
       Live internet-wide scan endpoints arrive when a Shodan API key is wired in.</p>

    <div class="panel">
      <h2>Zone toggle</h2>
      <label class="zone"><input type="checkbox" id="t-public" checked/>
        <span class="swatch" style="background:var(--pub)"></span> Public sector
        <span class="count" id="c-public"></span></label>
      <label class="zone"><input type="checkbox" id="t-private" checked/>
        <span class="swatch" style="background:var(--priv)"></span> Private sector
        <span class="count" id="c-private"></span></label>
      <label class="zone"><input type="checkbox" id="t-mixed" checked/>
        <span class="swatch" style="background:var(--mix)"></span> Mixed / cross-sector
        <span class="count" id="c-mixed"></span></label>
      <label class="zone"><input type="checkbox" id="t-unknown" checked/>
        <span class="swatch" style="background:var(--unk)"></span> Unclassified
        <span class="count" id="c-unknown"></span></label>
    </div>

    <div class="panel">
      <h2>Layer</h2>
      <label class="zone"><input type="checkbox" id="t-incidents" checked/>
        Incident locations <span class="count" id="c-inc"></span></label>
      <label class="zone"><input type="checkbox" id="t-assets" checked/>
        Critical-asset registry <span class="count" id="c-asst"></span></label>
      <label class="zone"><input type="checkbox" id="t-shodan" checked/>
        Live scans (Shodan) <span class="count" id="c-shodan"></span></label>
    </div>

    <div class="panel">
      <h2>Basemap</h2>
      <div class="note">OpenStreetMap raster tiles, dark-filtered (key-free). Sweden
        outlines and markers render as vectors regardless of tile availability.</div>
    </div>

    <div class="panel">
      <h2>Recent critical CVE context</h2>
      <div class="note">Swedish exposure is tied to the lab's KEV / threat-feed pipeline.
        Current high-attention items this week include the December Apache Tomcat
        vulnerability cluster and the CISA KEV additions tracked in
        <span class="cve">#vuln-watch</span>. Endpoints above are tagged to incidents
        where the dataset carries CVE identifiers.</div>
    </div>

    <div class="panel">
      <h2>Data &amp; method</h2>
      <div class="note">
        <span class="badge">incidents: lab threat dataset</span>
        <span class="badge">assets: curated registry</span>
        <span class="badge">coords: approximate</span><br/><br/>
        Coordinates are city-level approximations. Sector zone is classified by
        ownership/type (state, municipal, university, agency → public; company,
        bank, retailer, operator → private). This is a seed map, not a scan: live
        host/port/banner endpoints require a Shodan API key (free tier), after which
        <span class="cve">bin/shodan-se-fetch.py</span> refreshes the same GeoJSON.
      </div>
    </div>
  </div>
  <div id="map"></div>
</div>

<script>
const DATA = __GEOJSON__;

const ZONE_COLOR = { public:"#4a9eff", private:"#ff9f43", unknown:"#8b949e", mixed:"#a78bfa" };
const map = L.map("map").setView([63.0, 16.5], 5);

// Tile-independent base outline (Sweden) so the map stays readable even if
// every tile host blocks us. Embedded at build time; null if the fetch failed.
const SWE_BORDER = __SWE_BORDER__;
if (SWE_BORDER) {
  L.geoJSON(SWE_BORDER, {
    style: { color:"#79c0ff", weight:1.5, opacity:0.9, fillColor:"#388bfd", fillOpacity:0.10 },
    interactive: false
  }).addTo(map);
}

// Basemap: OpenStreetMap raster tiles, inverted for a dark look (key-free).
// Single source by request - no selector, no CartoDB/Wikimedia fallback.
// Outlines + markers are drawn as vectors, so they render even if tiles fail.
const tileLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
  subdomains: "abc",
  maxZoom: 19
});
tileLayer.addTo(map);

// Layout can change between desktop/narrow breakpoints (media query above)
// and on device rotation; keep Leaflet's tile grid in sync.
window.addEventListener("resize", function(){ map.invalidateSize(); });

const groups = { public:L.layerGroup(), private:L.layerGroup(), unknown:L.layerGroup(), mixed:L.layerGroup() };
Object.values(groups).forEach(g=>g.addTo(map));

function esc(s){ return String(s==null?"":s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c])); }

function popupHtml(p){
  let h = `<div class="pop-name">${esc(p.name)}</div>`;
  h += `<span class="pop-zone z-${p.zone}">${esc(p.zone)}</span>`;
  if(p.layer==="incident"){
    h += `<div class="pop-meta">${esc(p.date||"")} · ${esc(p.place||"location n/a")}</div>`;
    if(p.summary) h += `<div>${esc(p.summary)}</div>`;
    if(p.cve_ids && p.cve_ids.length) h += `<div style="margin-top:6px">`+p.cve_ids.map(c=>`<span class="cve">${esc(c)}</span>`).join(" ")+`</div>`;
    h += `<div class="pop-meta" style="margin-top:6px"><a href="./activity.html#f=all&q=${encodeURIComponent(p.name)}">view in threat board →</a></div>`;
    if(p.sources && p.sources.length) h += `<div class="pop-meta" style="margin-top:6px">source: ${esc(p.sources[0])}</div>`;
  } else {
    h += `<div class="pop-meta">${esc(p.type||"")} · ${esc(p.place||"")}${p.approx?" · approx":""}</div>`;
    if(p.note) h += `<div>${esc(p.note)}</div>`;
  }
  return h;
}

let markers = [];
DATA.features.forEach(f=>{
  const p = f.properties;
  const m = L.circleMarker([f.geometry.coordinates[1], f.geometry.coordinates[0]], {
    radius: p.layer==="asset" ? 6 : 7,
    color: ZONE_COLOR[p.zone]||ZONE_COLOR.unknown,
    weight:1.5, fillColor: ZONE_COLOR[p.zone]||ZONE_COLOR.unknown, fillOpacity:0.75
  });
  m.bindPopup(popupHtml(p), {maxWidth:320});
  m._zone = p.zone; m._layer = p.layer;
  m._name = String(p.name || "").toLowerCase();
  groups[p.zone].addLayer(m);
  markers.push(m);
});
(function focusFromHash(){
  var m2 = /^#t=([^&]+)/.exec(location.hash);
  if (!m2) return;
  var want;
  try { want = decodeURIComponent(m2[1]).toLowerCase().trim(); } catch (e) { return; }
  if (!want) return;
  var hit = null;
  for (var i = 0; i < markers.length; i++) {
    var nm = markers[i]._name || "";
    if (nm === want || (want.length > 20 && nm.slice(0, 60) === want.slice(0, 60))) { hit = markers[i]; break; }
  }
  if (!hit) return;
  map.setView(hit.getLatLng(), Math.max(map.getZoom(), 10));
  hit.openPopup();
})();

// counts
const cc = DATA.counts || {};
function setCount(id, v){ const el=document.getElementById(id); if(el) el.textContent = v; }
setCount("c-public", cc.assets?cc.assets.public:0);
setCount("c-private", cc.assets?cc.assets.private:0);
setCount("c-mixed", cc.incidents?cc.incidents.mixed:0);
setCount("c-unknown", cc.incidents?cc.incidents.unknown:0);
setCount("c-inc", cc.incidents?cc.incidents.total:0);
setCount("c-asst", cc.assets?cc.assets.total:0);
setCount("c-shodan", cc.shodan?cc.shodan.total:0);

// zone toggles - zoneOn is the source of truth for zone visibility
const zoneOn={public:true,private:true,mixed:true,unknown:true};
["public","private","mixed","unknown"].forEach(z=>{
  const cb=document.getElementById("t-"+z);
  cb.addEventListener("change",()=>{
    zoneOn[z]=cb.checked;
    cb.checked ? groups[z].addTo(map) : map.removeLayer(groups[z]);
    applyLayerFilter();
  });
});
// layer toggles (incidents vs assets) - filter markers by layer flag
function applyLayerFilter(){
  const showInc=document.getElementById("t-incidents").checked;
  const showAsst=document.getElementById("t-assets").checked;
  const shodanCb=document.getElementById("t-shodan");
  const showShodan=shodanCb?shodanCb.checked:true;
  markers.forEach(m=>{
    const inZone=zoneOn[m._zone];
    let want;
    if(m._layer==="incident") want = showInc&&inZone;
    else if(m._layer==="asset") want = showAsst&&inZone;
    else want = showShodan&&inZone;
    if(want && !groups[m._zone].hasLayer(m)) groups[m._zone].addLayer(m);
    if(!want && groups[m._zone].hasLayer(m)) groups[m._zone].removeLayer(m);
  });
}
document.getElementById("t-incidents").addEventListener("change",applyLayerFilter);
document.getElementById("t-assets").addEventListener("change",applyLayerFilter);
document.getElementById("t-shodan").addEventListener("change",applyLayerFilter);
</script>
</body>
</html>
"""


def write_html(fc):
    html = HTML.replace("__GEOJSON__", json.dumps(fc, ensure_ascii=False))
    border = fetch_sweden_border()
    html = html.replace("__SWE_BORDER__", json.dumps(border) if border else "null")
    out = os.path.join(SITE, "vulnmap.html")
    with open(out, "w") as f:
        f.write(html)
    print("html:", out, os.path.getsize(out), "bytes",
          "| border:", ("embedded" if border else "none"))


if __name__ == "__main__":
    fc = build()
    write_html(fc)