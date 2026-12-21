#!/usr/bin/env python3
"""build-dashboard.py — Makise Lab Threat Board (public main page).

Builds a self-contained dark dashboard that aggregates:
  1. the lab threat dataset (incidents.jsonl, append-only),
  2. the CISA KEV catalog (live fetch, local-cache fallback),
  3. the actor alias table (actors.json),
  4. vulnmap statistics (vulnmap.geojson).

Static HTML: no JS framework, no API keys, no trackers. Works from
GitHub Pages (https), the lab LAN server (http) and file://.

Outputs:
  ~/lab-archive/site/dashboard.html   (synced to the Pages repo as index.html)

Stdlib only.
"""
import json, os, re, sys, html, datetime, urllib.request, collections
from urllib.parse import quote

HOME = os.path.expanduser("~")
SITE = os.path.join(HOME, "lab-archive", "site")
OUT = os.path.join(SITE, "dashboard.html")

INCIDENT_CANDIDATES = [
    os.path.join(HOME, ".hermes/cache/threat-dataset/incidents.jsonl"),
    os.path.join(SITE, "data", "incidents.jsonl"),
]
ACTORS_PATH = os.path.join(SITE, "data", "actors.json")
GEOJSON_PATH = os.path.join(SITE, "data", "vulnmap.geojson")
SNAPSHOT_PATH = os.path.join(HOME, "lab-archive", "state", "last-snapshot.json")
WATCHLIST_PATH = os.path.join(HOME, "lab-archive", "state", "watchlist.json")
EPSS_CACHE_PATH = os.path.join(HOME, "lab-archive", "state", "epss-cache.json")
VR_CACHE_PATH = os.path.join(HOME, "lab-archive", "state", "vulnrichment-cache.json")
KEV_CANDIDATES = [
    os.path.join(HOME, ".hermes/cache/scratch/kev.json"),
    os.path.join(HOME, "lab-recon", "cache", "kev.json"),
]
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
REPO_URL = "https://github.com/makise-lab/sweden-vuln-map"
NVD_URL = "https://nvd.nist.gov/vuln/detail/"

CATS = ["sweden", "government", "vuln"]
CAT_LABEL = {"sweden": "Sweden", "government": "Government", "vuln": "Vulnerability"}
CAT_COLOR = {"sweden": "#3fb950", "government": "#58a6ff", "vuln": "#d29922"}


def pick_newest(paths):
    best, mtime = None, -1.0
    for p in paths:
        if os.path.exists(p) and os.path.getmtime(p) > mtime:
            best, mtime = p, os.path.getmtime(p)
    return best, mtime


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def fetch_kev():
    """Best-effort live CISA KEV fetch; falls back to the newest local copy."""
    try:
        req = urllib.request.Request(
            KEV_URL, headers={"User-Agent": "MakiseLab-ThreatBoard/1.0"})
        with urllib.request.urlopen(req, timeout=25) as r:
            data = json.loads(r.read().decode("utf-8"))
        if data.get("vulnerabilities"):
            return data, {"mode": "live", "at": utc_now()}
        sys.stderr.write("kev: live fetch returned no vulnerabilities; using cache\n")
    except Exception as e:
        sys.stderr.write("kev: live fetch failed (%s); using cache\n" % e)
    p, mt = pick_newest(KEV_CANDIDATES)
    if p is None:
        sys.exit("error: no KEV source available (live fetch failed, no cache)")
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    at = datetime.datetime.fromtimestamp(
        mt, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return data, {"mode": "cache", "path": p, "at": at}


def as_list(v):
    """Dataset fields are inconsistently typed (str vs list) - normalise."""
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x) for x in v if x is not None and str(x).strip()]
    s = str(v).strip()
    return [s] if s else []


def load_incidents():
    p, _ = pick_newest(INCIDENT_CANDIDATES)
    if p is None:
        sys.exit("error: no incidents.jsonl found")
    rows, bad = [], 0
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            for k in ("actors", "countries", "sector", "cve_ids", "sources"):
                r[k] = as_list(r.get(k))
            for k in ("date", "category", "title", "summary"):
                r[k] = str(r.get(k, ""))
            rows.append(r)
    if bad:
        sys.stderr.write("warning: skipped %d malformed line(s) in %s\n" % (bad, p))
    rows.sort(key=lambda r: (r.get("date", ""), r.get("title", "")), reverse=True)
    return rows, p


def esc(s):
    return html.escape(str(s), quote=True)


# ------------------------------------------------------------------ chart SVG
def _list_html(items, cap=10):
    out = []
    for x in items[:cap]:
        out.append("<li>%s</li>" % x)
    if len(items) > cap:
        out.append("<li class='muted'>+ %d more</li>" % (len(items) - cap))
    return "<ul style='margin:4px 0;padding-left:18px'>%s</ul>" % "".join(out)


BUILD_HISTORY_PATH = os.path.join(HOME, "lab-archive", "state",
                                  "build-history.jsonl")


def read_build_history(limit=200):
    """Last `limit` build-history rows (oldest first). [] on any failure."""
    try:
        with open(BUILD_HISTORY_PATH) as f:
            rows = [json.loads(x) for x in f if x.strip()]
    except (OSError, ValueError):
        return []
    return rows[-limit:]


def append_build_history(metrics):
    """Append one metrics row; keep the file bounded (last 4000 rows).

    Rewrites atomically via .tmp + os.replace. History is nice-to-have:
    any OSError is swallowed so the build never fails over it.
    """
    try:
        os.makedirs(os.path.dirname(BUILD_HISTORY_PATH), exist_ok=True)
        rows = read_build_history(limit=4000)
        rows.append(metrics)
        tmp = BUILD_HISTORY_PATH + ".tmp"
        with open(tmp, "w") as f:
            for row in rows:
                f.write(json.dumps(row, sort_keys=True) + "\n")
        os.replace(tmp, BUILD_HISTORY_PATH)
    except OSError:
        pass


def trend_svg(rows):
    """Inline-SVG exposure trend (mean + max) from build-history rows.

    Dark-theme, matches the board palette; no external assets. Fewer than
    two recorded builds renders a 'collecting' note instead of a chart.
    """
    W, H = 660, 150
    L, R, T, B = 36, 12, 20, 24
    rows = [r for r in rows if isinstance(r, dict)
            and r.get("exp_mean") is not None]
    n = len(rows)
    if n < 2:
        return ('<p class="muted" style="padding:6px 0">Collecting &mdash; '
                '%d build%s recorded; the trend line appears after the next '
                'build. One point is appended per dashboard build.</p>'
                % (n, "" if n == 1 else "s"))
    rows = rows[-168:]
    n = len(rows)
    means = [float(r.get("exp_mean") or 0) for r in rows]
    maxes = [float(r.get("exp_max") or 0) for r in rows]
    ymax = max(max(maxes, default=0), max(means, default=0), 1.0)
    ymax = -(-ymax // 2) * 2          # round up to an even number

    def X(i):
        return L + i * (W - L - R) / (n - 1)

    def Y(v):
        return T + (1.0 - v / ymax) * (H - T - B)

    def poly(vals, color):
        pts = " ".join("%.1f,%.1f" % (X(i), Y(v)) for i, v in enumerate(vals))
        return ('<polyline points="%s" fill="none" stroke="%s" '
                'stroke-width="2"/>' % (pts, color))

    out = ['<svg viewBox="0 0 %d %d" width="100%%" height="%d" '
           'role="img" aria-label="Exposure trend">' % (W, H, H)]
    for frac in (0.0, 0.5, 1.0):                       # gridlines + labels
        v = ymax * frac
        yy = Y(v)
        out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" '
                   'stroke="#21262d" stroke-width="1"/>' % (L, yy, W - R, yy))
        out.append('<text x="%d" y="%.1f" text-anchor="end" font-size="10" '
                   'fill="#8b949e">%.0f</text>' % (L - 5, yy + 3, v))
    out.append(poly(maxes, "#d29922"))
    out.append(poly(means, "#58a6ff"))
    for vals, color in ((maxes, "#d29922"), (means, "#58a6ff")):
        out.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>'
                   % (X(n - 1), Y(vals[-1]), color))
    out.append('<text x="%d" y="12" font-size="10" fill="#58a6ff">'
               '\u2014 mean exposure</text>' % L)
    out.append('<text x="%d" y="12" font-size="10" fill="#d29922">'
               '\u2014 max exposure</text>' % (L + 105))
    out.append('<text x="%d" y="12" font-size="10" fill="#8b949e" '
               'text-anchor="end">%d builds &middot; %s &rarr; %s</text>'
               % (W - R, n, esc(rows[0].get("ts", "?")[:16]),
                  esc(rows[-1].get("ts", "?")[:16])))
    out.append('<text x="%d" y="%d" font-size="10" fill="#8b949e">%s</text>'
               % (L, H - 8, esc(rows[0].get("ts", "?")[:16])))
    out.append('<text x="%d" y="%d" font-size="10" fill="#8b949e" '
               'text-anchor="end">%s</text>'
               % (W - R, H - 8, esc(rows[-1].get("ts", "?")[:16])))
    out.append('</svg>')
    return "".join(out)


def compute_diff(incidents, in_kev, geo, prev, now):
    """Diff current build against the previous snapshot; return (diff, snapshot)."""
    cur_inc = [{"k": "%s|%s" % (r.get("date", ""), r.get("title", "")),
                "date": r.get("date", ""), "title": r.get("title", ""),
                "cat": r.get("category", ""),
                "cn": sorted({norm_country(x) for x in r.get("countries", [])}),
                "cve": r.get("cve_ids", []),
                "act": sorted({a.lower() for a in r.get("actors", [])})}
               for r in incidents]
    assets = set()
    for f in (geo or {}).get("features", []) or []:
        p = f.get("properties", {}) or {}
        if p.get("layer") == "asset" and p.get("name"):
            assets.add(p["name"])
    snapshot = {"at": now, "incidents": cur_inc,
                "kev": sorted(set(in_kev)), "assets": sorted(assets)}
    if not isinstance(prev, dict) or not isinstance(prev.get("incidents"), list):
        return {"first": True, "prev_at": None}, snapshot
    prev_keys = set(x.get("k", "") for x in prev["incidents"] if isinstance(x, dict))
    diff = {"first": False, "prev_at": prev.get("at"),
            "new_incidents": [x for x in cur_inc if x["k"] not in prev_keys],
            "new_kev": sorted(set(snapshot["kev"]) - set(prev.get("kev") or [])),
            "new_assets": sorted(assets - set(prev.get("assets") or []))}
    return diff, snapshot


def changed_html(diff):
    if diff.get("first"):
        return ("First tracked build — the next daily rebuild starts reporting "
                "what changed.")
    ni = diff.get("new_incidents") or []
    nk = diff.get("new_kev") or []
    na = diff.get("new_assets") or []
    if not (ni or nk or na):
        return "No changes since the previous build."
    parts = []
    if ni:
        parts.append(
            "<div style='margin-top:6px'><strong>%d new incident%s</strong></div>"
            % (len(ni), "" if len(ni) == 1 else "s")
            + _list_html([esc("%s — %s" % (x["date"], x["title"][:90]))
                          for x in ni]))
    if nk:
        parts.append(
            "<div style='margin-top:6px'><strong>%d newly KEV-listed CVE%s"
            "</strong></div>" % (len(nk), "" if len(nk) == 1 else "s")
            + _list_html([esc(c) for c in nk]))
    if na:
        parts.append(
            "<div style='margin-top:6px'><strong>%d new map asset%s</strong></div>"
            % (len(na), "" if len(na) == 1 else "s")
            + _list_html([esc(a[:80]) for a in na]))
    return "".join(parts)


