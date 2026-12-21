#!/usr/bin/env python3
"""build-vulnmap.py — Sweden vulnerability-exposure map.

Builds an interactive Leaflet dashboard answering two questions on one map:
  (a) where incidents HAVE happened in Sweden, and
  (b) which systems are POTENTIALLY vulnerable for the CVEs in focus.

Data layers:
  1. incidents  — Swedish security incidents from the lab threat dataset,
                  geocoded to a city (title/summary match, including Swedish
                  genitive forms like "Oskarshamns kommun") or a known org HQ.
                  Incidents with no resolvable single location are plotted as a
                  Sweden-wide marker ("Hela Sverige"), not a fake city dot.
  2. exposure   — in-focus product families (CVEs on the CISA KEV catalogue or
                  with EPSS >= 0.5), each with a Swedish internet-facing host
                  count broken down by city. Built by bin/vulnmap-focus.py from
                  Shodan host/count + facets=city (country:SE). These are
                  AGGREGATES, not individual host records — per-host banners
                  require a Shodan membership plan (the free OSS tier allows
                  counts and city facets only).
  3. assets     — curated Swedish critical-infrastructure + major-endpoint
                  registry (airports, ports, nuclear plants, grid, universities,
                  agencies, municipalities, major companies). Coordinates are
                  approximate (city-level); sector classified by ownership/type.
  4. shodan     — optional live per-host scan endpoints from bin/shodan-se-fetch.py
                  (currently empty on the OSS tier; merged when present).

The in-focus registry + exposure counts are produced by bin/vulnmap-focus.py and
written to site/data/vulnmap-focus.json; this builder merges that file if present.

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
    "caia cosmetics": ("Stockholm", 59.3293, 18.0686),
    "caia": ("Stockholm", 59.3293, 18.0686),
    "göta court of appeal": ("Jönköping", 57.3613, 14.1562),
    "göta hovrätt": ("Jönköping", 57.3613, 14.1562),
}


def _norm(s):
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def geocode_incident(rec):
    """Return (place_label, lat, lon, national) or (None, None, None, False).

    national=True means no single city could be resolved and the incident is
    best shown as a Sweden-wide marker (e.g. "still hitting ~130 chains").
    """
    txt = _norm((rec.get("title", "") or "") + " " + (rec.get("summary") or ""))
    # 1. explicit city in text. Swedish forms cities in the genitive with a
    #    trailing -s ("Oskarshamns kommun", "Nykvarns kommun", "Göteborgs hamn"),
    #    so allow an optional trailing s on the word-boundary match.
    for name, (lat, lon) in CITY.items():
        nm = name.strip()
        if not nm:
            continue
        if re.search(r"\b" + re.escape(nm) + r"s?\b", txt):
            return (nm.capitalize(), lat, lon, False)
    # 2. known org HQ
    for org, (place, lat, lon) in ORG_GEO.items():
        if org in txt:
            return (place, lat, lon, False)
    # 3. no location resolvable -> national-scale marker (caller labels it)
    return (None, None, None, True)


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
    # --- NIS2 health + water sectors + MSB (registry gap-fill 2026-12-21)
    ("Karolinska Universitetssjukhuset", "healthcare", "public", "Solna", 59.3490, 18.0210, "Region Stockholm acute hospital; EHR + imaging systems."),
    ("Sahlgrenska Universitetssjukhuset", "healthcare", "public", "Göteborg", 57.6930, 11.9860, "Västra Götaland region's largest hospital; patient data systems."),
    ("Skåne Universitetssjukhuset", "healthcare", "public", "Malmö", 55.6050, 13.0038, "Region Skåne main hospital; regional healthcare IT."),
    ("Akademiska Universitetssjukhuset", "healthcare", "public", "Uppsala", 59.8530, 17.6350, "Uppsala region main hospital; research hospital."),
    ("Linköpings Universitetssjukhuset", "healthcare", "public", "Linköping", 58.4109, 15.6216, "Region Östergötland main hospital."),
    ("Stockholm Vatten och Avfall", "water", "public", "Stockholm", 59.3293, 18.0686, "Municipal water + wastewater utility (NIS2 drinking-water sector)."),
    ("Göteborgs Stads Vatten", "water", "public", "Göteborg", 57.7089, 11.9746, "Municipal water utility; drinking water for Gothenburg."),
    ("MSB (Myndigheten för civilt beredskap)", "agency", "public", "Västerås", 59.6099, 16.5448, "Swedish Civil Contingencies Agency; national crisis preparedness, NIS2 supervisory role."),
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
    # --- registry gap-fill 2026-12-21: confirmed absent classes — data-center
    # operators, ccTLD registry, energy regulator/certification bodies. Each
    # entity verified against its own site 2026-12-21 (Netera dropped: Luleå
    # fiber market is Lunet/IT-Norrbotten/Telia/GlobalConnect, no Netera net).
    ("Internetstiftelsen", "domain-registry", "private", "Stockholm", 59.3293, 18.0686, "Independent foundation responsible for the .se ccTLD and operation of .nu; ISO 27001."),
    ("Equinix Stockholm", "data-center", "private", "Stockholm", 59.3293, 18.0686, "Colocation operator SK1–SK3; acquired Steno's Stockholm sites 2021."),
    ("Energimyndigheten", "energy-agency", "public", "Eskilstuna", 59.3666, 16.5082, "Swedish Energy Agency; elcertifikat system and Cesar efficiency registry."),
    ("Energimarknadsinspektionen", "regulator", "public", "Eskilstuna", 59.3666, 16.5082, "Electricity/gas market regulator; HQ Eskilstuna, Stockholm office."),
    ("Skellefteå Kraft", "utility", "public", "Skellefteå", 64.7502, 20.9528, "Municipal utility; elnät, fiber, and the Skellefteå data-center hub (Northvolt/EdgeConneX cluster)."),
    ("IT Norrbotten", "fiber-network", "public", "Luleå", 65.5848, 22.1547, "Region-owned open fiber network spanning Norrbotten and Västerbotten."),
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
    nat_n = 0
    # per-location fold (2026-12-21): incidents resolved to the same city share
    # ONE marker whose popup carries every incident for that location, so a city
    # never stacks duplicate dots (Sundsvall x2, Vasteras x2, Stockholm supplier
    # breaches stacked at the centroid). The record's zone/date/name stay honest
    # on every append: zone="mixed" when its incidents span sectors, date = most
    # recent incident (timeline anchor).
    locs = {}

    def get_loc(place, lat, lon):
        L = locs.get(place)
        if L is None:
            L = {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": {
                    "layer": "incident",
                    "name": place,
                    "zone": None,
                    "place": place,
                    "geocoded": True,
                    "national": False,
                    "date": None,
                    "incidents": [],
                },
            }
            locs[place] = L
            features.append(L)
        return L

    for r in load_sweden_incidents():
        zone = sector_zone(r.get("sector"))
        inc_counts[zone] = inc_counts.get(zone, 0) + 1
        place, lat, lon, nat = geocode_incident(r)
        is_nat = bool(nat)
        if not is_nat:
            geocoded += 1
        else:
            # no single city resolvable -> Sweden-wide marker, lightly jittered so
            # several national incidents do not stack on one pixel.
            nat_n += 1
            place = place or "Hela Sverige (national-scale)"
            lat, lon = 62.0 + (nat_n % 4) * 0.18, 15.0 + ((nat_n * 2) % 4) * 0.22
        inc_props = {
            "date": r.get("date"),
            "title": (r.get("title") or "")[:120],
            "zone": zone,
            "sector_raw": r.get("sector"),
            "cve_ids": r.get("cve_ids") or [],
            "summary": (r.get("summary") or "")[:300],
            "sources": r.get("sources") or [],
        }
        if is_nat:
            # national-scale incidents keep their own (lightly jittered) marker
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": {
                    "layer": "incident",
                    "name": inc_props["title"],
                    "zone": zone,
                    "place": place,
                    "geocoded": False,
                    "national": True,
                    "date": inc_props["date"],
                    "sector_raw": inc_props["sector_raw"],
                    "cve_ids": inc_props["cve_ids"],
                    "summary": inc_props["summary"],
                    "sources": inc_props["sources"],
                },
            })
        else:
            # city-resolved incidents fold into the per-location record so a
            # city renders as exactly ONE dot whose popup carries everything
            L = get_loc(place, lat, lon)
            L["properties"]["incidents"].append(inc_props)
            zones = sorted({i["zone"] for i in L["properties"]["incidents"] if i["zone"]})
            L["properties"]["zone"] = (
                zones[0] if len(zones) == 1 else ("mixed" if zones else "unknown")
            )
            dates = [i["date"] for i in L["properties"]["incidents"] if i["date"]]
            L["properties"]["date"] = max(dates) if dates else None
            L["properties"]["name"] = (
                place if len(L["properties"]["incidents"]) == 1
                else "%s \u2014 %d incidents" % (place, len(L["properties"]["incidents"]))
            )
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
    # in-focus exposure layer (city clusters from vulnmap-focus.py). One marker
    # per (product family, city) pair; count = Shodan host/count for that
    # product in Sweden, broken down by city. NOT individual host records —
    # per-host banners need a Shodan membership plan.
    focus_path = os.path.join(DATA_DIR, "vulnmap-focus.json")
    focus = None
    exp_families = 0
    exp_city_points = 0
    exp_sum_total = 0
    if os.path.exists(focus_path):
        try:
            with open(focus_path) as f:
                focus = json.load(f)
            for fam in focus.get("families", []):
                exp_families += 1
                exp_sum_total += fam.get("total_se") or 0
                colour = fam.get("colour", "#58a6ff")
                for c in fam.get("cities", []):
                    if c.get("lat") is None or c.get("lon") is None:
                        continue
                    exp_city_points += 1
                    features.append({
                        "type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [c["lon"], c["lat"]]},
                        "properties": {
                            "layer": "exposure",
                            "name": "%s — %s" % (fam.get("label", "?"), c.get("city", "?")),
                            "zone": "unknown",
                            "family": fam.get("family"),
                            "label": fam.get("label"),
                            "category": fam.get("category"),
                            "colour": colour,
                            "city": c.get("city"),
                            "count": c.get("count"),
                            "total_se": fam.get("total_se"),
                            "cves": fam.get("cves") or [],
                            "note": "Shodan host count (country:SE). Aggregate, not individual hosts.",
                        },
                    })
            print(f"merged focus exposure layer: {exp_families} families, "
                  f"{exp_city_points} city points")
        except Exception as e:
            print(f"focus merge skipped: {e}", file=sys.stderr)
    fc = {
        "type": "FeatureCollection",
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "incidents": {"total": sum(inc_counts.values()), "geocoded": geocoded,
                          "national": nat_n, **inc_counts},
            "assets": {"total": sum(asst_counts.values()), **asst_counts},
            "shodan": {"total": shodan_total, **shodan_counts},
            "exposure": {"families": exp_families, "city_points": exp_city_points,
                         "sum_family_totals": exp_sum_total},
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
  details.fam { border-top:1px solid var(--border); padding:7px 0; }
  details.fam summary { cursor:pointer; display:flex; align-items:center; gap:8px; font-size:13px; list-style:none; }
  details.fam summary::-webkit-details-marker { display:none; }
  details.fam summary::before { content:"\25B8"; color:var(--muted); font-size:11px; }
  details.fam[open] summary::before { content:"\25BE"; }
  details.fam .fam-body { padding:7px 0 2px 20px; }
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
  .potvuln { display:inline-block; background:rgba(210,153,34,.16); border:1px solid #d29922;
             color:#d29922; border-radius:6px; padding:1px 8px; font-size:11px;
             font-weight:600; letter-spacing:.03em; margin:2px 0 5px; }
  #win-presets { display:flex; gap:6px; margin-bottom:8px; }
  .wbtn { flex:1; background:#21262d; border:1px solid var(--border); color:var(--muted);
          border-radius:6px; padding:5px 0; font-size:12px; cursor:pointer; }
  .wbtn.active { background:#1f6feb; border-color:#1f6feb; color:#fff; }
  #timeline svg { width:100%; display:block; }
  #timeline .tl-bar { cursor:pointer; }
</style>
</head>
<body>
<div id="wrap">
  <div id="side">
    <h1>Sweden Vulnerability-Exposure Map</h1>
    <p class="sub" style="margin:0 0 10px">
      <a href="./index.html" style="color:var(--text)">&larr; Lab dashboard</a>
      &middot; <a href="https://github.com/makise-lab/sweden-vuln-map" style="color:var(--text)">repository</a></p>
    <p class="sub">Two questions, one map: <b>where incidents happened</b>, and
       <b>which potentially vulnerable systems are exposed</b> for the CVEs in focus.
       Incidents resolved to the same city fold into one marker; its popup lists them all.
       Incidents come from the lab threat dataset; exposure counts come from Shodan host
       counts per product family (country:SE). The free Shodan tier does not expose software
       versions, so a detected product family is classified <b>potentially vulnerable</b>
       rather than confirmed.</p>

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
      <h2>Layers</h2>
      <label class="zone"><input type="checkbox" id="t-incidents" checked/>
        Incidents that happened <span class="count" id="c-inc"></span></label>
      <label class="zone"><input type="checkbox" id="t-exposure" checked/>
        Potentially vulnerable (in-focus) <span class="count" id="c-exp"></span></label>
      <label class="zone"><input type="checkbox" id="t-assets" checked/>
        Critical-asset registry <span class="count" id="c-asst"></span></label>
      <label class="zone"><input type="checkbox" id="t-shodan" checked/>
        Shodan scan endpoints <span class="count" id="c-shodan"></span></label>
    </div>

    <div class="panel">
      <h2>Time window &middot; incidents</h2>
      <div class="note" style="margin-bottom:8px">
        Default view: <b>last 24 hours</b> of the dataset. Click a bar to go back in
        time; use the presets to widen. The timeline spans every dated incident.
      </div>
      <div id="win-presets">
        <button class="wbtn active" data-days="1" type="button">24h</button>
        <button class="wbtn" data-days="7" type="button">7d</button>
<button class="wbtn" data-days="0" type="button">All</button>
      </div>
      <div id="timeline"></div>
      <div class="note" id="win-label" style="margin-top:6px"></div>
    </div>

    <div class="panel">
      <h2>Basemap</h2>
      <div class="note">OpenStreetMap raster tiles, dark-filtered (key-free). Sweden
        outlines and markers render as vectors regardless of tile availability.</div>
    </div>

    <div class="panel">
      <h2>Vulnerabilities in focus</h2>
      <div class="note" id="focus-note">Loading focus registry…</div>
      <div id="focus-families"></div>
    </div>

    <div class="panel">
      <h2>Data &amp; method</h2>
      <div class="note">
        <span class="badge">incidents: lab threat dataset</span>
        <span class="badge">exposure: Shodan host counts</span>
        <span class="badge">assets: curated registry</span><br/><br/>
        <b>Incidents</b> are geocoded from the dataset (city mentioned in title/summary,
        including Swedish genitive forms like "Oskarshamns kommun", or a known org HQ).
        Incidents with no resolvable single location are shown as a Sweden-wide marker
        ("Hela Sverige"). <b>Exposure</b> counts are Shodan <span class="cve">host/count</span>
        totals per product family for <span class="cve">country:SE</span>, broken down by
        city — aggregates, not individual hosts (per-host banners need a Shodan membership
        plan; the free OSS tier allows counts + city facets). A detected family is therefore
        classified <b>potentially vulnerable</b> — the product (e.g. ASP.NET/.NET, IIS, Tomcat)
        is present, but the OSS tier does not expose versions, so a specific vulnerable version
        cannot be verified. A CVE is "in focus" if it is
        on the CISA KEV catalogue or has EPSS ≥ 0.5. Refresh exposure with
        <span class="cve">bin/vulnmap-focus.py</span> (cached 7 days).
      </div>
    </div>
  </div>
  <div id="map"></div>
</div>

<script>
const DATA = __GEOJSON__;
const FOCUS = __FOCUS__;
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
// Exposure markers live in their own group so they are controlled only by the
// #t-exposure toggle, not by the sector-zone toggles (a product family is not a
// sector zone; a Tomcat host could sit in any sector).
const exposureGroup = L.layerGroup();
exposureGroup.addTo(map);
// Folded city dots (one dot, many incidents) live in their own group too: zone
// toggles must not hide a dot whose OTHER incidents are still in a checked
// sector — their visibility is decided per-incident in applyLayerFilter.
const foldGroup = L.layerGroup();
foldGroup.addTo(map);

function esc(s){ return String(s==null?"":s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c])); }

function popupHtml(p){
  let h;
  if(p.layer==="exposure"){
    h = `<div class="pop-name">${esc(p.label)} &mdash; ${esc(p.city)}</div>`;
    h += `<div><span class="potvuln">&#9888; POTENTIALLY VULNERABLE</span></div>`;
    h += `<div class="pop-meta">${esc(p.category||"")} &middot; ${p.count!=null?p.count.toLocaleString():"?"} hosts in ${esc(p.city)}</div>`;
    h += `<div>National total (Sweden): <b>${p.total_se!=null?p.total_se.toLocaleString():"?"}</b> hosts</div>`;
    if(p.cves && p.cves.length) h += `<div style="margin-top:6px">in-focus CVEs: `+p.cves.map(c=>`<span class="cve">${esc(c)}</span>`).join(" ")+`</div>`;
    h += `<div class="pop-meta" style="margin-top:6px">Product family detected; version not confirmed (the Shodan OSS tier returns counts, not banners). Aggregate host count for country:SE, not individual hosts.</div>`;
    return h;
  }
  h = `<div class="pop-name">${esc(p.name)}</div>`;
  h += `<span class="pop-zone z-${p.zone}">${esc(p.zone)}</span>`;
  if(p.layer==="incident"){
    if(p.incidents && p.incidents.length){
      // folded city record: one dot per location, popup carries everything
      h += `<div class="pop-meta">${p.incidents.length} incident${p.incidents.length>1?"s":""} &middot; ${esc(p.place||"location")}</div>`;
      p.incidents.forEach(inc=>{
        h += `<div style="margin-top:8px;border-top:1px solid #30363d;padding-top:6px">`;
        h += `<span class="pop-zone z-${esc(inc.zone||"unknown")}">${esc(inc.zone||"?")}</span> <b>${esc(inc.date||"")}</b> &mdash; ${esc(inc.title||"")}`;
        if(inc.summary) h += `<div>${esc(inc.summary)}</div>`;
        if(inc.cve_ids && inc.cve_ids.length) h += `<div style="margin-top:4px">`+inc.cve_ids.map(c=>`<span class="cve">${esc(c)}</span>`).join(" ")+`</div>`;
        if(inc.sources && inc.sources.length) h += `<div class="pop-meta">source: ${esc(inc.sources[0])}</div>`;
        h += `</div>`;
      });
      h += `<div class="pop-meta" style="margin-top:6px"><a href="./activity.html#f=all&q=${encodeURIComponent(p.place||"")}">view in threat board &rarr;</a></div>`;
      return h;
    }
    if(p.national){
      h += `<div class="pop-meta">${esc(p.date||"")} &middot; national-scale (no single location)</div>`;
    } else {
      h += `<div class="pop-meta">${esc(p.date||"")} &middot; ${esc(p.place||"location n/a")}</div>`;
    }
    if(p.summary) h += `<div>${esc(p.summary)}</div>`;
    if(p.cve_ids && p.cve_ids.length) h += `<div style="margin-top:6px">`+p.cve_ids.map(c=>`<span class="cve">${esc(c)}</span>`).join(" ")+`</div>`;
    h += `<div class="pop-meta" style="margin-top:6px"><a href="./activity.html#f=all&q=${encodeURIComponent(p.name)}">view in threat board &rarr;</a></div>`;
    if(p.sources && p.sources.length) h += `<div class="pop-meta" style="margin-top:6px">source: ${esc(p.sources[0])}</div>`;
  } else {
    h += `<div class="pop-meta">${esc(p.type||"")} &middot; ${esc(p.place||"")}${p.approx?" &middot; approx":""}</div>`;
    if(p.note) h += `<div>${esc(p.note)}</div>`;
  }
  return h;
}

let markers = [];
DATA.features.forEach(f=>{
  const p = f.properties;
  const lat = f.geometry.coordinates[1], lon = f.geometry.coordinates[0];
  let m;
  if(p.layer==="exposure"){
    // bubble size scales with the (log) host count; colour identifies the family
    const r = Math.max(6, Math.min(22, 5 + Math.log10((p.count||1)+1)*3.5));
    m = L.circleMarker([lat, lon], {
      radius:r, color:p.colour||"#58a6ff", weight:1.5,
      fillColor:p.colour||"#58a6ff", fillOpacity:0.55
    });
  } else {
    const folded = p.layer==="incident" && p.incidents && p.incidents.length;
    m = L.circleMarker([lat, lon], {
      // folded multi-incident city dots get a slightly larger radius as a cue
      radius: p.layer==="asset" ? 6 : (folded && p.incidents.length>1 ? 9 : 7),
      color: ZONE_COLOR[p.zone]||ZONE_COLOR.unknown,
      weight:1.5, fillColor: ZONE_COLOR[p.zone]||ZONE_COLOR.unknown, fillOpacity:0.75
    });
  }
  m.bindPopup(popupHtml(p), {maxWidth:320});
  m._zone = p.zone || "unknown"; m._layer = p.layer;
  m._date = p.date || null;
  m._name = String(p.name || "").toLowerCase();
  // folded city records carry per-incident zone/date arrays so zone toggles and
  // the time window filter them honestly, per incident, not per dot
  if(p.layer==="incident" && p.incidents && p.incidents.length){
    m._inc = p.incidents;
    m._zones = Array.from(new Set(p.incidents.map(i=>i.zone).filter(Boolean)));
    m._dates = p.incidents.map(i=>i.date).filter(Boolean);
  } else { m._inc = null; m._zones = null; }
  if(p.layer==="exposure") exposureGroup.addLayer(m);
  else if(m._inc){
    // folded dots ride in foldGroup: zone toggles never touch them directly,
    // applyLayerFilter decides per-incident whether the dot stays visible
    foldGroup.addLayer(m);
  }
  else groups[p.zone].addLayer(m);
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
setCount("c-exp", cc.exposure?cc.exposure.city_points:0);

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
// layer toggles (incidents vs exposure vs assets vs shodan) - filter markers by layer flag
function applyLayerFilter(){
  const showInc=document.getElementById("t-incidents").checked;
  const showAsst=document.getElementById("t-assets").checked;
  const expCb=document.getElementById("t-exposure");
  const showExp=expCb?expCb.checked:true;
  const shodanCb=document.getElementById("t-shodan");
  const showShodan=shodanCb?shodanCb.checked:true;
  let incVisible=0;
  markers.forEach(m=>{
    if(m._layer==="exposure"){
      // exposure ignores sector-zone toggles
      if(showExp && !exposureGroup.hasLayer(m)) exposureGroup.addLayer(m);
      if(!showExp && exposureGroup.hasLayer(m)) exposureGroup.removeLayer(m);
      return;
    }
    if(m._layer==="incident" && m._inc){
      // folded city dot: visible while ANY of its incidents passes the zone and
      // time filters; the counter stays per-incident (honest dataset semantics)
      let vis=0;
      m._inc.forEach(inc=>{ if(zoneOn[inc.zone] && inWindow(inc.date)) vis++; });
      const want=showInc && vis>0;
      if(want) incVisible+=vis;
      if(want && !foldGroup.hasLayer(m)) foldGroup.addLayer(m);
      if(!want && foldGroup.hasLayer(m)) foldGroup.removeLayer(m);
      return;
    }
    const inZone=zoneOn[m._zone];
    const grp=groups[m._zone];
    let want;
    if(m._layer==="incident"){ want=showInc&&inZone&&inWindow(m._date); if(want) incVisible++; }
    else if(m._layer==="asset") want=showAsst&&inZone;
    else want=showShodan&&inZone;
    if(want && !grp.hasLayer(m)) grp.addLayer(m);
    if(!want && grp.hasLayer(m)) grp.removeLayer(m);
  });
  setCount("c-inc", incVisible);
}
document.getElementById("t-incidents").addEventListener("change",applyLayerFilter);
document.getElementById("t-assets").addEventListener("change",applyLayerFilter);
document.getElementById("t-shodan").addEventListener("change",applyLayerFilter);
document.getElementById("t-exposure").addEventListener("change",applyLayerFilter);

// Render the in-focus registry: one expandable row per product family with its
// Swedish host count, top cities, and the CVEs driving it. Data comes from
// vulnmap-focus.py via FOCUS.
(function renderFocus(){
  const note=document.getElementById("focus-note");
  const box=document.getElementById("focus-families");
  if(!note||!box) return;
  if(!FOCUS||!FOCUS.families){
    note.textContent="No focus data yet. Run bin/vulnmap-focus.py to build it.";
    return;
  }
  note.innerHTML="<b>"+(FOCUS.in_focus_count||0)+"</b> CVEs in focus (CISA KEV or EPSS &ge; 0.5), across <b>"+
    (FOCUS.families||[]).length+"</b> product families with Swedish exposure. Hosts are classified <b>potentially vulnerable</b>: the product family is detected, but the Shodan OSS tier does not expose software versions, so a specific vulnerable version cannot be confirmed. Counts are Shodan host totals for country:SE.";
  const fams=(FOCUS.families||[]).slice().sort((a,b)=>(b.total_se||0)-(a.total_se||0));
  box.innerHTML=fams.map(f=>{
    const cities=(f.cities||[]).slice(0,6).map(c=>esc(c.city)+" "+(c.count!=null?c.count.toLocaleString():"?")).join(" &middot; ");
    const cves=(f.cves||[]).map(c=>'<span class="cve">'+esc(c)+"</span>").join(" ");
    return '<details class="fam"><summary><span class="swatch" style="background:'+esc(f.colour)+'"></span>'+
      '<b>'+esc(f.label)+'</b><span class="count">'+(f.total_se!=null?f.total_se.toLocaleString():"?")+' hosts</span></summary>'+
      '<div class="fam-body"><div class="note">'+(cities||"no geocoded cities")+'</div>'+
      '<div style="margin-top:5px">'+cves+'</div></div></details>';
  }).join("");
})();
// ---- time window for the incident layer (default: last 24h of the dataset) ----
(function timeWindow(){
  window.inWindow=function(){ return true; };   // fallback: no dated data -> show
  const dates=new Set();
  DATA.features.forEach(f=>{ const p=f.properties;
    if(p.layer!=="incident") return;
    if(p.incidents&&p.incidents.length) p.incidents.forEach(i=>{ if(i.date) dates.add(i.date); });
    else if(p.date) dates.add(p.date); });
  const INC_DATES=Array.from(dates).sort();
  if(!INC_DATES.length) return;
  const MAX_DATE=INC_DATES[INC_DATES.length-1];
  function shiftDate(iso,days){
    const d=new Date(iso+"T00:00:00Z");
    d.setUTCDate(d.getUTCDate()-days);
    return d.toISOString().slice(0,10);
  }
  const win={ anchor:MAX_DATE, days:1 };
  function winRange(){
    if(!win.days) return [INC_DATES[0], INC_DATES[INC_DATES.length-1]];
    return [shiftDate(win.anchor, win.days-1), win.anchor];
  }
  window.inWindow=function(dateStr){
    if(!dateStr) return !win.days;
    const r=winRange();
    return dateStr>=r[0] && dateStr<=r[1];
  };
  function renderTimeline(){
    const box=document.getElementById("timeline");
    if(!box) return;
    const counts={}; INC_DATES.forEach(d=>counts[d]=0);
    DATA.features.forEach(f=>{ const p=f.properties;
      if(p.layer!=="incident") return;
      if(p.incidents&&p.incidents.length) p.incidents.forEach(i=>{ if(i.date&&counts[i.date]!=null) counts[i.date]++; });
      else if(p.date&&counts[p.date]!=null) counts[p.date]++; });
    const maxC=Math.max(1, ...INC_DATES.map(d=>counts[d]));
    const n=INC_DATES.length;
    const W=300,H=58,pad=3;
    const slot=(W-pad*2)/n;
    const bw=Math.max(3, slot-2);
    const r=winRange();
    let bars="";
    INC_DATES.forEach((d,i)=>{
      const x=pad+i*slot;
      const h=Math.round((counts[d]/maxC)*(H-16));
      const y=H-12-h;
      const inWin=d>=r[0]&&d<=r[1];
      const col=inWin?"#58a6ff":"#30363d";
      bars+='<rect class="tl-bar" data-date="'+d+'" x="'+x.toFixed(1)+'" y="'+y+
            '" width="'+bw.toFixed(1)+'" height="'+Math.max(h,counts[d]?2:0)+
            '" fill="'+col+'" rx="1"><title>'+d+": "+counts[d]+" incident(s)</title></rect>";
    });
    box.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" '+
      'style="width:100%;height:58px">'+bars+'</svg>';
    box.querySelectorAll(".tl-bar").forEach(rc=>{
      rc.addEventListener("click",function(){
        win.anchor=rc.getAttribute("data-date");
        if(!win.days) win.days=1;
        syncWinUI(); renderTimeline(); applyLayerFilter();
      });
    });
    const lbl=document.getElementById("win-label");
    if(lbl){
      const rr=winRange();
      let cnt=0;
      DATA.features.forEach(f=>{ const p=f.properties;
        if(p.layer!=="incident") return;
        if(p.incidents&&p.incidents.length) p.incidents.forEach(i=>{ if(inWindow(i.date)) cnt++; });
        else if(inWindow(p.date)) cnt++; });
      let prefix;
      if(win.days){
        prefix="Window "+rr[0]+" → "+rr[1]+(win.days===1?" (last 24h)":" ("+win.days+"d)")+": ";
      } else {
        prefix="All time: ";
      }
      lbl.textContent=prefix+cnt+" incident(s) shown.";
    }
  }
  function syncWinUI(){
    document.querySelectorAll("#win-presets .wbtn").forEach(b=>{
      b.classList.toggle("active", parseInt(b.getAttribute("data-days"),10)===win.days);
    });
  }
  document.querySelectorAll("#win-presets .wbtn").forEach(b=>{
    b.addEventListener("click",function(){
      win.days=parseInt(b.getAttribute("data-days"),10);
      win.anchor=MAX_DATE;
      syncWinUI(); renderTimeline(); applyLayerFilter();
    });
  });
  syncWinUI(); renderTimeline(); applyLayerFilter();
})();
</script>
</body>
</html>
"""


def write_html(fc):
    html = HTML.replace("__GEOJSON__", json.dumps(fc, ensure_ascii=False))
    border = fetch_sweden_border()
    html = html.replace("__SWE_BORDER__", json.dumps(border) if border else "null")
    focus_path = os.path.join(DATA_DIR, "vulnmap-focus.json")
    focus = None
    if os.path.exists(focus_path):
        try:
            with open(focus_path) as f:
                focus = json.load(f)
        except Exception:
            focus = None
    html = html.replace("__FOCUS__", json.dumps(focus, ensure_ascii=False) if focus else "null")
    out = os.path.join(SITE, "vulnmap.html")
    with open(out, "w") as f:
        f.write(html)
    print("html:", out, os.path.getsize(out), "bytes",
          "| border:", ("embedded" if border else "none"),
          "| focus:", ("embedded" if focus else "none"))


if __name__ == "__main__":
    fc = build()
    write_html(fc)