def build_chart(rows):
    """Stacked bars: incidents per day, stacked by category. Pure inline SVG."""
    per_day = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        d = r.get("date", "")
        if re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            per_day[d][r.get("category", "vuln")] += 1
    if not per_day:
        return "", {"legend": "", "range": "?"}
    days = sorted(per_day)
    d0 = datetime.date.fromisoformat(days[0])
    d1 = datetime.date.fromisoformat(days[-1])
    all_days = []
    d = d0
    while d <= d1:
        all_days.append(d.isoformat())
        d += datetime.timedelta(days=1)
    totals = {day: sum(per_day[day].values()) for day in all_days}
    ymax = max(totals.values()) or 1
    step = 5 if ymax > 10 else 1
    ytop = ((ymax + step - 1) // step) * step

    left, top, plot_h = 40, 12, 170
    bar_w, gap = 30, 14
    n = len(all_days)
    width = left + n * (bar_w + gap) + 12
    height = top + plot_h + 34

    def y(v):
        return top + plot_h - plot_h * v / ytop

    parts = ['<svg viewBox="0 0 %d %d" role="img" '
             'aria-label="Incidents per day, stacked by category" '
             'style="width:100%%;max-width:%dpx;height:auto">' % (width, height, width)]
    # gridlines + y labels
    v = 0
    while v <= ytop:
        yy = y(v)
        parts.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" '
                     'stroke="#21262d" stroke-width="1"/>' % (left, yy, width - 6, yy))
        parts.append('<text x="%d" y="%.1f" text-anchor="end" font-size="10" '
                     'fill="#8b949e">%d</text>' % (left - 6, yy + 3, v))
        v += step
    # bars
    for i, day in enumerate(all_days):
        x = left + i * (bar_w + gap)
        base = 0.0
        seg_titles = []
        g = ['<g>']
        for cat in CATS:
            c = per_day[day].get(cat, 0)
            if not c:
                continue
            y0 = y(base + c)
            h = y(base) - y0
            g.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" rx="2" '
                     'fill="%s"/>' % (x, y0, bar_w, max(h, 1.5), CAT_COLOR[cat]))
            seg_titles.append("%s %d" % (CAT_LABEL[cat], c))
            base += c
        if totals[day]:
            g.append('<title>%s — %d total (%s)</title>'
                     % (day, totals[day], ", ".join(seg_titles)))
        g.append('</g>')
        parts.append("".join(g))
        parts.append('<text x="%d" y="%d" text-anchor="middle" font-size="10" '
                     'fill="#8b949e">%s</text>'
                     % (x + bar_w // 2, top + plot_h + 16, day[8:]))
    parts.append('<text x="%d" y="%d" text-anchor="middle" font-size="10" '
                 'fill="#8b949e">%s</text>'
                 % (left + (width - left) // 2, height - 2,
                    day[:7] + " (day of month)"))
    parts.append("</svg>")
    legend = "".join(
        '<span class="lg"><span class="sw" style="background:%s"></span>%s</span>'
        % (CAT_COLOR[c], CAT_LABEL[c]) for c in CATS)
    return "".join(parts), {"legend": legend,
                            "range": "%s → %s" % (days[0], days[-1])}


# ------------------------------------------------------------------ rendering
COUNTRY_ALIAS = {
    "Sweden": "SE", "United States": "US", "South Korea": "KR", "SK": "KR",
    "Romania": "RO", "France": "FR", "Europe": "EU", "Finland": "FI",
    "Lithuania": "LT", "Poland": "PL", "Czechia": "CZ", "Spain": "ES",
    "Switzerland": "CH", "United Kingdom": "GB", "Canada": "CA",
    "Japan": "JP", "Germany": "DE", "Netherlands": "NL", "Norway": "NO",
    "Denmark": "DK", "Italy": "IT", "Australia": "AU",
}
COUNTRY_LABEL = {
    "SE": "Sweden", "US": "United States", "KR": "South Korea",
    "RO": "Romania", "FR": "France", "EU": "Europe (region)",
    "FI": "Finland", "LT": "Lithuania", "PL": "Poland", "CZ": "Czechia",
    "ES": "Spain", "CH": "Switzerland", "GB": "United Kingdom",
    "CA": "Canada", "JP": "Japan", "DE": "Germany", "NL": "Netherlands",
    "NO": "Norway", "DK": "Denmark", "IT": "Italy", "AU": "Australia",
    "global": "Global (multi-country)",
}


def norm_country(x):
    x = (x or "").strip()
    if x in COUNTRY_ALIAS:
        return COUNTRY_ALIAS[x]
    if len(x) <= 3:
        return x.upper()
    return x


def _parse_day(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except (ValueError, TypeError):
        return None


def on_map_title(title, geo_titles):
    """Map incident names are title-truncated to 70 chars; match by prefix."""
    t = (title or "").strip().lower()
    if not t:
        return False
    for g in geo_titles:
        if t[:70] == g or t.startswith(g) or g.startswith(t[:70]):
            return True
    return False


# ------------------------------------------------- tier-2 enrichment helpers
NEWS_DOMAINS = {
    "di.se", "cision.com", "fmcybersecurity.com", "therecord.media",
    "bleepingcomputer.com", "thehackernews.com", "securityweek.com",
    "helpnetsecurity.com", "threatpost.com", "sc magazine.com",
    "nakedsecurity.sophos.com", "garbage.today", "washingtonpost.com",
    "reuters.com", "nytimes.com", "guardian.com", "bbc.com", "cnet.com",
    "zdnet.com", "techcrunch.com", "theverge.com", "arstechnica.com",
}


def _reg_domain(url):
    """Rough registrable domain (last label + TLD; co.uk-style handled)."""
    m = re.search(r"https?://([^/]+)", url or "")
    if not m:
        return ""
    host = m.group(1).lower().split(":")[0]
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    if parts[-2] in ("co", "org", "ac", "gov", "net") and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def src_kind(url):
    host = _reg_domain(url)
    if not host:
        return "source"
    if host.endswith(".gov") or "cisa.gov" in host:
        return "gov advisory"
    if host in NEWS_DOMAINS:
        return "news"
    return "source"


def parse_cvss(r):
    """CVSS base score quoted in title/summary text (dataset has no cvss field).
    Handles 'CVSS 9.5', 'CVSS 10.0', 'CVSS v3.1 9.8'; bare version strings
    ('CVSS 3.1'/'CVSS 2.0' with no score) are treated as versions, not scores."""
    m = re.search(r"CVSS\s*(?:v?[23](?:\.\d+)?)?\s*:?\s*(\d{1,2}(?:\.\d+)?)",
                  (r.get("title", "") + " " + r.get("summary", "")), re.I)
    if not m:
        return None
    try:
        v = float(m.group(1))
    except ValueError:
        return None
    if v in (2.0, 3.1):          # version string, not a base score
        return None
    return v if 0.0 <= v <= 10.0 else None


def timeline_events(r, kev_by_id, today):
    """Per-incident event timeline joined from dataset + KEV metadata."""
    ev = []
    d = (r.get("date") or "")[:10]
    srcs = r.get("sources") or []
    detail = ""
    if srcs:
        dom = _reg_domain(srcs[0])
        kind = src_kind(srcs[0])
        detail = "%s%s" % (kind, (" (%s)" % dom) if dom else "")
    if d:
        ev.append({"d": d, "label": "Reported in dataset", "detail": detail})
    for c in r.get("cve_ids", []):
        k = kev_by_id.get(c) or {}
        added = str(k.get("dateAdded", ""))[:10]
        if added:
            ev.append({"d": added, "label": "Added to CISA KEV", "detail": c})
        due = str(k.get("dueDate", ""))[:10]
        if due:
            ev.append({"d": due, "label": "CISA remediation due",
                       "detail": c + (" [OVERDUE]" if due < today else "")})
    ev.sort(key=lambda t: t["d"])
    return ev


def build_related(incidents):
    """Cluster incidents: shared CVE, shared actor, or >=2 shared source
    domains. Returns a list parallel to `incidents` of related dicts."""
    cves = [set(r.get("cve_ids", [])) for r in incidents]
    acts = [set(a.lower() for a in r.get("actors", [])) for r in incidents]
    doms = [set(d for d in (_reg_domain(u) for u in r.get("sources", []))
                if d) for r in incidents]
    out = [[] for _ in incidents]
    for i in range(len(incidents)):
        for j in range(i + 1, len(incidents)):
            sc = cves[i] & cves[j]
            sa = acts[i] & acts[j]
            sd = doms[i] & doms[j]
            why, token = None, None
            if sc:
                token = sorted(sc)[0]
                why = "shared %s" % token
            elif sa:
                token = sorted(sa)[0]
                why = "shared actor %s" % token
            elif len(sd) >= 2:
                token = sorted(sd)[0]
                why = "shared sources (%s)" % ", ".join(sorted(sd)[:2])
            if why:
                out[i].append({"j": j, "why": why, "token": token})
                out[j].append({"j": i, "why": why, "token": token})
    for i, rels in enumerate(out):
        for rel in rels[:6]:
            rel["title"] = incidents[rel["j"]].get("title", "")[:80]
        out[i] = rels[:6]
    return out


def flat_txt(s):
    """Search flattening: drop everything non-alphanumeric, lowercase.
    Mirrors the client-side flat() so watchlist counts match the UI."""
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def watch_matches(w, r, kev_set=frozenset()):
    """Python mirror of the client matches() for watchlist counting."""
    if w.get("f") and r.get("category") != w["f"]:
        return False
    c = (w.get("c") or "").strip().upper()
    if c:
        cn = r.get("countries_norm") or [norm_country(x)
                                         for x in r.get("countries", [])]
        if c not in cn:
            return False
    q = flat_txt(w.get("q") or "")
    if not q:
        return True
    kev_tok = " ".join(c2 + " kev" for c2 in r.get("cve_ids", [])
                       if c2 in kev_set)
    hay = flat_txt(" ".join(
        [r.get("title", ""), r.get("summary", "")]
        + list(r.get("actors") or []) + list(r.get("actors_canon") or [])
        + list(r.get("countries") or []) + list(r.get("countries_norm") or [])
        + list(r.get("cve_ids") or []) + list(r.get("sector") or [])
        + [kev_tok]))
    return q in hay


def watchlist_html(watch, incidents, diff, kev_set):
    if not watch:
        return ("<p class='muted'>No watchlist yet. Create "
                "<code>~/lab-archive/state/watchlist.json</code>: a JSON list "
                "of <code>{\"name\", \"f\", \"c\", \"q\"}</code> objects "
                "(category filter, country code, search term — any may be "
                "empty). Saved views render here with live match counts on "
                "every build.</p>")
    new_inc = (diff or {}).get("new_incidents") or []
    rows = []
    for w in watch:
        if not isinstance(w, dict):
            continue
        name = str(w.get("name", "?"))
        h = ""
        if w.get("f"):
            h += "f=" + quote(str(w["f"]))
        if w.get("c"):
            h += ("&" if h else "") + "c=" + quote(str(w["c"]).upper())
        if w.get("q"):
            h += ("&" if h else "") + "q=" + quote(str(w["q"]))
        href = "#" + h if h else "#"
        n = sum(1 for r in incidents if watch_matches(w, r, kev_set))
        delta = 0
        for x in new_inc:
            fake = {"date": x.get("date", ""), "title": x.get("title", ""),
                    "category": x.get("cat", ""), "summary": "",
                    "countries": [], "countries_norm": x.get("cn") or [],
                    "cve_ids": x.get("cve") or [],
                    "actors": x.get("act") or [],
                    "actors_canon": x.get("act") or [], "sector": []}
            if watch_matches(w, fake, kev_set):
                delta += 1
        filt = " · ".join(x for x in [
            ("cat=" + str(w["f"])) if w.get("f") else "",
            ("c=" + str(w["c"]).upper()) if w.get("c") else "",
            ("q=%s" % w["q"]) if w.get("q") else ""] if x) or "all"
        rows.append(
            "<tr><td><a href='%s'>%s</a></td><td class='muted'>%s</td>"
            "<td>%d</td><td>%s</td></tr>"
            % (href, esc(name), esc(filt), n,
               ("+%d new" % delta) if delta else "&mdash;"))
    if not rows:
        return "<p class='muted'>watchlist.json contained no valid entries.</p>"
    return ("<table><thead><tr><th>Watch</th><th>Filter</th>"
            "<th>Matches now</th><th>New since prev build</th>"
            "</tr></thead><tbody>%s</tbody></table>" % "".join(rows))


def watchlist_compact(watch, incidents, diff, kev_set):
    """One-line-per-watch summary for the overview page (deep links go to
    activity.html, whose feed JS parses the same #f=&c=&q= hash state)."""
    if not watch:
        return ("<p class='muted'>No watchlist yet. Create "
                "<code>state/watchlist.json</code>.</p>")
    new_inc = (diff or {}).get("new_incidents") or []
    items = []
    for w in watch:
        if not isinstance(w, dict):
            continue
        name = str(w.get("name", "?"))
        h = ""
        if w.get("f"):
            h += "f=" + quote(str(w["f"]))
        if w.get("c"):
            h += ("&" if h else "") + "c=" + quote(str(w["c"]).upper())
        if w.get("q"):
            h += ("&" if h else "") + "q=" + quote(str(w["q"]))
        href = "./activity.html#" + h if h else "./activity.html"
        n = sum(1 for r in incidents if watch_matches(w, r, kev_set))
        delta = 0
        for x in new_inc:
            fake = {"date": x.get("date", ""), "title": x.get("title", ""),
                    "category": x.get("cat", ""), "summary": "",
                    "countries": [], "countries_norm": x.get("cn") or [],
                    "cve_ids": x.get("cve") or [],
                    "actors": x.get("act") or [],
                    "actors_canon": x.get("act") or [], "sector": []}
            if watch_matches(w, fake, kev_set):
                delta += 1
        items.append(
            "<li><a href='%s'>%s</a> <span class='chip'>%d</span>%s</li>"
            % (href, esc(name), n,
               (" <span class='chip fresh'>+%d new</span>" % delta)
               if delta else ""))
    if not items:
        return "<p class='muted'>watchlist.json contained no valid entries.</p>"
    return "<ul class='wl-mini'>%s</ul>" % "".join(items)


def load_epss_cache():
    """{cve: epss_float} from the EPSS cache; {} if absent or corrupt."""
    try:
        with open(EPSS_CACHE_PATH, encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, ValueError):
        return {}
    out = {}
    for cve, rec in raw.items():
        try:
            out[cve] = float(rec.get("epss"))
        except (TypeError, ValueError, AttributeError):
            continue
    return out


def load_vulnrichment_cache():
    """{cve: rec} for CVEs carrying a CISA-ADP Vulnrichment payload.

    Miss records ({"miss": true}) and corrupt entries are skipped; {} when
    the cache is absent.
    """
    try:
        with open(VR_CACHE_PATH, encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, ValueError):
        return {}
    return {cve: rec for cve, rec in raw.items()
            if isinstance(rec, dict) and rec.get("ssvc")}


def render(incidents, kev, kev_prov, actors, geo, prev=None, watch=None):
    now = utc_now()
    watch = watch or []
    cat_counts = collections.Counter(r.get("category") for r in incidents)
    cves = sorted({c for r in incidents for c in r.get("cve_ids", [])})
    sources_total = sum(len(r.get("sources", [])) for r in incidents)
    kev_by_id = {v.get("cveID"): v for v in kev.get("vulnerabilities", [])}
    in_kev = [c for c in cves if c in kev_by_id]
    epss_map = load_epss_cache()
    vr_map = load_vulnrichment_cache()
    dates = sorted(r.get("date", "") for r in incidents if r.get("date"))
    month0 = dates[0][:7] + "-01" if dates else "9999-01-01"
    dec_new = sum(1 for v in kev.get("vulnerabilities", [])
                  if str(v.get("dateAdded", "")) >= month0)

    # map stats
    map_stats = {"incidents": 0, "geocoded": 0, "assets": 0}
    if geo:
        for f in geo.get("features", []):
            layer = f.get("properties", {}).get("layer")
            if layer == "incident":
                map_stats["incidents"] += 1
                if f.get("properties", {}).get("geocoded"):
                    map_stats["geocoded"] += 1
            elif layer == "asset":
                map_stats["assets"] += 1

    # ---- KPI cards
    kpis = [
        ("Incidents tracked", len(incidents),
         "%s → %s" % (dates[0], dates[-1]) if dates else "",
         "./activity.html"),
        ("Sweden", cat_counts.get("sweden", 0), "geocoded onto the map",
         "./activity.html#c=SE"),
        ("Government", cat_counts.get("government", 0),
         "national-level records", "./activity.html#f=government"),
        ("Vulnerability advisories", cat_counts.get("vuln", 0),
         "CVE-bearing records", "./activity.html#f=vuln"),
        ("Unique CVEs", len(cves),
         "%d KEV · %d EPSS · %d Vulnrichment" % (
             len(in_kev),
             len([c for c in cves if c in epss_map]),
             len([c for c in cves if c in vr_map])),
         "./activity.html#f=vuln"),
        ("Sources cited", sources_total, "external links in dataset", None),
        ("KEV catalog", kev.get("count", len(kev.get("vulnerabilities", []))),
         "v%s, released %s" % (kev.get("catalogVersion", "?"),
                               str(kev.get("dateReleased", "?"))[:10]),
         "./activity.html#kev=1"),
        ("KEV additions in window", dec_new,
         "added since %s" % (dates[0][:7] + "-01" if dates else "?"),
         "./activity.html#kev=1"),
    ]
    kpi_html = "".join(
        (('<a class="kpi" href="%s"><div class="kpi-n">%%s</div>'
          '<div class="kpi-l">%%s</div><div class="kpi-s">%%s</div></a>'
          % esc(href)) if href else
         '<div class="kpi"><div class="kpi-n">%s</div><div class="kpi-l">%s</div>'
         '<div class="kpi-s">%s</div></div>')
        % (esc(n), esc(l), esc(s)) for l, n, s, href in kpis)

    # ---- chart
    chart_svg, chart_meta = build_chart(incidents)

    # ---- dataset CVE x KEV crossref table
    cve_refs = collections.defaultdict(list)
    for r in incidents:
        for c in r.get("cve_ids", []):
            cve_refs[c].append(r)

    def cve_sort_key(c):
        v = kev_by_id.get(c)
        return (0 if v else 1,
                "" if v else c,
                "" if not v else v.get("dateAdded", ""))
    xrows = []
    for c in sorted(cves, key=cve_sort_key, reverse=False):
        v = kev_by_id.get(c)
        refs = cve_refs[c]
        titles = " | ".join(r.get("title", "")[:70] for r in refs[:3])
        if v:
            kev_cell = '<span class="yes">KEV</span>'
            vp = "%s / %s" % (v.get("vendorProject", "?"), v.get("product", "?"))
            added = esc(v.get("dateAdded", "?"))
            due = esc(v.get("dueDate", "?"))
            rw = esc(v.get("knownRansomwareCampaignUse", "?"))
            rw_cls = " class=\"warn\"" if rw == "Known" else ""
        else:
            kev_cell = '<span class="no">—</span>'
            vp, added, due, rw, rw_cls = "—", "—", "—", "—", ""
        xrows.append(
            "<tr><td><a href=\"%s%s\">%s</a></td><td>%s</td><td>%s</td>"
            "<td>%s</td><td>%s</td><td%s>%s</td>"
            "<td title=\"%s\">%d</td></tr>"
            % (NVD_URL, esc(c), esc(c), kev_cell, esc(vp), added, due,
               rw_cls, rw, esc(titles), len(refs)))
    xref_table = (
        '<table><thead><tr><th>CVE</th><th>CISA KEV</th><th>Vendor / Product</th>'
        "<th>Added</th><th>Due</th><th>Ransomware</th><th>Records</th>"
        "</tr></thead><tbody>%s</tbody></table>" % "".join(xrows))

    # ---- latest KEV additions table
    latest = sorted(kev.get("vulnerabilities", []),
                    key=lambda v: (str(v.get("dateAdded", "")), v.get("cveID", "")),
                    reverse=True)[:15]
    lrows = []
    for v in latest:
        rw = esc(v.get("knownRansomwareCampaignUse", "?"))
        rw_cls = " class=\"warn\"" if rw == "Known" else ""
        name = str(v.get("vulnerabilityName", ""))
        if len(name) > 90:
            name = name[:87] + "…"
        lrows.append(
            "<tr><td><a href=\"%s%s\">%s</a></td><td>%s / %s</td>"
            "<td title=\"%s\">%s</td><td>%s</td><td>%s</td><td%s>%s</td></tr>"
            % (NVD_URL, esc(v.get("cveID", "")), esc(v.get("cveID", "")),
               esc(v.get("vendorProject", "?")), esc(v.get("product", "?")),
               esc(v.get("vulnerabilityName", "")), esc(name),
               esc(v.get("dateAdded", "?")), esc(v.get("dueDate", "?")),
               rw_cls, rw))
    kev_table = (
        '<table><thead><tr><th>CVE</th><th>Vendor / Product</th><th>Name</th>'
        "<th>Added</th><th>Due</th><th>Ransomware</th></tr></thead>"
        "<tbody>%s</tbody></table>" % "".join(lrows))

    # ---- KEV remediation deadlines (dataset CVEs with CISA due dates)
    build_day = _parse_day(now) or datetime.date.today()
    rem_rows = []
    for c in cves:
        v = kev_by_id.get(c)
        if not v:
            continue
        due = _parse_day(v.get("dueDate"))
        if not due:
            continue
        days = (build_day - due).days
        if days > 0:
            status = '<span class="chip stale">%d d overdue</span>' % days
        elif days >= -14:
            status = '<span class="chip warn">due in %d d</span>' % (-days)
        else:
            status = '<span class="chip">due in %d d</span>' % (-days)
        rw = str(v.get("knownRansomwareCampaignUse", ""))
        rw_mark = ' <span class="warn">[ransomware]</span>' if rw == "Known" else ""
        vp = "%s / %s" % (v.get("vendorProject", "?"), v.get("product", "?"))
        rem_rows.append((due.isoformat(),
                         "<tr><td><a href='%s%s'>%s</a></td><td>%s</td>"
                         "<td>%s</td><td>%s%s</td></tr>"
                         % (NVD_URL, esc(c), esc(c), esc(vp),
                            esc(due.isoformat()), status, rw_mark)))
    rem_rows.sort(key=lambda t: t[0])
    rem_table = (
        '<table><thead><tr><th>CVE</th><th>Vendor / Product</th>'
        "<th>CISA due date</th><th>Status</th></tr></thead>"
        "<tbody>%s</tbody></table>" % "".join(r for _, r in rem_rows)
        if rem_rows else
        '<p class="muted">No dataset CVE currently carries a CISA KEV '
        "remediation deadline.</p>")

    # ---- country breakdown (alias-normalised, top 10 bars)
    cc = collections.Counter()
    for r in incidents:
        for x in r.get("countries", []):
            cc[norm_country(x)] += 1
    top_cc = cc.most_common(10)
    bars = []
    if top_cc:
        mx = top_cc[0][1]
        for code, n in top_cc:
            label = COUNTRY_LABEL.get(code, code)
            pct = max(4, int(round(100.0 * n / mx)))
            bars.append(
                "<div class='cbar'><div class='cbar-fill' style='width:%d%%'></div>"
                "<span class='cbar-l'><a href='#c=%s'>%s</a></span>"
                "<span class='cbar-n'>%d</span></div>"
                % (pct, quote(code), esc(label), n))
    country_chart = "".join(bars) or '<p class="muted">No country data.</p>'

    # ---- top exposed this week (incident-level exposure score)
    kev_set = set(in_kev)
    week0 = (build_day - datetime.timedelta(days=7)).isoformat()
    for r in incidents:
        r["_cvss"] = parse_cvss(r)
        ces = {c: epss_map[c] for c in r.get("cve_ids", []) if c in epss_map}
        r["_cve_epss"] = ces
        r["_epss"] = max(ces.values()) if ces else None
        # CISA Vulnrichment: worst-case SSVC across the incident's CVEs
        vr_recs = [vr_map[c] for c in r.get("cve_ids", []) if c in vr_map]
        if vr_recs:
            _exp_rank = {"none": 0, "poc": 1, "active": 2}
            _ti_rank = {"none": 0, "partial": 1, "total": 2}
            agg = {
                "exploitation": max(
                    (x["ssvc"].get("exploitation", "none") for x in vr_recs),
                    key=lambda v: _exp_rank.get(v, 0)),
                "automatable": "yes" if any(
                    x["ssvc"].get("automatable") == "yes" for x in vr_recs
                ) else "no",
                "technical_impact": max(
                    (x["ssvc"].get("technical_impact", "none") for x in vr_recs),
                    key=lambda v: _ti_rank.get(v, 0)),
                "n": len(vr_recs),
            }
            kev_dates = [x["kev"]["dateAdded"] for x in vr_recs
                         if x.get("kev", {}).get("dateAdded")]
            if kev_dates:
                agg["kev_added"] = max(kev_dates)
            r["_vr"] = agg
        else:
            r["_vr"] = None
    related = build_related(incidents)
    today_iso = build_day.isoformat()

    def exposure_score(r):
        score, why = 0, []
        if any(c in kev_set for c in r.get("cve_ids", [])):
            score += 3
            why.append("KEV +3")
        kw = (r.get("title", "") + " " + r.get("summary", "")).lower()
        ransom = any((kev_by_id.get(c) or {}).get(
            "knownRansomwareCampaignUse") == "Known"
            for c in r.get("cve_ids", []))
        if ransom:
            score += 2
            why.append("ransomware campaign (KEV) +2")
        elif "ransom" in kw:
            score += 1
            why.append("ransomware keyword +1")
        cv = r.get("_cvss")
        if cv is not None and cv >= 9.0:
            score += 2
            why.append("CVSS ≥9 +2")
        elif cv is not None and cv >= 7.0:
            score += 1
            why.append("CVSS 7–8.9 +1")
        ep = r.get("_epss")
        if ep is not None and ep >= 0.5:
            score += 2
            why.append("EPSS ≥0.5 +2")
        elif ep is not None and ep >= 0.2:
            score += 1
            why.append("EPSS 0.2–0.5 +1")
        vr = r.get("_vr")
        if vr:
            act = vr.get("exploitation") == "active"
            auto = vr.get("automatable") == "yes"
            if act and auto:
                score += 2
                why.append("SSVC active+automatable +2")
            elif act or auto:
                score += 1
                why.append("SSVC active or automatable +1")
        d = _parse_day(r.get("date"))
        age = (build_day - d).days if d else 999
        if age <= 7:
            score += 2
            why.append("fresh ≤7d +2")
        elif age <= 30:
            score += 1
            why.append("recent ≤30d +1")
        if len(r.get("sources", [])) >= 3:
            score += 1
            why.append("3+ sources +1")
        if r.get("category") == "government":
            score += 1
            why.append("government +1")
        if r.get("actors"):
            score += 1
            why.append("attributed +1")
        return score, why

    ranked = []
    for r in incidents:
        if (r.get("date") or "") < week0:
            continue
        sc, why = exposure_score(r)
        ranked.append((sc, r, why))
    ranked.sort(key=lambda t: (-t[0], t[1].get("date", "")))
    trows = []
    for i, (sc, r, why) in enumerate(ranked[:5], 1):
        trows.append(
            "<tr><td>%d</td><td><a href='#f=all&q=%s'>%s</a></td>"
            "<td>%s</td><td><strong>%d</strong></td>"
            "<td class='muted'>%s</td></tr>"
            % (i, quote(r.get("title", "")[:60]), esc(r.get("title", "")[:80]),
               esc(r.get("date", "")), sc, esc(" · ".join(why))))
    top_exposed = (
        '<table><thead><tr><th>#</th><th>Incident</th><th>Date</th>'
        "<th>Score</th><th>Score breakdown</th></tr></thead>"
        "<tbody>%s</tbody></table>" % "".join(trows)
        if trows else
        '<p class="muted">No incidents dated within the last 7 days.</p>')

    # ---- per-build metrics history + exposure trend panel
    all_scores = [exposure_score(r)[0] for r in incidents]
    append_build_history({
        "ts": now,
        "n_incidents": len(incidents),
        "n_week": sum(1 for r in incidents if (r.get("date") or "") >= week0),
        "n_cves": len(cves),
        "n_kev": len(in_kev),
        "exp_mean": round(sum(all_scores) / len(all_scores), 2)
                    if all_scores else 0.0,
        "exp_max": max(all_scores) if all_scores else 0,
        "n_epss_hot": sum(1 for r in incidents if (r.get("_epss") or 0) >= 0.5),
        "n_ssvc_hot": sum(1 for r in incidents if r.get("_vr")
                          and r["_vr"].get("exploitation") == "active"
                          and r["_vr"].get("automatable") == "yes"),
    })
    trend_panel = trend_svg(read_build_history())

    # ---- actors table (live counts from incidents, alias-normalised)
    alias_map = {}
    for a in actors.get("actors", []):
        for v in a.get("variants", []):
            alias_map[v] = a.get("canonical", "?")
    actor_stats = {}
    for r in incidents:
        d = r.get("date", "")
        for a in r.get("actors", []):
            can = alias_map.get(a, a)
            s = actor_stats.setdefault(can, {"n": 0, "last": "", "cves": set()})
            s["n"] += 1
            if d > s["last"]:
                s["last"] = d
            for c in r.get("cve_ids", []):
                s["cves"].add(c)
    arows = []
    for a in sorted(actors.get("actors", []),
                    key=lambda x: -actor_stats.get(x.get("canonical", ""),
                                                   {"n": 0})["n"]):
        can = a.get("canonical", "?")
        s = actor_stats.get(can, {"n": 0, "last": "", "cves": set()})
        cves = ", ".join(sorted(s["cves"])[:3]) if s["cves"] else "—"
        variants = "; ".join(a.get("variants", []))
        if len(variants) > 90:
            variants = variants[:87] + "…"
        arows.append(
            "<tr><td><a href='#f=all&q=%s'>%s</a></td>"
            "<td class='muted' title='%s'>%s</td><td>%d</td>"
            "<td>%s</td><td>%s</td></tr>"
            % (quote(can), esc(can), esc("; ".join(a.get("variants", []))),
               esc(variants), s["n"], esc(s["last"] or "—"), esc(cves)))
    actors_table = (
        '<table><thead><tr><th>Canonical actor</th><th>Observed variants</th>'
        "<th>Incidents</th><th>Last seen</th><th>CVEs</th>"
        "</tr></thead><tbody>%s</tbody></table>" % "".join(arows)
        if arows else '<p class="muted">No actor mappings yet.</p>')

    # ---- embedded feed payload (client-side filtering/search)
    geo_titles = set()
    if geo:
        for f in geo.get("features", []):
            p = f.get("properties", {}) or {}
            if p.get("layer") == "incident":
                geo_titles.add((p.get("name") or "").strip().lower())
    payload_incidents = [{
        "date": r.get("date", ""), "category": r.get("category", ""),
        "title": r.get("title", ""), "actors": r.get("actors", []),
        "countries": r.get("countries", []), "sector": r.get("sector", []),
        "cve_ids": r.get("cve_ids", []), "sources": r.get("sources", []),
        "summary": r.get("summary", ""),
        "countries_norm": [norm_country(x) for x in r.get("countries", [])],
        "actors_canon": sorted({alias_map.get(a, a)
                                for a in r.get("actors", [])}),
        "on_map": on_map_title(r.get("title", ""), geo_titles),
        "cvss": r.get("_cvss"),
        "epss": r.get("_epss"),
        "vr": r.get("_vr"),
        "timeline": timeline_events(r, kev_by_id, today_iso),
        "related": [{"title": x["title"], "why": x["why"], "token": x["token"]}
                    for x in related[i]],
    } for i, r in enumerate(incidents)]
    diff, snapshot = compute_diff(incidents, in_kev, geo, prev, now)
    changed_body = changed_html(diff)
    payload = {
        "generated": now,
        "total": len(incidents),
        "cat_counts": {c: cat_counts.get(c, 0) for c in CATS},
        "kev_cves": in_kev,
        "incidents": payload_incidents,
    }
    payload_js = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")

    kev_prov_txt = ("CISA KEV fetched live at %s" % kev_prov["at"]
                    if kev_prov["mode"] == "live"
                    else "CISA KEV from local cache (%s, %s)"
                    % (os.path.basename(kev_prov.get("path", "?")), kev_prov["at"]))

    html_out = HTML
    repl = {
        "__KPI__": kpi_html,
        "__CHART__": chart_svg,
        "__CHART_LEGEND__": chart_meta["legend"],
        "__CHART_RANGE__": esc(chart_meta["range"]),
        "__XREF_TABLE__": xref_table,
        "__KEV_TABLE__": kev_table,
        "__ACTORS_TABLE__": actors_table,
        "__REM_TABLE__": rem_table,
        "__TOP_EXPOSED__": top_exposed,
        "__TREND__": trend_panel,
        "__CSS__": CSS,
        "__COUNTRY_CHART__": country_chart,
        "__ACTORS_NOTE__": esc(actors.get("note", "")),
        "__MAP_INC__": str(map_stats["incidents"]),
        "__MAP_GEO__": str(map_stats["geocoded"]),
        "__MAP_ASSETS__": str(map_stats["assets"]),
        "__N_INC__": str(len(incidents)),
        "__N_CVES__": str(len(cves)),
        "__N_KEV__": str(len(in_kev)),
        "__DATE_RANGE__": esc("%s → %s" % (dates[0], dates[-1]) if dates else "?"),
        "__KEV_VERSION__": esc(str(kev.get("catalogVersion", "?"))),
        "__KEV_PROV__": esc(kev_prov_txt),
        "__GENERATED__": esc(now),
        "__REPO_URL__": esc(REPO_URL),
        "__FEED_DATA__": payload_js,
        "__CHANGED_BODY__": changed_body,
        "__CHANGED_SINCE__": esc(str(diff.get("prev_at") or "first build")),
        "__WATCHLIST__": watchlist_html(watch, incidents, diff, kev_set),
        "__WATCHLIST_COMPACT__": watchlist_compact(watch, incidents,
                                                   diff, kev_set),
        "__GEN_JSON__": json.dumps({"generated": now}).replace("<", "\\u003c"),
    }
    pages = []
    for tmpl in (HTML, ACTIVITY_HTML, ACTORS_HTML):
        page = tmpl
        for k, v in repl.items():
            page = page.replace(k, v)
        pages.append(page)
    return ({"dashboard.html": pages[0], "activity.html": pages[1],
             "actors.html": pages[2]}), snapshot


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Public threat board: Swedish and global security incidents, CISA KEV exploited-vulnerability cross-reference, actor tracking, and the Sweden exposure map. Static, self-contained, no trackers.">
<meta property="og:title" content="Makise Lab — Threat Board">
<meta property="og:description" content="Incidents, KEV exploited-vulnerability cross-reference, actors, and the Sweden exposure map. Static and self-contained.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://makise-lab.github.io/sweden-vuln-map/">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="Makise Lab — Threat Board">
<meta name="twitter:description" content="Incidents, KEV cross-reference, actors, Sweden exposure map.">
<title>Makise Lab — Threat Board</title>
<style>
  /* Design tokens — elevation system: base < panel < raised.
     bg/panel match the hardcoded SVG chart palette (build-dashboard
     chart_svg) so inline charts stay harmonious. Contrast measured
     against #0d1117 (WCAG 2.x formula): text 16.0, muted 8.3,
     accent 7.5, green 7.5, amber 7.5 — all >= 7:1 dark-mode target. */
  :root {
    --bg:#0d1117; --panel:#161b22; --raised:#1c2128; --border:#30363d;
    --hairline:#21262d;
    --text:#e6edf3; --muted:#a2adba;
    --blue:#58a6ff; --green:#3fb950; --amber:#d29922; --red:#f85149;
    --purple:#a371f7;
    --blue-tint:rgba(88,166,255,.14); --green-tint:rgba(63,185,80,.12);
    --amber-tint:rgba(210,153,34,.13); --red-tint:rgba(248,81,73,.13);
    --purple-tint:rgba(163,113,247,.14);
    --radius:8px;
  }
  @media (prefers-contrast: more) {
    :root { --muted:#c9d1d9; --border:#8b949e; --hairline:#30363d; }
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,
         "Helvetica Neue",Arial,sans-serif;
         -webkit-font-smoothing:antialiased; }
  a { color:var(--blue); text-decoration:none; }
  a:hover { text-decoration:underline; }
  /* Numbers align in columns (tabular figures) */
  .kpi-n, .kpi-s, td, th, .cbar-n, .lg, code, time {
    font-variant-numeric:tabular-nums; font-feature-settings:"tnum" 1; }
  :focus-visible { outline:2px solid var(--blue); outline-offset:2px;
                   border-radius:4px; }
  .wrap { max-width:none; margin:0; padding:20px 16px 48px; }
  header { border-bottom:1px solid var(--border); padding-bottom:14px;
           margin-bottom:18px; }
  h1 { margin:0 0 4px; font-size:22px; letter-spacing:-.01em; }
  .sub { color:var(--muted); margin:0 0 10px; }
  .navlinks { display:flex; flex-wrap:wrap; gap:6px 14px;
              align-items:center; font-size:13px; }
  .navlinks a { margin-right:0; }
  /* Section labels: navigational, not content — quiet uppercase */
  h2 { font-size:12px; text-transform:uppercase; letter-spacing:.08em;
       color:var(--muted); margin:26px 0 10px; font-weight:600; }
  .panel { border:1px solid var(--border); border-radius:var(--radius);
           padding:14px; margin-bottom:14px; background:var(--panel); }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
          gap:10px; margin-bottom:6px; }
  .kpi { border:1px solid var(--border); border-radius:var(--radius);
         padding:10px 12px; background:var(--panel); }
  .kpi-n { font-size:24px; font-weight:600; }
  .kpi-l { font-size:12px; color:var(--text); margin-top:2px; }
  .kpi-s { font-size:11px; color:var(--muted); }
  .lg { display:inline-block; margin-right:14px; font-size:12px;
        color:var(--muted); }
  .sw { display:inline-block; width:10px; height:10px; border-radius:2px;
        margin-right:5px; vertical-align:middle; }
  .muted { color:var(--muted); }
  .note { color:var(--muted); font-size:12px; margin-top:8px; }
  table { width:100%; border-collapse:collapse; font-size:12.5px; }
  th { text-align:left; color:var(--muted); font-weight:500;
       border-bottom:1px solid var(--border); padding:6px 8px; }
  td { border-bottom:1px solid var(--hairline); padding:6px 8px;
       vertical-align:top; }
  tr:hover td { background:var(--raised); }
  .yes { color:var(--green); font-weight:600; }
  .no { color:var(--muted); }
  .warn { color:var(--amber); }
  .controls { display:flex; flex-wrap:wrap; gap:8px; align-items:center;
              margin-bottom:10px; }
  .fbtn { background:var(--hairline); color:var(--text);
          border:1px solid var(--border); border-radius:6px;
          padding:5px 12px; font-size:12.5px; cursor:pointer; }
  .fbtn:hover { background:var(--raised); }
  .fbtn.active { background:var(--blue); border-color:var(--blue);
                 color:#0d1117; font-weight:600; }
  #feed-search { flex:1; min-width:180px; background:var(--bg);
                 color:var(--text); border:1px solid var(--border);
                 border-radius:6px; padding:6px 10px; font-size:13px; }
  #feed-search::placeholder { color:var(--muted); }
  /* Feed item cards: raised surface inside the panel, clear edges */
  .item { border:1px solid var(--border); border-radius:var(--radius);
          padding:10px 12px; margin-bottom:8px;
          background:var(--raised); }
  .item-head { display:flex; flex-wrap:wrap; gap:8px; align-items:center;
               font-size:12px; color:var(--muted); margin-bottom:4px; }
  .cat { display:inline-block; border-radius:6px; padding:1px 8px;
         font-size:11px; font-weight:600; color:#0d1117; }
  .cat-sweden { background:var(--green); }
  .cat-government { background:var(--blue); }
  .cat-vuln { background:var(--amber); }
  .item-title { font-size:14px; font-weight:600; color:var(--text); }
  .item-sum { font-size:12.5px; color:var(--muted); margin:4px 0; }
  /* Chips: tinted surface + glyph — meaning never colour-alone */
  .chip { display:inline-block; background:var(--hairline);
          border:1px solid var(--border); border-radius:6px;
          padding:1px 7px; font-size:11px; color:var(--muted);
          margin:2px 4px 2px 0; white-space:nowrap; }
  .chip.kev { border-color:var(--green); color:var(--green);
              background:var(--green-tint); }
  .chip.kev::before { content:"\\25B2\\00a0"; }        /* ▲ */
  .chip.fresh { border-color:var(--green); color:var(--green);
                background:var(--green-tint); }
  .chip.fresh::before { content:"\\25CF\\00a0"; }      /* ● */
  .chip.stale { border-color:var(--red); color:var(--red);
                background:var(--red-tint); }
  .chip.stale::before { content:"\\2715\\00a0"; }      /* ✕ */
  a.chip { color:var(--blue); text-decoration:none; }
  a.chip:hover { text-decoration:underline; }
  .chip.cvss { border-color:var(--blue); color:var(--blue);
               background:var(--blue-tint); }
  .chip.epss { border-color:var(--amber); color:var(--amber);
               background:var(--amber-tint); }
  .chip.epss-hot { border-color:var(--red); color:var(--red);
                   background:var(--red-tint); font-weight:600; }
  .chip.epss-hot::before { content:"\\26A0\\00a0"; }   /* ⚠ */
  .chip.ssvc { border-color:var(--purple); color:var(--purple);
               background:var(--purple-tint); }
  .chip.ssvc-hot { border-color:var(--red); color:var(--red);
                   background:var(--red-tint); font-weight:600; }
  .chip.ssvc-hot::before { content:"\\26A0\\00a0"; }   /* ⚠ */
  details.tl { margin-top:6px; }
  details.tl summary { cursor:pointer; color:var(--muted); font-size:12px; }
  details.tl ul { margin:4px 0 4px 18px; padding:0; font-size:12px;
                  color:var(--muted); list-style:none; }
  details.tl li { margin:2px 0; }
  details.tl a { color:var(--blue); text-decoration:none; }
  details.tl a:hover { text-decoration:underline; }
  .cbar { position:relative; height:24px; margin:5px 0;
          background:var(--panel); border:1px solid var(--border);
          border-radius:6px; overflow:hidden; }
  .cbar-fill { position:absolute; top:0; left:0; bottom:0;
               background:var(--blue-tint); }
  .cbar-l { position:absolute; left:8px; top:0; line-height:22px;
            font-size:12px; }
  .cbar-l a { color:var(--text); text-decoration:none; }
  .cbar-l a:hover { text-decoration:underline; }
  .cbar-n { position:absolute; right:8px; top:0; line-height:22px;
            font-size:12px; color:var(--muted); }
  .srcs { font-size:12px; margin-top:4px; }
  .srcs a { margin-right:10px; }
  .biglink { display:inline-block; background:var(--blue); color:#0d1117;
             font-weight:600; border-radius:6px; padding:8px 16px;
             margin-top:8px; }
  .biglink:hover { text-decoration:none; filter:brightness(1.1); }
  footer { border-top:1px solid var(--border); margin-top:30px;
           padding-top:14px; color:var(--muted); font-size:12px; }
  .empty { color:var(--muted); padding:12px 0; }
  /* Density modes — spacing only; type size and contrast unchanged */
  html[data-density="compact"] td,
  html[data-density="compact"] th { padding:3px 8px; }
  html[data-density="compact"] .item { padding:6px 10px; margin-bottom:6px; }
  html[data-density="compact"] .panel { padding:10px; }
  html[data-density="compact"] .kpi { padding:7px 10px; }
  html[data-density="compact"] h2 { margin:18px 0 8px; }
  /* Motion explains change only — one soft entrance for the diff panel */
  @keyframes flashin { from { opacity:.35; } to { opacity:1; } }
  .flash { animation:flashin .7s ease-out; }
  @media (prefers-reduced-motion: reduce) {
    * { animation:none !important; transition:none !important; }
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Makise Lab — Threat Board</h1>
    <p class="sub">Public mirror of the lab threat archive: incidents, exploited
       vulnerabilities, and the Sweden exposure map. Data window: __DATE_RANGE__.</p>
    <div class="navlinks">
      <a href="./vulnmap.html">Vulnerability map &rarr;</a>
      <a href="__REPO_URL__">Repository</a>
      <a href="https://www.cisa.gov/known-exploited-vulnerabilities-catalog">CISA KEV</a>
      <span class="chip" id="freshness" style="margin-left:6px"></span>
      <button class="fbtn" id="density-toggle" style="margin-left:auto"
              aria-pressed="false"
              title="Toggle table and card density (saved per browser)">Compact</button>
    </div>
  </header>

  <div class="kpis">__KPI__</div>

  <h2>What changed</h2>
  <div class="panel">
    <div class="note" style="margin-top:0">Previous build: __CHANGED_SINCE__</div>
    <div id="changed-body">__CHANGED_BODY__</div>
  </div>

  <h2>Watchlist</h2>
  <div class="panel">
    <div class="twrap"><input class="tfilter" type="search" placeholder="Filter rows…">
    <div style="overflow-x:auto;margin-top:8px">__WATCHLIST__</div></div>
    <div class="note">Saved views from <code>state/watchlist.json</code>,
      re-evaluated on every build. &ldquo;New since prev build&rdquo; matches
      new incidents against the watch (title/fields; snapshot entries from
      before 2026-12-21 match on title/date only).</div>
  </div>

  <h2>Top exposed — this week</h2>
  <div class="panel">
    <div style="overflow-x:auto;margin-top:8px">__TOP_EXPOSED__</div>
    <div class="note">Incidents dated within the last 7 days, ranked by an
      explainable exposure score: KEV-listed CVE +3 · ransomware campaign
      (KEV) +2 or ransomware keyword +1 · CVSS ≥9 +2 or CVSS 7–8.9 +1
      (score quoted in dataset text) · EPSS ≥0.5 +2 or EPSS 0.2–0.5 +1
      (30-day exploit probability, FIRST) · SSVC active+automatable +2 or
      either alone +1 (CISA Vulnrichment, BOD 26-04) · recency +2 (≤7 d) or
      +1 (≤30 d) ·
      ≥3 independent sources +1 · government category +1 · actor attribution
      +1. Not a severity model — a triage hint.</div>
  </div>

  <h2>Exposure trend</h2>
  <div class="panel">
    <div style="margin-top:8px">__TREND__</div>
    <div class="note">Per-build metrics snapshot appended to
      <code>state/build-history.jsonl</code> (atomic rewrite, last 4000
      rows): mean and max incident-level exposure score across the whole
      corpus, one point per dashboard build. The line fills in as builds
      accumulate; hourly auto-refresh produces roughly 24 points a day.</div>
  </div>

  <h2>Activity</h2>
  <div class="panel">
    <div>__CHART_LEGEND__</div>
    __CHART__
    <div class="note">Incidents per day (__CHART_RANGE__), stacked by category.
      Hover a bar for the breakdown.</div>
  </div>

  <h2>Where it happens</h2>
  <div class="panel">
    __COUNTRY_CHART__
    <div class="note">Incidents by country, top 10; country names normalised
      to ISO codes (Sweden=SE, United States=US, South Korea=KR/SK,
      Europe=EU…). Bars link to the feed filtered by that code (exact match
      on the normalised field).</div>
  </div>

  <h2>Vulnerability feed</h2>
  <div class="panel">
    <strong>Dataset CVEs &times; CISA KEV</strong>
    <div class="note">Every CVE referenced by the threat dataset, cross-referenced
      against the KEV catalog (__KEV_PROV__, v__KEV_VERSION__). KEV-listed rows
      sort first. &ldquo;Records&rdquo; = dataset incidents citing the CVE (hover
      for titles).</div>
    <div style="overflow-x:auto;margin-top:8px">__XREF_TABLE__</div>
  </div>
  <div class="panel">
    <strong>Latest KEV additions</strong>
    <div class="note">15 most recent catalog entries. Full catalog:
      <a href="https://www.cisa.gov/known-exploited-vulnerabilities-catalog">CISA KEV</a>.
      __KEV_PROV__.</div>
    <div class="twrap"><input class="tfilter" type="search" placeholder="Filter rows…">
    <div style="overflow-x:auto;margin-top:8px">__KEV_TABLE__</div></div>
  </div>

  <div class="panel">
    <strong>Remediation deadlines</strong>
    <div class="note">CISA KEV remediation deadlines for KEV-listed CVEs in the
      dataset, soonest first. &ldquo;Overdue&rdquo; = past CISA's due date at
      build time.</div>
    <div class="twrap"><input class="tfilter" type="search" placeholder="Filter rows…">
    <div style="overflow-x:auto;margin-top:8px">__REM_TABLE__</div></div>
  </div>

  <h2>Threat feed</h2>
  <div class="panel">
    <div class="controls">
      <button class="fbtn active" data-cat="all" id="f-all">All</button>
      <button class="fbtn" data-cat="sweden" id="f-sweden">Sweden</button>
      <button class="fbtn" data-cat="government" id="f-government">Government</button>
      <button class="fbtn" data-cat="vuln" id="f-vuln">Vulnerabilities</button>
      <input id="feed-search" type="search"
             placeholder="Search titles, summaries, actors, CVEs, countries…">
      <button class="fbtn" id="export-csv"
              title="Download the current filtered view as CSV">CSV</button>
      <button class="fbtn" id="export-json"
              title="Download the current filtered view as JSON">JSON</button>
    </div>
    <div class="controls" id="filter-bar">
      <select id="f-country" title="Filter by country">
        <option value="">Country: all</option></select>
      <select id="f-sector" title="Filter by sector">
        <option value="">Sector: all</option></select>
      <select id="f-actor" title="Filter by actor">
        <option value="">Actor: all</option></select>
      <span class="daterange">
        <label class="dlabel">from <input id="f-from" type="date"
               title="Only incidents on or after this date"></label>
        <label class="dlabel">to <input id="f-to" type="date"
               title="Only incidents on or before this date"></label>
      </span>
      <button class="fbtn" id="f-kev"
              title="Only incidents with a KEV-listed CVE">KEV</button>
      <button class="fbtn" id="f-cve"
              title="Only incidents referencing at least one CVE">Has CVE</button>
      <button class="fbtn" id="f-epss"
              title="At least one linked CVE with EPSS ≥ 50%">EPSS hot</button>
      <button class="fbtn" id="f-ssvc"
              title="SSVC exploitation status = active (CISA Vulnrichment)">SSVC active</button>
      <button class="fbtn" id="f-map"
              title="Only incidents plotted on the Sweden map">On map</button>
      <select id="f-order" title="Change the order of the feed">
        <option value="">Order: newest first</option>
        <option value="oldest">Oldest first</option>
        <option value="title">Title A → Z</option>
        <option value="ztitle">Title Z → A</option>
        <option value="cvss">CVSS high → low</option>
        <option value="epss">EPSS high → low</option>
      </select>
      <button class="fbtn" id="f-reset"
              title="Clear every filter on this page">Reset</button>
    </div>
    <div class="note" id="feed-count"></div>
    <div class="note" id="country-filter" style="display:none"></div>
    <div id="feed-list" style="margin-top:8px"></div>
  </div>

  <h2>Sweden exposure map</h2>
  <div class="panel">
    The interactive map covers <strong>__MAP_INC__</strong> Sweden incidents
    (<strong>__MAP_GEO__</strong> geocoded to city level) plus
    <strong>__MAP_ASSETS__</strong> curated critical assets, toggleable by sector
    zone. Basemap: OpenStreetMap, key-free.
    <br><a class="biglink" href="./vulnmap.html">Open the map &rarr;</a>
  </div>

  <h2>Actors</h2>
  <div class="panel">
    <div class="twrap"><input class="tfilter" type="search" placeholder="Filter rows…">
    <div style="overflow-x:auto;margin-top:8px">__ACTORS_TABLE__</div></div>
    <div class="note">__ACTORS_NOTE__</div>
  </div>

  <footer>
    <div>__N_INC__ incidents &middot; __N_CVES__ unique CVEs (__N_KEV__ KEV-listed)
      &middot; KEV catalog v__KEV_VERSION__ &middot; __KEV_PROV__.</div>
    <div>Generated __GENERATED__ by bin/build-dashboard.py — static, self-contained,
      no keys, no trackers; auto-refreshed hourly. The full archive
      (detail pages, stats, timeline, sources) lives on the lab LAN server; this
      page is the public, self-contained mirror.</div>
    <div><a href="__REPO_URL__">Source repository</a></div>
  </footer>
</div>

<script type="application/json" id="feed-data">__FEED_DATA__</script>
<script>
(function () {
  "use strict";
  var payload = JSON.parse(document.getElementById("feed-data").textContent);
  var kevSet = {};
  payload.kev_cves.forEach(function (c) { kevSet[c] = true; });

  var list = document.getElementById("feed-list");
  var countEl = document.getElementById("feed-count");
  var searchEl = document.getElementById("feed-search");
  var buttons = Array.prototype.slice.call(
    document.querySelectorAll(".fbtn[data-cat]"));
  var state = { cat: "all", q: "", c: "", sector: "", actor: "",
                kev: 0, cve: 0, epss: 0, ssvc: 0, map: 0, from: "", to: "",
                order: "" };

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function flat(s) {
    return (s || "").toLowerCase().replace(/[^a-z0-9]+/g, "");
  }
  function matches(r) {
    if (state.cat !== "all" && r.category !== state.cat) return false;
    if (state.c && (r.countries_norm || []).indexOf(state.c) === -1)
      return false;
    if (state.sector && (r.sector || []).indexOf(state.sector) === -1)
      return false;
    if (state.actor &&
        (r.actors_canon || r.actors || []).indexOf(state.actor) === -1)
      return false;
    if (state.kev && !(r.cve_ids || []).some(function (c) { return kevSet[c]; }))
      return false;
    if (state.cve && !(r.cve_ids || []).length) return false;
    if (state.epss && !(r.epss != null && r.epss >= 0.5)) return false;
    if (state.ssvc && !(r.vr && r.vr.exploitation === "active")) return false;
    if (state.map && !r.on_map) return false;
    if (state.from && (!r.date || r.date < state.from)) return false;
    if (state.to && (!r.date || r.date > state.to)) return false;
    if (!state.q) return true;
    var kevTok = (r.cve_ids || []).filter(function (c) { return kevSet[c]; })
      .map(function (c) { return c + " kev"; }).join(" ");
    var hay = flat([r.title, r.summary, (r.actors || []).join(" "),
      (r.actors_canon || []).join(" "),
      (r.countries || []).join(" "),
      (r.countries_norm || []).join(" "),
      (r.cve_ids || []).join(" "),
      (r.sector || []).join(" "), kevTok].join(" "));
    return hay.indexOf(flat(state.q)) !== -1;
  }

  function render() {
    while (list.firstChild) list.removeChild(list.firstChild);
    var shown = 0;
    orderRows(payload.incidents.filter(matches)).forEach(function (r) {
      shown++;
      var item = el("div", "item");
      var head = el("div", "item-head");
      head.appendChild(el("span", null, r.date));
      var cat = el("span", "cat cat-" + r.category,
                   (r.category || "?").charAt(0).toUpperCase() +
                   (r.category || "").slice(1));
      head.appendChild(cat);
      if (r.countries && r.countries.length)
        head.appendChild(el("span", null, r.countries.join(", ")));
      item.appendChild(head);
      item.appendChild(el("div", "item-title", r.title));
      if (r.summary) item.appendChild(el("div", "item-sum", r.summary));
      var chips = el("div");
      (r.cve_ids || []).forEach(function (c) {
        chips.appendChild(el("span", "chip" + (kevSet[c] ? " kev" : ""),
                             c + (kevSet[c] ? " · KEV" : "")));
      });
      if (r.cvss) {
        chips.appendChild(el("span", "chip cvss",
          "CVSS " + (Math.round(r.cvss * 10) / 10)));
      }
      if (r.epss != null) {
        var ec = el("span", "chip" + (r.epss >= 0.5 ? " epss-hot" : " epss"),
          "EPSS " + Math.round(r.epss * 100) + "%");
        ec.title = "Probability of exploitation in the wild within 30 days " +
          "(FIRST EPSS); highest of this incident's linked CVEs";
        chips.appendChild(ec);
      }
      if (r.vr) {
        var vrHot = r.vr.exploitation === "active" && r.vr.automatable === "yes";
        var vs = "SSVC " + (r.vr.exploitation || "?");
        if (r.vr.automatable === "yes") vs += " · auto";
        if (r.vr.technical_impact && r.vr.technical_impact !== "none")
          vs += " · " + r.vr.technical_impact;
        var vc = el("span", "chip" + (vrHot ? " ssvc-hot" : " ssvc"), vs);
        vc.title = "CISA Vulnrichment (SSVC): exploitation status, exploit " +
          "automation, technical impact — worst case of this incident's " +
          "linked CVEs" + (r.vr.kev_added ? "; KEV added " + r.vr.kev_added : "");
        chips.appendChild(vc);
      }
      var seenActor = {};
      (r.actors_canon || r.actors || []).forEach(function (a) {
        if (seenActor[a]) return;
        seenActor[a] = 1;
        chips.appendChild(el("span", "chip", a));
      });
      if (r.on_map) {
        var ml = el("a", "chip", "on map →");
        ml.href = "./vulnmap.html#t=" + encodeURIComponent(r.title);
        chips.appendChild(ml);
      }
      if (chips.childNodes.length) item.appendChild(chips);
      if (r.timeline && r.timeline.length) {
        var det = el("details", "tl");
        det.appendChild(el("summary", null, "Timeline (" + r.timeline.length +
          (r.timeline.length === 1 ? " event)" : " events)")));
        var tul = document.createElement("ul");
        r.timeline.forEach(function (ev) {
          var li = document.createElement("li");
          li.textContent = ev.d + " — " + ev.label +
            (ev.detail ? " (" + ev.detail + ")" : "");
          tul.appendChild(li);
        });
        det.appendChild(tul);
        item.appendChild(det);
      }
      if (r.related && r.related.length) {
        var rd = el("details", "tl");
        rd.appendChild(el("summary", null, "Follow the thread (" +
          r.related.length + ")"));
        var rul = document.createElement("ul");
        r.related.forEach(function (rel) {
          var li = document.createElement("li");
          var a = el("a", null, rel.title);
          a.href = "#q=" + encodeURIComponent(rel.token);
          a.title = rel.why;
          li.appendChild(a);
          li.appendChild(document.createTextNode(" — " + rel.why));
          rul.appendChild(li);
        });
        rd.appendChild(rul);
        item.appendChild(rd);
      }
      var srcs = el("div", "srcs");
      var links = (r.sources || []).filter(function (u) {
        return /^https?:\\/\\//.test(u);
      });
      if (links.length) {
        srcs.appendChild(document.createTextNode("Sources: "));
        links.forEach(function (u, i) {
          var a = el("a", null, "link " + (i + 1));
          a.href = u; a.target = "_blank"; a.rel = "noopener noreferrer";
          a.title = u;
          srcs.appendChild(a);
        });
        item.appendChild(srcs);
      }
      list.appendChild(item);
    });
    countEl.textContent = "Showing " + shown + " of " + payload.total + " incidents";
    var cf = document.getElementById("country-filter");
    if (cf) {
      if (state.c) {
        cf.style.display = "";
        while (cf.firstChild) cf.removeChild(cf.firstChild);
        cf.appendChild(document.createTextNode("Country filter: " + state.c + " "));
        var clr = el("a", null, "[clear]");
        clr.href = "#";
        clr.addEventListener("click", function (ev) {
          ev.preventDefault();
          state.c = "";
          if (selC) selC.value = "";
          render();
          writeHash();
        });
        cf.appendChild(clr);
      } else {
        cf.style.display = "none";
      }
    }
    if (!shown) {
      var e = el("div", "empty", "No incidents match the current filter.");
      list.appendChild(e);
    }
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      buttons.forEach(function (x) { x.classList.remove("active"); });
      b.classList.add("active");
      state.cat = b.getAttribute("data-cat");
      render();
      writeHash();
    });
  });
  searchEl.addEventListener("input", function () {
    state.q = searchEl.value.trim().toLowerCase();
    render();
    writeHash();
  });

  // button labels with counts
  document.getElementById("f-all").textContent = "All (" + payload.total + ")";
  [["f-sweden", "sweden"], ["f-government", "government"], ["f-vuln", "vuln"]]
    .forEach(function (pair) {
      var label = pair[0] === "f-sweden" ? "Sweden"
                : pair[0] === "f-government" ? "Government" : "Vulnerabilities";
      document.getElementById(pair[0]).textContent =
        label + " (" + (payload.cat_counts[pair[1]] || 0) + ")";
    });

  // ---- extended filter dimensions: country/sector/actor selects, date
  // range, boolean toggles. Every dimension serialises into the URL hash.
  var selC = document.getElementById("f-country");
  var selS = document.getElementById("f-sector");
  var selA = document.getElementById("f-actor");
  var fromEl = document.getElementById("f-from");
  var toEl = document.getElementById("f-to");
  function fillSelect(sel, values) {
    values.forEach(function (v) {
      var o = document.createElement("option");
      o.value = v; o.textContent = v;
      sel.appendChild(o);
    });
  }
  (function () {
    var countries = {}, sectors = {}, actors = {};
    payload.incidents.forEach(function (r) {
      (r.countries_norm || []).forEach(function (c) { countries[c] = 1; });
      (r.sector || []).forEach(function (s) { sectors[s] = 1; });
      (r.actors_canon || r.actors || []).forEach(function (a) { actors[a] = 1; });
    });
    fillSelect(selC, Object.keys(countries).sort());
    fillSelect(selS, Object.keys(sectors).sort());
    fillSelect(selA, Object.keys(actors).sort());
  })();
  var toggles = { kev: "f-kev", cve: "f-cve", epss: "f-epss",
                  ssvc: "f-ssvc", map: "f-map" };
  var ordSel = document.getElementById("f-order");
  function orderRows(rows) {
    var o = state.order;
    if (!o) return rows;
    var s = rows.slice();
    if (o === "oldest")
      s.sort(function (a, b) { return (a.date || "").localeCompare(b.date || ""); });
    else if (o === "title")
      s.sort(function (a, b) {
        return (a.title || "").localeCompare(b.title || "", undefined,
                                             { sensitivity: "base" }); });
    else if (o === "ztitle")
      s.sort(function (a, b) {
        return (b.title || "").localeCompare(a.title || "", undefined,
                                             { sensitivity: "base" }); });
    else if (o === "cvss") s.sort(function (a, b) { return (b.cvss || 0) - (a.cvss || 0); });
    else if (o === "epss") s.sort(function (a, b) { return (b.epss || 0) - (a.epss || 0); });
    return s;
  }
  ordSel.addEventListener("change", function () {
    state.order = ordSel.value; render(); writeHash(); });
  function syncToggleUI() {
    Object.keys(toggles).forEach(function (k) {
      document.getElementById(toggles[k])
        .classList.toggle("active", !!state[k]);
    });
  }
  selC.addEventListener("change", function () {
    state.c = selC.value; render(); writeHash(); });
  selS.addEventListener("change", function () {
    state.sector = selS.value; render(); writeHash(); });
  selA.addEventListener("change", function () {
    state.actor = selA.value; render(); writeHash(); });
  fromEl.addEventListener("change", function () {
    state.from = fromEl.value; render(); writeHash(); });
  toEl.addEventListener("change", function () {
    state.to = toEl.value; render(); writeHash(); });
  Object.keys(toggles).forEach(function (k) {
    document.getElementById(toggles[k]).addEventListener("click", function () {
      state[k] = state[k] ? 0 : 1;
      syncToggleUI(); render(); writeHash();
    });
  });
  document.getElementById("f-reset").addEventListener("click", function () {
    state = { cat: "all", q: "", c: "", sector: "", actor: "",
              kev: 0, cve: 0, epss: 0, ssvc: 0, map: 0, from: "", to: "",
              order: "" };
    selC.value = ""; selS.value = ""; selA.value = "";
    fromEl.value = ""; toEl.value = ""; searchEl.value = "";
    ordSel.value = "";
    buttons.forEach(function (x) {
      x.classList.toggle("active", x.getAttribute("data-cat") === "all"); });
    syncToggleUI(); render(); writeHash();
  });

  // URL-hash state: shareable views (#f=sweden&q=...)
  function writeHash() {
    var h = "";
    if (state.cat !== "all") h += "f=" + state.cat;
    if (state.c) h += (h ? "&" : "") + "c=" + state.c;
    if (state.q) h += (h ? "&" : "") + "q=" + encodeURIComponent(state.q);
    if (state.sector)
      h += (h ? "&" : "") + "sector=" + encodeURIComponent(state.sector);
    if (state.actor)
      h += (h ? "&" : "") + "actor=" + encodeURIComponent(state.actor);
    if (state.kev) h += (h ? "&" : "") + "kev=1";
    if (state.cve) h += (h ? "&" : "") + "cve=1";
    if (state.epss) h += (h ? "&" : "") + "epss=1";
    if (state.ssvc) h += (h ? "&" : "") + "ssvc=1";
    if (state.map) h += (h ? "&" : "") + "map=1";
    if (state.from) h += (h ? "&" : "") + "from=" + state.from;
    if (state.to) h += (h ? "&" : "") + "to=" + state.to;
    if (state.order) h += (h ? "&" : "") + "order=" + state.order;
    try {
      history.replaceState(null, "", h ? "#" + h
        : location.pathname + location.search);
    } catch (e) { /* file:// or ancient browser - non-fatal */ }
  }
  function applyHash() {
    var h = location.hash.replace(/^#/, "");
    var f = (h.match(/(?:^|&)f=([a-z]+)/) || [])[1];
    var c = (h.match(/(?:^|&)c=([A-Za-z]{2}|global)/) || [])[1];
    var q = (h.match(/(?:^|&)q=([^&]*)/) || [])[1];
    // Hash is the source of truth: unknown dimensions reset, and the URL
    // is normalised afterwards so garbage like #f=null cannot linger.
    if (f && ["all", "sweden", "government", "vuln"].indexOf(f) !== -1) {
      state.cat = f;
    } else {
      state.cat = "all";
    }
    state.c = c ? (c === "global" ? "global" : c.toUpperCase()) : "";
    var sect = (h.match(/(?:^|&)sector=([^&]*)/) || [])[1] || "";
    var act = (h.match(/(?:^|&)actor=([^&]*)/) || [])[1] || "";
    try { sect = decodeURIComponent(sect); } catch (e) { }
    try { act = decodeURIComponent(act); } catch (e) { }
    state.sector = sect;
    state.actor = act;
    state.kev = /(?:^|&)kev=1/.test(h) ? 1 : 0;
    state.cve = /(?:^|&)cve=1/.test(h) ? 1 : 0;
    state.epss = /(?:^|&)epss=1/.test(h) ? 1 : 0;
    state.ssvc = /(?:^|&)ssvc=1/.test(h) ? 1 : 0;
    state.map = /(?:^|&)map=1/.test(h) ? 1 : 0;
    state.from = (h.match(/(?:^|&)from=(\\d{4}-\\d{2}-\\d{2})/) || [])[1] || "";
    state.to = (h.match(/(?:^|&)to=(\\d{4}-\\d{2}-\\d{2})/) || [])[1] || "";
    state.order = (h.match(/(?:^|&)order=([a-z]+)/) || [])[1] || "";
    if (["oldest", "title", "ztitle", "cvss", "epss"].indexOf(state.order) === -1)
      state.order = "";
    if (selC) selC.value = state.c;
    if (selS) selS.value = state.sector;
    if (selA) selA.value = state.actor;
    if (fromEl) fromEl.value = state.from;
    if (toEl) toEl.value = state.to;
    if (ordSel) ordSel.value = state.order;
    syncToggleUI();
    if (q) {
      try { searchEl.value = decodeURIComponent(q.replace(/\\+/g, " ")); }
      catch (e) { searchEl.value = q; }
      state.q = searchEl.value.trim().toLowerCase();
    } else {
      searchEl.value = "";
      state.q = "";
    }
    buttons.forEach(function (x) {
      x.classList.toggle("active", x.getAttribute("data-cat") === state.cat);
    });
    render();
    writeHash();
  }
  window.addEventListener("hashchange", applyHash);
  applyHash();

  // CSV/JSON export of the current filtered view
  function csvQ(v) {
    return '"' + String(v === undefined || v === null ? "" : v)
      .replace(/"/g, '""') + '"';
  }
  function download(name, text, mime) {
    var b = new Blob([text], { type: mime });
    var u = URL.createObjectURL(b);
    var a = document.createElement("a");
    a.href = u; a.download = name;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(u); }, 1000);
  }
  function exportRows(fmt) {
    var rows = orderRows(payload.incidents.filter(matches));
    if (fmt === "json") {
      download("threat-feed.json", JSON.stringify(rows, null, 2),
               "application/json");
      return;
    }
    var cols = ["date", "category", "title", "countries", "actors",
                "cve_ids", "sector", "sources", "summary"];
    var lines = [cols.join(",")];
    rows.forEach(function (r) {
      lines.push(cols.map(function (c) {
        var v = r[c];
        if (v !== undefined && v !== null && typeof v !== "string")
          v = v.join("; ");
        return csvQ(v);
      }).join(","));
    });
    download("threat-feed.csv", lines.join("\\r\\n"), "text/csv");
  }
  document.getElementById("export-csv").addEventListener("click", function () {
    exportRows("csv");
  });
  document.getElementById("export-json").addEventListener("click", function () {
    exportRows("json");
  });

  // freshness badge (build age, client-computed)
  (function () {
    var node = document.getElementById("freshness");
    if (!node || !payload.generated) return;
    var t = Date.parse(payload.generated);
    if (isNaN(t)) return;
    var hrs = (Date.now() - t) / 3600000;
    var txt, cls;
    if (hrs < 0) { txt = "generated " + payload.generated; cls = "chip"; }
    else if (hrs < 24) { txt = "fresh · " + Math.floor(hrs) + "h old"; cls = "chip fresh"; }
    else if (hrs < 48) { txt = "aging · " + Math.floor(hrs) + "h old"; cls = "chip warn"; }
    else { txt = "stale · " + Math.floor(hrs / 24) + "d old"; cls = "chip stale"; }
    node.className = cls;
    node.textContent = txt;
  })();

  render();
})();
</script>
<script>
/* Density preference (spacing-only, persisted per browser) +
   change-explaining motion (one soft entrance on the diff panel). */
(function () {
  "use strict";
  var KEY = "ml-density";
  var btn = document.getElementById("density-toggle");
  function apply(mode) {
    if (mode === "compact")
      document.documentElement.setAttribute("data-density", "compact");
    else
      document.documentElement.removeAttribute("data-density");
    if (btn) {
      btn.textContent = mode === "compact" ? "Comfortable" : "Compact";
      btn.setAttribute("aria-pressed", mode === "compact" ? "true" : "false");
    }
  }
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  apply(saved === "compact" ? "compact" : "comfortable");
  if (btn) btn.addEventListener("click", function () {
    var next = document.documentElement.getAttribute("data-density") === "compact"
      ? "comfortable" : "compact";
    apply(next);
    try { localStorage.setItem(KEY, next); } catch (e) {}
  });
  var changed = document.getElementById("changed-body");
  if (changed && changed.textContent.trim() &&
      !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    changed.classList.add("flash");
  }
})();
</script>
</body>
</html>
"""


# ---- Multi-page split: overview (HTML) + ACTIVITY_HTML + ACTORS_HTML ----
# Progressive disclosure: the overview page carries only summary-grade data
# in a size-encoded bento grid (card size = importance); detail lives on
# activity.html and actors.html. All slices below run at import time against
# the original single-page template, then the templates are reassembled.
def _cut(s, start, end):
    i = s.index(start)
    j = s.index(end, i)
    return s[i:j]

_orig = HTML
CSS = _cut(_orig, "<style>", "</style>")
FEED_SCRIPT = _cut(_orig, '<script>\n(function () {\n  "use strict";\n  var payload', "</script>")
DENSITY_SCRIPT = _cut(_orig, "<script>\n/* Density preference", "</script>")
FRESHNESS_JS = _cut(_orig, "  // freshness badge", "  render();")
FOOTER = _cut(_orig, "  <footer>", "</footer>") + "</footer>"

# Section slices from the original template (order matters for _cut markers)
_chart = _cut(_orig, '  <h2>Activity</h2>', '  <h2>Where it happens</h2>')
_country = _cut(_orig, '  <h2>Where it happens</h2>', '  <h2>Vulnerability feed</h2>')
_xref = _cut(_orig, '  <h2>Vulnerability feed</h2>', '  <h2>Threat feed</h2>')
_feed = _cut(_orig, '  <h2>Threat feed</h2>', '  <h2>Sweden exposure map</h2>')
_watch = _cut(_orig, '  <h2>Watchlist</h2>', '  <h2>Top exposed — this week</h2>')
_actors = _cut(_orig, '  <h2>Actors</h2>', '<footer>')

# Bento-grid + component CSS for the overview page (appended to shared CSS)
CSS = CSS + """
  /* Overview bento grid — card size encodes importance (lg > md > sm) */
  .bento { display:grid; grid-template-columns:repeat(6,1fr); gap:12px;
           margin-top:16px; align-items:start; }
  .card { border:1px solid var(--border); border-radius:var(--radius);
          background:var(--panel); padding:14px; min-width:0; }
  .card h3 { margin:0 0 10px; font-size:12px; text-transform:uppercase;
             letter-spacing:.08em; color:var(--muted); font-weight:600; }
  .card-lg { grid-column:span 4; grid-row:span 2; }
  .card-md { grid-column:span 2; }
  .card-sm { grid-column:span 2; }
  .card p { margin:0 0 8px; font-size:13px; }
  .wl-mini { list-style:none; margin:0; padding:0; }
  .wl-mini li { display:flex; align-items:center; gap:6px; flex-wrap:wrap;
                padding:6px 0; border-bottom:1px solid var(--hairline);
                font-size:13px; }
  .wl-mini li:last-child { border-bottom:none; }
  .deeps { list-style:none; margin:0; padding:0; font-size:13px; }
  .deeps li { margin:0 0 10px; }
  .deeps li span { display:block; color:var(--muted); font-size:12px; }
  .trend-wrap svg { width:100%; height:auto; }
  .navlinks .here { color:var(--text); font-weight:600; }
  @media (max-width:900px) {
    .bento { grid-template-columns:repeat(2,1fr); }
    .card-lg, .card-md { grid-column:span 2; }
    .card-sm { grid-column:span 1; }
    .card-lg { grid-row:auto; }
  }
  @media (max-width:560px) {
    .bento { grid-template-columns:1fr; }
    .card-lg, .card-md, .card-sm { grid-column:span 1; }
  }
  /* Extended filter controls (feed filter bar + per-table row filters) */
  .controls select, .controls input[type="date"] {
    background:var(--bg); color:var(--text); border:1px solid var(--border);
    border-radius:6px; padding:6px 8px; font-size:13px; }
  .dlabel { color:var(--muted); font-size:12px; display:flex; gap:4px;
            align-items:center; }
  .daterange { display:flex; gap:10px; flex-wrap:nowrap; }
  /* Sortable table headers (click to sort, click again to reverse) */
  th.sortable { cursor:pointer; user-select:none; white-space:nowrap; }
  th.sortable:hover { color:var(--blue); }
  th[aria-sort="ascending"]::after { content:" \\25B2"; font-size:10px; }
  th[aria-sort="descending"]::after { content:" \\25BC"; font-size:10px; }
  .tfilter { background:var(--bg); color:var(--text);
             border:1px solid var(--border); border-radius:6px;
             padding:6px 10px; font-size:13px; margin:8px 0 2px;
             width:100%; max-width:420px; }
  .tfilter::placeholder { color:var(--muted); }
  a.kpi { display:block; text-decoration:none; color:inherit; }
  a.kpi:hover { border-color:var(--blue); }
  a.kpi:hover .kpi-n { color:var(--blue); }
"""
CSS = CSS + "\n</style>"

_head_i = _orig.index("<style>")
_head_j = _orig.index("</style>") + len("</style>")
_body_i = _orig.index("<body>")
# HEAD ends with the literal "<body>" tag
HEAD = _orig[:_head_i] + "__CSS__" + _orig[_head_j:_body_i]

# Generic per-table row filter: any input.tfilter hides the <tr> rows of the
# table inside its .twrap wrapper that do not contain the typed text.
TFILTER_JS = (
    '<script>\n(function () {\n  "use strict";\n'
    '  Array.prototype.forEach.call('
    'document.querySelectorAll("input.tfilter"), function (inp) {\n'
    '    inp.addEventListener("input", function () {\n'
    '      var box = inp.closest ?\n'
    '        (inp.closest(".twrap") || inp.parentElement) : inp.parentElement;\n'
    '      if (!box) return;\n'
    '      var tbl = box.querySelector("table");\n'
    '      if (!tbl) return;\n'
    '      var q = inp.value.trim().toLowerCase();\n'
    '      Array.prototype.forEach.call(tbl.querySelectorAll("tr"), function (tr) {\n'
    '        if (tr.querySelector("th")) return;\n'
    '        tr.style.display = (!q || tr.textContent.toLowerCase()'
    '.indexOf(q) !== -1) ? "" : "none";\n'
    '      });\n'
    '    });\n'
    '  });\n'
    '})();\n</script>\n')

# Clickable table headers: sorts the table rows by the clicked column.
# Column type is detected per click (date / numeric / string) so scores,
# dates and names all sort sensibly; repeated clicks reverse the direction.
SORT_JS = (
    '<script>\n(function () {\n  "use strict";\n'
    '  function cellVal(tr, i) {\n'
    '    var c = tr.cells[i];\n'
    '    return c ? c.textContent.trim() : "";\n'
    '  }\n'
    '  function num(v) {\n'
    '    var m = String(v).replace(/,/g, "")'
    '.match(/[-+]?[0-9]*\\.?[0-9]+/);\n'
    '    return m ? parseFloat(m[0]) : 0;\n'
    '  }\n'
    '  function colType(rows, idx) {\n'
    '    var vals = [];\n'
    '    rows.forEach(function (r) { var v = cellVal(r, idx); if (v) vals.push(v); });\n'
    '    if (!vals.length) return "str";\n'
    '    var dateRe = /^\\d{4}-\\d{2}-\\d{2}/;\n'
    '    var numRe = /^[-+]?[0-9][0-9.,]*%?$/;\n'
    '    var nD = vals.filter(function (v) { return dateRe.test(v); }).length;\n'
    '    var nN = vals.filter(function (v) { return numRe.test(v); }).length;\n'
    '    if (nD >= vals.length * 0.6) return "date";\n'
    '    if (nN >= vals.length * 0.6) return "num";\n'
    '    return "str";\n'
    '  }\n'
    '  Array.prototype.forEach.call('
    'document.querySelectorAll("table thead th"), function (th) {\n'
    '    var tbl = th.closest("table");\n'
    '    var tbody = tbl && tbl.tBodies[0];\n'
    '    if (!tbody) return;\n'
    '    var idx = th.cellIndex;\n'
    '    th.classList.add("sortable");\n'
    '    th.title = "Click to sort by this column — click again to reverse";\n'
    '    th.addEventListener("click", function () {\n'
    '      var dir = th.getAttribute("aria-sort") === "ascending" ? -1 : 1;\n'
    '      Array.prototype.forEach.call(tbl.querySelectorAll("thead th"), function (o) {\n'
    '        o.removeAttribute("aria-sort");\n'
    '      });\n'
    '      th.setAttribute("aria-sort", dir === 1 ? "ascending" : "descending");\n'
    '      var rows = Array.prototype.slice.call(tbody.rows);\n'
    '      var type = colType(rows, idx);\n'
    '      rows.sort(function (a, b) {\n'
    '        var va = cellVal(a, idx), vb = cellVal(b, idx);\n'
    '        var r = (type === "num")\n'
    '          ? num(va) - num(vb)\n'
    '          : va.localeCompare(vb, undefined, { numeric: true, sensitivity: "base" });\n'
    '        return dir * r;\n'
    '      });\n'
    '      rows.forEach(function (tr) { tbody.appendChild(tr); });\n'
    '    });\n'
    '  });\n'
    '})();\n</script>\n')

SHARED_JS = (
    '<script type="application/json" id="feed-data">__GEN_JSON__</script>\n'
    '<script>\n(function () {\n  "use strict";\n'
    '  var payload = JSON.parse(document.getElementById("feed-data").textContent);\n'
    + FRESHNESS_JS + '\n})();\n</script>\n'
    + TFILTER_JS
    + SORT_JS
    + DENSITY_SCRIPT + '\n</script>\n')

DENSITY_BTN = (
    '      <button class="fbtn" id="density-toggle" style="margin-left:auto"\n'
    '              aria-pressed="false"\n'
    '              title="Toggle table and card density (saved per browser)">Compact</button>\n')

# --- Overview page: summary-grade data only, size-encoded hierarchy
NEW_BODY = (
    '\n<div class="wrap">\n'
    '  <header>\n'
    '    <h1>Makise Lab — Threat Board</h1>\n'
    '    <p class="sub">Public mirror of the lab threat archive: incidents, exploited\n'
    '       vulnerabilities, and the Sweden exposure map. Data window: __DATE_RANGE__.</p>\n'
    '    <div class="navlinks">\n'
    '      <span class="here">Overview</span>\n'
    '      <a href="./activity.html">Activity</a>\n'
    '      <a href="./actors.html">Actors</a>\n'
    '      <a href="./vulnmap.html">Map</a>\n'
    '      <a href="./changelog.html">Changelog</a>\n'
    '      <a href="__REPO_URL__">Repository</a>\n'
    '      <span class="chip" id="freshness" style="margin-left:6px"></span>\n'
    + DENSITY_BTN +
    '    </div>\n'
    '  </header>\n'
    '\n  <div class="kpis">__KPI__</div>\n'
    '\n  <div class="bento">\n'
    '    <section class="card card-lg">\n'
    '      <h3>Top exposed — this week</h3>\n'
    '      <div class="twrap"><input class="tfilter" type="search" '
    'placeholder="Filter rows…">\n'
    '      <div style="overflow:auto;max-height:430px">__TOP_EXPOSED__</div></div>\n'
    '      <div class="note">Explainable triage score (KEV, ransomware, CVSS, EPSS,\n'
    '        SSVC, recency, sources) — a hint, not a severity model.\n'
    '        <a href="./activity.html">Full activity &amp; feed &rarr;</a></div>\n'
    '    </section>\n'
    '    <section class="card card-md">\n'
    '      <h3>What changed</h3>\n'
    '      <div class="note" style="margin-top:0">Previous build: __CHANGED_SINCE__</div>\n'
    '      <div id="changed-body" style="overflow:auto;max-height:300px">__CHANGED_BODY__</div>\n'
    '    </section>\n'
    '    <section class="card card-sm">\n'
    '      <h3>Watchlist</h3>\n'
    '      __WATCHLIST_COMPACT__\n'
    '      <div class="note">Saved views, re-evaluated every build.\n'
    '        <a href="./activity.html">Details &rarr;</a></div>\n'
    '    </section>\n'
    '    <section class="card card-sm">\n'
    '      <h3>Exposure trend</h3>\n'
    '      <div class="trend-wrap">__TREND__</div>\n'
    '      <div class="note">Mean &amp; max exposure per build\n'
    '        (state/build-history.jsonl).</div>\n'
    '    </section>\n'
    '    <section class="card card-sm">\n'
    '      <h3>Sweden exposure map</h3>\n'
    '      <p>__MAP_INC__ Sweden incidents &middot; __MAP_GEO__ geocoded &middot;\n'
    '      __MAP_ASSETS__ curated assets.</p>\n'
    '      <a class="biglink" href="./vulnmap.html">Open the map &rarr;</a>\n'
    '    </section>\n'
    '    <section class="card card-sm">\n'
    '      <h3>Deep dives</h3>\n'
    '      <ul class="deeps">\n'
    '        <li><a href="./activity.html">Activity &amp; vulnerability feed &rarr;</a>\n'
    '          <span>charts, full filterable feed, KEV cross-reference</span></li>\n'
    '        <li><a href="./actors.html">Actors &rarr;</a>\n'
    '          <span>attribution table</span></li>\n'
    '        <li><a href="__REPO_URL__">Source repository &rarr;</a>\n'
    '          <span>builder, dataset, state</span></li>\n'
    '      </ul>\n'
    '    </section>\n'
    '  </div>\n'
    '\n' + FOOTER + '\n</div>\n' + SHARED_JS + '</body>\n</html>\n')

HTML = HEAD + NEW_BODY

# --- Activity page: charts, full interactive feed, tables (deep-dive level)
ACT_BODY = (
    '\n<div class="wrap">\n'
    '  <header>\n'
    '    <h1>Makise Lab — Threat Board</h1>\n'
    '    <p class="sub">Activity &amp; vulnerability detail — charts, the full\n'
    '       filterable feed, and the KEV cross-reference. Data window: __DATE_RANGE__.</p>\n'
    '    <div class="navlinks">\n'
    '      <a href="./index.html">Overview</a>\n'
    '      <span class="here">Activity</span>\n'
    '      <a href="./actors.html">Actors</a>\n'
    '      <a href="./vulnmap.html">Map</a>\n'
    '      <a href="./changelog.html">Changelog</a>\n'
    '      <a href="__REPO_URL__">Repository</a>\n'
    '      <span class="chip" id="freshness" style="margin-left:6px"></span>\n'
    + DENSITY_BTN +
    '    </div>\n'
    '  </header>\n'
    '\n' + _chart + '\n' + _country + '\n' + _feed + '\n' + _xref + '\n'
    + _watch + '\n' + FOOTER + '\n</div>\n'
    + '<script type="application/json" id="feed-data">__FEED_DATA__</script>\n'
    + FEED_SCRIPT + '</script>\n'
    + TFILTER_JS
    + SORT_JS
    + DENSITY_SCRIPT + '\n</script>\n</body>\n</html>\n')

ACTIVITY_HTML = (HEAD + ACT_BODY).replace(
    "<title>Makise Lab — Threat Board</title>",
    "<title>Activity — Makise Lab</title>")

# --- Actors page: attribution table only
ACTORS_BODY = (
    '\n<div class="wrap">\n'
    '  <header>\n'
    '    <h1>Makise Lab — Threat Board</h1>\n'
    '    <p class="sub">Actor attribution detail. Data window: __DATE_RANGE__.</p>\n'
    '    <div class="navlinks">\n'
    '      <a href="./index.html">Overview</a>\n'
    '      <a href="./activity.html">Activity</a>\n'
    '      <span class="here">Actors</span>\n'
    '      <a href="./vulnmap.html">Map</a>\n'
    '      <a href="./changelog.html">Changelog</a>\n'
    '      <a href="__REPO_URL__">Repository</a>\n'
    '      <span class="chip" id="freshness" style="margin-left:6px"></span>\n'
    + DENSITY_BTN +
    '    </div>\n'
    '  </header>\n'
    '\n' + _actors + FOOTER + '\n</div>\n'
    + SHARED_JS + '</body>\n</html>\n')

ACTORS_HTML = (HEAD + ACTORS_BODY).replace(
    "<title>Makise Lab — Threat Board</title>",
    "<title>Actors — Makise Lab</title>")
def main():
    incidents, incidents_path = load_incidents()
    kev, kev_prov = fetch_kev()
    actors = {}
    if os.path.exists(ACTORS_PATH):
        try:
            with open(ACTORS_PATH, encoding="utf-8") as f:
                actors = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            sys.stderr.write("warning: actors.json unreadable (%s); skipping\n" % e)
    geo = None
    if os.path.exists(GEOJSON_PATH):
        try:
            with open(GEOJSON_PATH, encoding="utf-8") as f:
                geo = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            sys.stderr.write("warning: vulnmap.geojson unreadable (%s); skipping\n" % e)
    prev = None
    if os.path.exists(SNAPSHOT_PATH):
        try:
            with open(SNAPSHOT_PATH, encoding="utf-8") as f:
                prev = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            sys.stderr.write("warning: last-snapshot.json unreadable (%s); "
                             "treating as first build\n" % e)
    watch = []
    if os.path.exists(WATCHLIST_PATH):
        try:
            with open(WATCHLIST_PATH, encoding="utf-8") as f:
                watch = json.load(f)
            if not isinstance(watch, list):
                sys.stderr.write("warning: watchlist.json is not a list; "
                                 "treating as empty\n")
                watch = []
        except (json.JSONDecodeError, OSError) as e:
            sys.stderr.write("warning: watchlist.json unreadable (%s); "
                             "rendering empty\n" % e)
    pages, snapshot = render(incidents, kev, kev_prov, actors, geo, prev, watch)
    for _name, _text in pages.items():
        with open(os.path.join(SITE, _name), "w", encoding="utf-8") as f:
            f.write(_text)
    try:
        os.makedirs(os.path.dirname(SNAPSHOT_PATH), exist_ok=True)
        with open(SNAPSHOT_PATH, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, ensure_ascii=False)
    except OSError as e:
        sys.stderr.write("warning: snapshot write failed (%s)\n" % e)
    print("wrote %s (%d bytes total, %d incidents, KEV v%s [%s])"
          % (", ".join(sorted(pages)), sum(len(t) for t in pages.values()),
             len(incidents), kev.get("catalogVersion", "?"),
             kev_prov["mode"]))


if __name__ == "__main__":
    main()