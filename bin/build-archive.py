#!/usr/bin/env python3
"""Makise Lab archive builder — stdlib-only, idempotent.

Copies fresh digest reports out of the Hermes scratch dir (which prunes
after 24h idle) into the permanent site tree, reads the append-only
incident dataset, and regenerates index.html. Run hourly by
lab-archive-build.timer; safe to run manually at any time.
"""
import datetime
import html
import json
import pathlib
import shutil

HOME = pathlib.Path('/home/hermes')
SCRATCH = HOME / '.hermes/cache/scratch'
DATASET = HOME / '.hermes/cache/threat-dataset/incidents.jsonl'
SITE = HOME / 'lab-archive' / 'site'
SRC = HOME / 'lab-archive' / 'src'
REPORTS = SITE / 'reports'
DATA = SITE / 'data'

CAT_LABEL = {
    'sweden': 'Sweden',
    'government': 'Government',
    'vuln': 'Vulnerability',
}

e = html.escape


def collect_reports():
    """Copy new/changed digest reports from scratch into the site tree."""
    REPORTS.mkdir(parents=True, exist_ok=True)
    copied = 0
    for src in sorted(SCRATCH.glob('cyber-digest-*')):
        if src.suffix not in ('.html', '.md') or not src.is_file():
            continue
        dst = REPORTS / src.name
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            continue
        shutil.copy2(src, dst)
        copied += 1
    return copied


def read_dataset():
    if not DATASET.exists():
        return []
    rows = []
    for line in DATASET.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def short(s, n=140):
    s = str(s or '')
    return s if len(s) <= n else s[: n - 1] + '\u2026'


def slugify(s):
    keep = []
    for ch in str(s).lower():
        if ch.isalnum():
            keep.append(ch)
        elif ch in ' -_' and keep and keep[-1] != '-':
            keep.append('-')
    return ''.join(keep).strip('-')[:60]


def detail_filename(date_str, title):
    base = slugify(title) or 'record'
    return f'{date_str}-{base}.html'


def build_details(rows):
    """One static page per dataset record; returns filename per row (index-aligned)."""
    d = SITE / 'detail'
    d.mkdir(parents=True, exist_ok=True)
    seen = {}
    names = []
    pages = []
    for r in rows:
        date_str = str(r.get('date', '?'))[:10]
        slug = detail_filename(date_str, r.get('title'))[:-5]
        if slug in seen:
            seen[slug] += 1
            slug = f'{slug}-{seen[slug]}'
        else:
            seen[slug] = 0
        name = slug + '.html'
        names.append(name)

        def lst(v):
            if isinstance(v, list):
                return ', '.join(str(x) for x in v) or '\u2014'
            return str(v or '\u2014')

        src_items = r.get('sources') or []
        src_html = '\n'.join(
            '<li><a href="{u}" rel="noopener">{u}</a></li>'.format(u=e(str(s)))
            for s in src_items
        ) or '<li class="muted">none recorded</li>'
        cve_html = ', '.join(str(c) for c in (r.get('cve_ids') or [])) or '\u2014'

        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(short(r.get('title'), 90))} \u2014 Makise Lab Archive</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:760px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.3em; color:#e6edf3; margin:0 0 4px; }}
  .sub {{ color:#8b949e; margin:0 0 24px; font-size:.85em; }}
  .meta {{ background:#161b22; border:1px solid #21262d; border-radius:8px; padding:14px 18px; margin-bottom:20px; }}
  .meta div {{ padding:3px 0; }}
  .meta .k {{ color:#8b949e; display:inline-block; min-width:110px; }}
  h2 {{ font-size:1.05em; color:#e6edf3; margin:24px 0 8px; }}
  ul {{ margin:4px 0; padding-left:20px; word-break:break-all; }}
  a {{ color:#58a6ff; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  .muted {{ color:#8b949e; }}
  .nav {{ margin-top:32px; padding-top:12px; border-top:1px solid #21262d; font-size:.9em; }}
  footer {{ margin-top:40px; color:#484f58; font-size:.8em; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>{e(str(r.get('title') or '?'))}</h1>
  <p class="sub">incident detail page \u00b7 generated {e(datetime.datetime.now(datetime.timezone.utc).astimezone().strftime('%Y-%m-%d %H:%M %Z'))} \u00b7 rebuilt hourly</p>

  <div class="meta">
    <div><span class="k">Date</span> {e(date_str)}</div>
    <div><span class="k">Category</span> {e(CAT_LABEL.get(r.get('category'), str(r.get('category') or '?')))}</div>
    <div><span class="k">Actors</span> {e(lst(r.get('actors')))}</div>
    <div><span class="k">Sector</span> {e(lst(r.get('sector')))}</div>
    <div><span class="k">Countries</span> {e(lst(r.get('countries')))}</div>
    <div><span class="k">CVEs</span> {e(cve_html)}</div>
  </div>

  <h2>Summary</h2>
  <p>{e(str(r.get('summary') or '\u2014'))}</p>

  <h2>Sources</h2>
  <ul>
{src_html}
  </ul>

  <!--NAV-->
  <footer><a href="../index.html">\u2190 back to archive index</a> \u00b7 rendered from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
        pages.append((d / name, page))
    # prev/next navigation between adjacent incidents, ordered newest-first by date
    dates = [str(r.get('date', '?'))[:10] for r in rows]
    order = sorted(range(len(rows)), key=lambda i: dates[i], reverse=True)
    nav_by_name = {}
    for pos, i in enumerate(order):
        newer = names[order[pos - 1]] if pos > 0 else None
        older = names[order[pos + 1]] if pos < len(order) - 1 else None
        nav_by_name[names[i]] = (newer, older)
    for path, page in pages:
        newer, older = nav_by_name.get(path.name, (None, None))
        parts = []
        if newer:
            parts.append('<a href="{n}">\u2190 Newer incident</a>'.format(n=e(newer)))
        if older:
            parts.append('<a href="{n}">Older incident \u2192</a>'.format(n=e(older)))
        nav = '<div class="nav">' + ' \u00b7 '.join(parts) + '</div>' if parts else ''
        path.write_text(page.replace('<!--NAV-->', nav), encoding='utf-8')
    return names


def build(rows, detail_names=None):
    SITE.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    if DATASET.exists():
        shutil.copy2(DATASET, DATA / 'incidents.jsonl')
    link_health = DATASET.parent / 'link-health.json'
    if link_health.exists():
        shutil.copy2(link_health, DATA / 'link-health.json')
    actors_json = DATASET.parent / 'actors.json'
    if actors_json.exists():
        shutil.copy2(actors_json, DATA / 'actors.json')
    # CSV export of the dataset (one-click spreadsheet download)
    if rows:
        import csv as _csv
        cols = ['date', 'category', 'title', 'actors', 'sector', 'countries',
                'cve_ids', 'sources', 'summary']
        with open(DATA / 'incidents.csv', 'w', newline='', encoding='utf-8') as fh:
            w = _csv.writer(fh)
            w.writerow(cols)
            for r in rows:
                w.writerow([(';' . join(r.get(c, []) or []) if isinstance(r.get(c), list)
                             else r.get(c, '')) for c in cols])

    by_cat, by_month = {}, {}
    for r in rows:
        c = r.get('category', '?')
        by_cat[c] = by_cat.get(c, 0) + 1
        m = str(r.get('date', '?'))[:7]
        by_month[m] = by_month.get(m, 0) + 1

    # map each row object -> its detail filename (index-aligned from build_details)
    det_by_id = {}
    if detail_names:
        for r, nm in zip(rows, detail_names):
            det_by_id[id(r)] = nm

    recent = sorted(rows, key=lambda r: str(r.get('date', '')), reverse=True)[:25]
    reports = sorted(REPORTS.glob('cyber-digest-*.html'), reverse=True)
    deep_dives = sorted(
        (p for p in REPORTS.glob('*.html') if not p.name.startswith('cyber-digest-')),
        key=lambda p: p.name, reverse=True,
    )
    now = datetime.datetime.now(datetime.timezone.utc).astimezone()

    e = html.escape
    stat_cards = [
        ('Total incidents', str(len(rows))),
        ('Sweden', str(by_cat.get('sweden', 0))),
        ('Government', str(by_cat.get('government', 0))),
        ('Vulnerabilities', str(by_cat.get('vuln', 0))),
        ('Reports archived', str(len(reports) + len(deep_dives))),
    ]
    cards_html = '\n'.join(
        f'    <div class="card"><div class="num">{e(v)}</div><div class="lbl">{e(k)}</div></div>'
        for k, v in stat_cards
    )

    if recent:
        def title_cell(r):
            t = e(short(r.get('title')))
            nm = det_by_id.get(id(r))
            if nm:
                return f'<a href="detail/{e(nm)}">{t}</a>'
            return t

        rows_html = '\n'.join(
            '<tr><td>{d}</td><td>{c}</td><td>{t}</td><td>{v}</td></tr>'.format(
                d=e(str(r.get('date', '?'))[:10]),
                c=e(CAT_LABEL.get(r.get('category'), r.get('category', '?'))),
                t=title_cell(r),
                v=e(', '.join(r.get('cve_ids') or []) or '\u2014'),
            )
            for r in recent
        )
        table = (
            '<table><thead><tr><th>Date</th><th>Category</th><th>Incident</th>'
            '<th>CVEs</th></tr></thead><tbody>' + rows_html + '</tbody></table>'
        )
    else:
        table = (
            '<p class="muted">No data points yet. The 07:30 digest job appends one '
            'line per incident to the dataset on each run; first entry lands with '
            'tomorrow morning\u2019s digest.</p>'
        )

    if reports:
        rep_html = '\n'.join(
            '<li><a href="reports/{n}">{d}</a></li>'.format(n=e(p.name), d=e(p.name.replace('cyber-digest-', '').replace('.html', '')))
            for p in reports
        )
        rep_list = '<ul class="reports">' + rep_html + '</ul>'
    else:
        rep_list = '<p class="muted">No reports archived yet.</p>'

    def page_title(p):
        """Extract <title> text from an HTML file; fall back to filename."""
        try:
            head = p.read_text(encoding='utf-8', errors='replace')[:4000]
        except OSError:
            return p.stem
        low = head.lower()
        i = low.find('<title>')
        j = low.find('</title>', i + 7) if i >= 0 else -1
        if i >= 0 and j > i:
            t = head[i + 7:j].strip()
            if t:
                return t
        return p.stem

    if deep_dives:
        dd_html = '\n'.join(
            '<li><a href="reports/{n}">{t}</a></li>'.format(n=e(p.name), t=e(page_title(p)))
            for p in deep_dives
        )
        dd_list = '<ul class="reports">' + dd_html + '</ul>'
    else:
        dd_list = '<p class="muted">No deep dives yet.</p>'

    months = ', '.join(f'{e(m)}: {by_month[m]}' for m in sorted(by_month)) or 'n/a'

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="alternate" type="application/atom+xml" href="feed.xml" title="Makise Lab Threat Archive">
<title>Makise Lab \u2014 Threat Archive</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:960px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.5em; color:#e6edf3; margin:0 0 4px; }}
  h2 {{ font-size:1.1em; color:#e6edf3; margin:36px 0 10px; border-bottom:1px solid #21262d; padding-bottom:6px; }}
  .sub {{ color:#8b949e; margin:0 0 24px; font-size:.9em; }}
  .cards {{ display:flex; flex-wrap:wrap; gap:12px; }}
  .card {{ background:#161b22; border:1px solid #21262d; border-radius:8px; padding:14px 18px; min-width:130px; }}
  .num {{ font-size:1.6em; font-weight:600; color:#58a6ff; }}
  .lbl {{ color:#8b949e; font-size:.8em; margin-top:2px; }}
  table {{ border-collapse:collapse; width:100%; font-size:.9em; }}
  th {{ text-align:left; color:#8b949e; font-weight:500; border-bottom:1px solid #21262d; padding:6px 8px; }}
  td {{ border-bottom:1px solid #1c2128; padding:6px 8px; vertical-align:top; }}
  a {{ color:#58a6ff; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  ul.reports {{ list-style:none; padding:0; margin:0; }}
  ul.reports li {{ padding:4px 0; border-bottom:1px solid #1c2128; }}
  .muted {{ color:#8b949e; }}
  footer {{ margin-top:40px; color:#484f58; font-size:.8em; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Makise Lab \u2014 Threat Archive</h1>
  <p class="sub">Longitudinal observation of the cyber-threat landscape \u00b7 generated {e(now.strftime('%Y-%m-%d %H:%M %Z'))} \u00b7 rebuilt hourly</p>

  <div class="cards">
{cards_html}
  </div>

  <h2>Recent incidents</h2>
  <p><input id="q" type="search" placeholder="Filter by date, category, title, CVE\u2026" style="background:#161b22;border:1px solid #21262d;border-radius:6px;color:#c9d1d9;padding:6px 10px;width:100%;max-width:420px;" /> <span id="fcount" class="muted"></span></p>
  {table}
  <p class="muted">By month: {months}</p>

  <h2>Digest reports</h2>
  {rep_list}

  <h2>Deep dives</h2>
  {dd_list}

  <h2>Raw data</h2>
  <p><a href="data/incidents.jsonl">incidents.jsonl</a> \u2014 append-only dataset (one JSON object per line)</p>
  <p><a href="data/incidents.csv">incidents.csv</a> \u2014 same data as CSV (spreadsheet-ready)</p>
  <p><a href="data/link-health.json">link-health.json</a> \u2014 source-link verification status</p>
  <p><a href="data/actors.json">actors.json</a> \u2014 canonical actor alias table (maps variant spellings to one name)</p>
  <p><a href="data/sha256sums.txt">sha256sums.txt</a> \u2014 sha256 checksum of every file in the served tree (integrity baseline)</p>
  <p><a href="feed.xml">feed.xml</a> \u2014 Atom feed of incidents (subscribe in any feed reader)</p>
  <p><a href="reports.xml">reports.xml</a> \u2014 Atom feed of long-form reports (subscribe in any feed reader)</p>
  <p><a href="stats.html">stats.html</a> \u2014 per-month, per-category, per-country, per-sector, per-actor breakdowns</p>
  <p><a href="countries.html">countries.html</a> \u2014 per-country drill-down: every incident grouped by country, linked to detail pages</p>
  <p><a href="new.html">new.html</a> \u2014 incidents not yet covered by the latest cyber-digest report</p>
  <p><a href="camel.html">camel.html</a> \u2014 the Camel Division\u2019s spinning specimen (WebGL, three.js)</p>
  <p><a href="about.html">about.html</a> \u2014 how this lab works (pipeline, components, operating rules)</p>

  <footer>Append-only: nothing here is ever rewritten or deleted. Built by lab-archive-build.timer on the lab machine.</footer>
</div>
<script>
(() => {{
  const q = document.getElementById('q');
  if (!q) return;
  const rows = () => Array.from(document.querySelectorAll('table tbody tr'));
  q.addEventListener('input', () => {{
    const t = q.value.trim().toLowerCase();
    let shown = 0;
    rows().forEach(tr => {{
      const hit = !t || tr.textContent.toLowerCase().includes(t);
      tr.style.display = hit ? '' : 'none';
      if (hit) shown++;
    }});
    const c = document.getElementById('fcount');
    if (c) c.textContent = t ? shown + ' of ' + rows().length + ' shown' : '';
  }});
}})();
</script>
</body>
</html>
"""
    (SITE / 'index.html').write_text(page, encoding='utf-8')


def bar_list(counts, label_fn=None):
    """Render simple CSS bars; counts is a dict {label: n}."""
    if not counts:
        return '<p class="muted">No data yet.</p>'
    mx = max(counts.values()) or 1
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    out = []
    for label, n in items:
        pct = round(100 * n / mx)
        out.append(
            '<div class="barrow"><span class="barlbl">{l}</span>'
            '<span class="bartrack"><span class="barfill" style="width:{p}%"></span></span>'
            '<span class="barval">{n}</span></div>'.format(
                l=e(label_fn(label) if label_fn else label), p=pct, n=n)
        )
    return '<div class="bars">' + '\n'.join(out) + '</div>'


def month_svg(by_month):
    """Inline SVG column chart of incidents per month (no JS)."""
    if not by_month:
        return '<p class="muted">No data yet.</p>'
    months = sorted(by_month)
    vals = [by_month[m] for m in months]
    mx = max(vals) or 1
    bw, gap, h = 46, 14, 120
    w = len(months) * (bw + gap) + gap
    parts = ['<svg viewBox="0 0 {w} {h2}" width="{w}" role="img" aria-label="incidents per month">'.format(w=w, h2=h + 46)]
    for i, (m, v) in enumerate(zip(months, vals)):
        bh = max(2, round(h * v / mx))
        x = gap + i * (bw + gap)
        y = h - bh
        parts.append('<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="3" fill="#58a6ff"/>'.format(x=x, y=y, bw=bw, bh=bh))
        parts.append('<text x="{cx}" y="{ty}" text-anchor="middle" font-size="11" fill="#c9d1d9">{v}</text>'.format(cx=x + bw / 2, ty=y - 5, v=v))
        parts.append('<text x="{cx}" y="{ly}" text-anchor="middle" font-size="10" fill="#8b949e">{m}</text>'.format(cx=x + bw / 2, ly=h + 16, m=m))
    parts.append('</svg>')
    return ''.join(parts)


def cat_trend_svg(rows):
    """Per-category monthly trend: one mini column chart per category (inline SVG, no JS)."""
    from collections import defaultdict
    cm = defaultdict(lambda: defaultdict(int))
    for r in rows:
        m = str(r.get('date', '?'))[:7]
        cm[r.get('category') or '?'][m] += 1
    if not cm:
        return '<p class="muted">No data yet.</p>'
    months = sorted({m for v in cm.values() for m in v})
    out = []
    bw, gap, h = 34, 8, 54
    for cat in sorted(cm):
        vals = [cm[cat].get(m, 0) for m in months]
        mx = max(vals) or 1
        w = len(months) * (bw + gap) + gap
        out.append('<div class="barrow" style="align-items:flex-start">')
        out.append('<span class="barlbl">{}</span>'.format(e(CAT_LABEL.get(cat, cat))))
        out.append('<svg viewBox="0 0 {w} {h2}" width="{w}" role="img" aria-label="{cat} per month">'.format(w=w, h2=h + 30, cat=e(cat)))
        for i, (m, v) in enumerate(zip(months, vals)):
            bh = max(2, round(h * v / mx)) if v else 2
            x = gap + i * (bw + gap)
            y = h - bh
            fill = '#58a6ff' if v else '#21262d'
            out.append('<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="3" fill="{f}"/>'.format(x=x, y=y, bw=bw, bh=bh, f=fill))
            out.append('<text x="{cx}" y="{ty}" text-anchor="middle" font-size="10" fill="#0d1117" font-weight="600">{v}</text>'.format(cx=x + bw / 2, ty=y + 14 if bh >= 14 else y - 4, v=v))
            out.append('<text x="{cx}" y="{ly}" text-anchor="middle" font-size="9" fill="#8b949e">{m}</text>'.format(cx=x + bw / 2, ly=h + 14, m=m))
        out.append('</svg></div>')
    return '<div class="bars">' + ''.join(out) + '</div>'


GEO_CENTROID = {
    'Sweden': (15.0, 62.0),
    'United States': (-98.0, 39.0),
    'France': (2.5, 47.0),
    'Romania': (25.0, 46.0),
    'South Korea': (127.8, 36.5),
    'Europe': (10.0, 52.0),
    'global': None,
}


def geo_svg(by_country):
    """Static equirectangular dot map of the countries field (no JS).

    Real-country entries are projected to dots sized by incident count;
    non-geographic labels (global, regions) are listed beneath the map.
    """
    W, H = 720, 340
    parts = [
        '<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" role="img" '
        'aria-label="geographic distribution of incidents">'.format(w=W, h=H),
        '<rect x="0" y="0" width="{w}" height="{h}" fill="#0d1117" stroke="#21262d"/>'.format(w=W, h=H),
    ]
    # graticule every 30 degrees
    for lon in range(-150, 180, 30):
        x = round((lon + 180) / 360 * W)
        parts.append('<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#161b22"/>'.format(x=x, h=H))
    for lat in range(-60, 90, 30):
        y = round((90 - lat) / 180 * H)
        parts.append('<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#161b22"/>'.format(y=y, w=W))
    mx = max(by_country.values()) or 1
    region_labels = []
    for label, n in sorted(by_country.items(), key=lambda kv: (-kv[1], kv[0])):
        coord = GEO_CENTROID.get(label, None)
        if coord is None:
            region_labels.append((label, n))
            continue
        lon, lat = coord
        x = round((lon + 180) / 360 * W)
        y = round((90 - lat) / 180 * H)
        r = round(6 + 10 * (n / mx) ** 0.5)
        parts.append('<circle cx="{x}" cy="{y}" r="{r}" fill="#58a6ff" fill-opacity="0.55" stroke="#58a6ff"/>'.format(x=x, y=y, r=r))
        parts.append('<text x="{x}" y="{ty}" text-anchor="middle" font-size="11" fill="#e6edf3">{n}</text>'.format(x=x, ty=y + 4, n=n))
        parts.append('<text x="{x}" y="{ly}" text-anchor="middle" font-size="10" fill="#8b949e">{l}</text>'.format(x=x, ly=y + r + 13, l=e(label)))
    parts.append('</svg>')
    note = ''
    if region_labels:
        note = '<p class="muted" style="font-size:.85em">Non-geographic labels (not plotted): ' + ', '.join(
            '{} ({})'.format(e(l), n) for l, n in region_labels) + '</p>'
    return ''.join(parts) + note


def build_stats(rows):
    by_cat, by_country, by_month, by_sector, by_actor = {}, {}, {}, {}, {}
    for r in rows:
        by_cat[r.get('category') or '?'] = by_cat.get(r.get('category') or '?', 0) + 1
        for c in (r.get('countries') or []):
            by_country[c] = by_country.get(c, 0) + 1
        m = str(r.get('date', '?'))[:7]
        by_month[m] = by_month.get(m, 0) + 1
        a = r.get('actors') or []
        if isinstance(a, list):
            for x in a:
                by_actor[x] = by_actor.get(x, 0) + 1
        elif a:
            by_actor[a] = by_actor.get(a, 0) + 1
        s = r.get('sector') or '?'
        if isinstance(s, list):
            for x in s:
                by_sector[x] = by_sector.get(x, 0) + 1
        else:
            by_sector[s] = by_sector.get(s, 0) + 1
    now = datetime.datetime.now(datetime.timezone.utc).astimezone()
    cat_html = bar_list(by_cat, lambda c: CAT_LABEL.get(c, c))
    ctry_html = bar_list(by_country)
    geo_html = geo_svg(by_country)
    sector_html = bar_list(by_sector)
    actor_html = bar_list(by_actor)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Makise Lab \u2014 Archive Statistics</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:960px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.5em; color:#e6edf3; margin:0 0 4px; }}
  h2 {{ font-size:1.1em; color:#e6edf3; margin:36px 0 10px; border-bottom:1px solid #21262d; padding-bottom:6px; }}
  .sub {{ color:#8b949e; margin:0 0 24px; font-size:.9em; }}
  .bars {{ display:flex; flex-direction:column; gap:6px; }}
  .barrow {{ display:flex; align-items:center; gap:8px; }}
  .barlbl {{ flex:0 0 160px; font-size:.85em; color:#8b949e; text-align:right; }}
  .bartrack {{ flex:1; background:#161b22; border:1px solid #21262d; border-radius:4px; height:16px; overflow:hidden; }}
  .barfill {{ display:block; height:100%; background:linear-gradient(90deg,#1f6feb,#58a6ff); border-radius:4px 0 0 4px; }}
  .barval {{ flex:0 0 30px; font-size:.85em; color:#58a6ff; }}
  .muted {{ color:#8b949e; }}
  a {{ color:#58a6ff; text-decoration:none; }}
  footer {{ margin-top:40px; color:#484f58; font-size:.8em; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Makise Lab \u2014 Archive Statistics</h1>
  <p class="sub">Breakdown of the incident dataset ({len(rows)} records) \u00b7 generated {e(now.strftime('%Y-%m-%d %H:%M %Z'))} \u00b7 rebuilt hourly</p>

  <h2>Incidents per month</h2>
  {month_svg(by_month)}

  <h2>Category trends by month</h2>
  {cat_trend_svg(rows)}

  <h2>By category</h2>
  {cat_html}

  <h2>By country</h2>
  {ctry_html}

  <h2>Geographic distribution</h2>
  {geo_html}

  <h2>By sector</h2>
  {sector_html}

  <h2>By actor</h2>
  {actor_html}

  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    (SITE / 'stats.html').write_text(page, encoding='utf-8')


def build_countries(rows, detail_names):
    """Per-country drill-down: for each country, list incidents linking to detail pages."""
    from collections import defaultdict
    by_country = defaultdict(list)
    for i, r in enumerate(rows):
        countries = r.get('countries') or []
        if isinstance(countries, str):
            countries = [countries]
        date_str = str(r.get('date', '?'))[:10]
        title = r.get('title', '(untitled)')
        for c in countries:
            c = str(c).strip()
            if not c:
                continue
            by_country[c].append((date_str, title, detail_names[i] if i < len(detail_names) else None,
                                  r.get('category', ''), r.get('cve_ids') or []))
    e = html.escape

    def sort_key(item):
        return (-len(item[1]), item[0].lower())

    sections = []
    for country, items in sorted(by_country.items(), key=sort_key):
        items.sort(key=lambda t: t[0], reverse=True)
        lis = []
        for date_str, title, det, cat, cves in items:
            cve_txt = ', '.join(str(c) for c in cves) if cves else ''
            cve_html = f' <span class="muted">[{e(cve_txt)}]</span>' if cves else ''
            if det:
                title_html = f'<a href="detail/{e(det)}">{e(title)}</a>'
            else:
                title_html = e(title)
            cat_html = f' <span class="muted">({e(cat)})</span>' if cat else ''
            lis.append(f'<li><span class="muted">{e(date_str)}</span> {title_html}{cat_html}{cve_html}</li>')
        sections.append(
            f'<h2>{e(country)} <span class="muted">({len(items)})</span></h2>\n<ul>{"".join(lis)}</ul>'
        )
    countries_html = '\n'.join(sections) if sections else '<p class="muted">No country data yet.</p>'

    total = len(by_country)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Countries \u2014 Makise Lab Archive</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:760px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.3em; color:#e6edf3; margin:0 0 4px; }}
  .sub {{ color:#8b949e; margin:0 0 24px; font-size:.85em; }}
  h2 {{ font-size:1.05em; color:#e6edf3; margin:24px 0 8px; }}
  ul {{ margin:4px 0; padding-left:20px; word-break:break-word; }}
  li {{ margin:4px 0; }}
  a {{ color:#58a6ff; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  .muted {{ color:#8b949e; }}
  footer {{ margin-top:40px; color:#484f58; font-size:.8em; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Countries</h1>
  <p class="sub">Per-country drill-down across {total} countries \u00b7 incidents grouped and linked to detail pages</p>
{countries_html}
  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    (SITE / 'countries.html').write_text(page, encoding='utf-8')
    return total


_STOP = {'ongoing', 'critical', 'exploited', 'exploitation', 'incident', 'incidents',
         'municipality', 'municipalities', 'public', 'sector', 'website', 'security',
         'cyber', 'report', 'reports', 'second', 'travel', 'authorization', 'system',
         'systems', 'data', 'access', 'attack', 'attacks', 'vulnerability', 'patched',
         # generic/field-word noise: a match on these alone must not count as coverage
         'added', 'actor', 'actors', 'applications', 'confirmed', 'cyberattack',
         'disconnected', 'email', 'facing', 'federal', 'follow', 'government',
         'group', 'hours', 'internet', 'intrusion', 'machine', 'observed',
         'operation', 'other', 'publication', 'ransomware', 'server', 'servers',
         'south', 'takedown', 'theft', 'unauthenticated', 'under', 'unreachable',
         'worldwide', 'breach', 'bypass', 'europe', 'authentication', 'before',
         'during', 'against', 'without', 'within', 'news'}


def _digest_tokens(text):
    import re as _re
    return set(w for w in _re.sub(r'[^a-z0-9 ]', ' ', text.lower()).split() if len(w) >= 5)


def build_new(rows, detail_names):
    """new.html: incidents NOT covered by the latest cyber-digest report.
    Heuristic: an incident is 'covered' if any title token (len>=5, not a
    stopword) or CVE id appears in the latest digest's text. Additive page;
    empty state renders an explicit 'nothing new' note."""
    import re
    e = html.escape
    digests = sorted(REPORTS.glob('cyber-digest-*.html'))
    if not digests:
        (SITE / 'new.html').write_text(
            '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<title>New \u2014 Makise Lab Archive</title></head><body><div class="wrap">'
            '<h1>New since last digest</h1><p class="muted">No digest report found yet.</p>'
            '<footer><a href="index.html">\u2190 back to archive index</a></footer>'
            '</div></body></html>\n', encoding='utf-8')
        return 0, None
    latest = digests[-1]
    digest_text = latest.read_text(encoding='utf-8')
    dtoks = _digest_tokens(re.sub(r'<[^>]+>', ' ', digest_text))
    new_items = []
    for i, r in enumerate(rows):
        title = r.get('title', '')
        toks = set(w for w in re.sub(r'[^a-z0-9 ]', ' ', title.lower()).split()
                   if len(w) >= 5 and w not in _STOP)
        cves = set(str(c).lower() for c in (r.get('cve_ids') or []))
        covered = bool(toks & dtoks) or any(c.lower() in digest_text.lower() for c in cves)
        if not covered:
            new_items.append((str(r.get('date', '?'))[:10], title,
                              detail_names[i] if i < len(detail_names) else None,
                              r.get('category', ''), sorted(cves)))
    new_items.sort(key=lambda t: t[0], reverse=True)
    lis = []
    for date_str, title, det, cat, cves in new_items:
        title_html = f'<a href="detail/{e(det)}">{e(title)}</a>' if det else e(title)
        cat_html = f' <span class="muted">({e(cat)})</span>' if cat else ''
        cve_html = f' <span class="muted">[{e(", ".join(cves))}]</span>' if cves else ''
        lis.append(f'<li><span class="muted">{e(date_str)}</span> {title_html}{cat_html}{cve_html}</li>')
    body = ('\n'.join(lis) if lis
            else '<p class="muted">Nothing new \u2014 every dataset incident appears in the latest digest.</p>')
    n = len(new_items)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>New since last digest \u2014 Makise Lab Archive</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:760px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.3em; color:#e6edf3; margin:0 0 4px; }}
  .sub {{ color:#8b949e; margin:0 0 24px; font-size:.85em; }}
  ul {{ margin:4px 0; padding-left:20px; word-break:break-word; }}
  li {{ margin:6px 0; }}
  a {{ color:#58a6ff; text-decoration:none; }}
  a:hover {{ text-decoration:underline; }}
  .muted {{ color:#8b949e; }}
  .note {{ border:1px solid #30363d; background:#161b22; border-radius:8px; padding:12px 14px; margin:18px 0; font-size:.85em; color:#8b949e; }}
  footer {{ margin-top:40px; color:#484f58; font-size:.8em; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>New since last digest</h1>
  <p class="sub">Dataset incidents not mentioned in <a href="reports/{e(latest.name)}">{e(latest.name)}</a> \u00b7 {n} item(s)</p>
{body}
  <div class="note"><b>Method:</b> heuristic keyword match \u2014 an incident counts as covered if any distinctive title word (\u22655 chars, stopwords excluded) or CVE id appears in the latest digest text. Edge cases possible in both directions; the dataset itself is the source of truth.</div>
  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    page = page.replace(
        '<footer><a href="index.html">',
        '<footer><a href="new.xml">new.xml</a> \u00b7 <a href="index.html">')
    (SITE / 'new.html').write_text(page, encoding='utf-8')

    # new.xml: Atom 1.0 variant of the same 'new since last digest' list,
    # so feed readers can poll the delta without scraping HTML (backlog item;
    # digest cadence is daily, so the 'else drop' condition does not apply).
    from xml.sax.saxutils import escape as _esc
    import datetime as _dt
    base = 'http://10.20.0.10:8080'
    entries = []
    for date_str, title, det, cat, cves in new_items:
        href = f'{base}/detail/{det}' if det else f'{base}/new.html'
        meta = ' | '.join(x for x in [cat, ', '.join(cves)] if x)
        entries.append(
            f'  <entry>\n'
            f'    <id>{_esc(href)}</id>\n'
            f'    <title>{_esc(title)}</title>\n'
            f'    <updated>{_esc(date_str)}T00:00:00Z</updated>\n'
            f'    <link href="{_esc(href)}"/>\n'
            f'    <summary type="text">{_esc(meta)}</summary>\n'
            f'  </entry>\n')
    now = _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    feed = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f'  <id>{base}/new.xml</id>\n'
        '  <title>Makise Lab Archive \u2014 New since last digest</title>\n'
        '  <subtitle>Dataset incidents not covered by the latest cyber-digest</subtitle>\n'
        f'  <updated>{now}</updated>\n'
        f'  <link href="{base}/new.html"/>\n'
        + ''.join(entries) +
        '</feed>\n')
    (SITE / 'new.xml').write_text(feed, encoding='utf-8')
    return n, latest.name


def build_feed(rows, detail_names):
    """Atom 1.0 feed over the incident dataset (newest first)."""
    from xml.sax.saxutils import escape
    base = 'http://10.20.0.10:8080'
    order = sorted(range(len(rows)), key=lambda i: str(rows[i].get('date', '')), reverse=True)
    entries = []
    for i in order:
        r = rows[i]
        date_str = str(r.get('date', '?'))[:10]
        href = f'{base}/detail/{detail_names[i]}'
        def lst(v):
            if isinstance(v, list):
                return ', '.join(str(x) for x in v)
            return str(v or '')
        meta = ' | '.join(x for x in [
            lst(r.get('category')), lst(r.get('sector')), lst(r.get('countries')),
            ', '.join(str(c) for c in (r.get('cve_ids') or []))] if x)
        summary = escape(f'{meta}\n\n{str(r.get("summary") or "")[:400]}')
        entries.append(
            f'  <entry>\n'
            f'    <id>{escape(href)}</id>\n'
            f'    <title>{escape(str(r.get("title") or ""))}</title>\n'
            f'    <updated>{escape(date_str)}T00:00:00Z</updated>\n'
            f'    <link href="{escape(href)}"/>\n'
            f'    <summary type="text">{summary}</summary>\n'
            f'  </entry>\n')
    import datetime as _dt
    now = _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    feed = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f'  <id>{base}/feed.xml</id>\n'
        '  <title>Makise Lab Threat Archive</title>\n'
        '  <subtitle>Incidents dataset, newest first</subtitle>\n'
        f'  <updated>{now}</updated>\n'
        f'  <link href="{base}/index.html"/>\n'
        + ''.join(entries) +
        '</feed>\n')
    (SITE / 'feed.xml').write_text(feed, encoding='utf-8')
    return len(entries)


def build_reports_feed():
    """Atom 1.0 feed over archived long-form reports (reports/*.html), newest first.
    Complements feed.xml (incidents only): write-ups like the LMCache RCE report
    were previously unreachable from any feed reader."""
    import re
    from xml.sax.saxutils import escape
    base = 'http://10.20.0.10:8080'
    items = []
    for p in sorted(REPORTS.glob('*.html')):
        try:
            html = p.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        m = re.search(r'<title>(.*?)</title>', html, re.S)
        title = m.group(1).strip() if m else p.stem
        lm = datetime.datetime.fromtimestamp(
            p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        href = f'{base}/reports/{p.name}'
        items.append((p.stat().st_mtime, f'  <entry>\n'
                      f'    <id>{escape(href)}</id>\n'
                      f'    <title>{escape(title)}</title>\n'
                      f'    <updated>{lm}</updated>\n'
                      f'    <link href="{escape(href)}"/>\n'
                      f'    <summary type="text">Archived long-form report from the Makise Lab threat archive.</summary>\n'
                      f'  </entry>\n'))
    items.sort(key=lambda t: t[0], reverse=True)
    import datetime as _dt
    now = _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    feed = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f'  <id>{base}/reports.xml</id>\n'
        '  <title>Makise Lab Threat Archive — Reports</title>\n'
        '  <subtitle>Long-form reports and write-ups, newest first</subtitle>\n'
        f'  <updated>{now}</updated>\n'
        f'  <link href="{base}/index.html"/>\n'
        + ''.join(t for _, t in items) +
        '</feed>\n')
    (SITE / 'reports.xml').write_text(feed, encoding='utf-8')
    return len(items)


def deploy_static():
    """Copy hand-written static pages from src/ into the site tree (idempotent)."""
    if not SRC.is_dir():
        return 0
    deployed = 0
    for src in sorted(list(SRC.glob('*.html')) + list(SRC.glob('*.txt'))):
        dst = SITE / src.name
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            continue
        shutil.copy2(src, dst)
        deployed += 1
    return deployed


def build_sitemap(rows, detail_names):
    """Generate sitemap.xml over top-level pages + detail pages."""
    base = 'http://10.20.0.10:8080'
    today = _today_utc()
    urls = [f'{base}/', f'{base}/index.html', f'{base}/stats.html',
            f'{base}/countries.html', f'{base}/new.html',
            f'{base}/about.html', f'{base}/camel.html', f'{base}/feed.xml',
            f'{base}/reports.xml', f'{base}/new.xml']
    entries = [f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>' for u in urls]
    for p in sorted(REPORTS.glob('*.html')):
        lm = datetime.datetime.fromtimestamp(
            p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%d')
        entries.append(f'  <url><loc>{base}/reports/{p.name}</loc><lastmod>{lm}</lastmod></url>')
    for i, r in enumerate(rows):
        date_str = str(r.get('date', ''))[:10] or today
        entries.append(f'  <url><loc>{base}/detail/{detail_names[i]}</loc>'
                       f'<lastmod>{date_str}</lastmod></url>')
    sitemap = ('<?xml version="1.0" encoding="utf-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + '\n'.join(entries) + '\n</urlset>\n')
    (SITE / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
    return len(entries)


def build_manifest():
    """Write data/sha256sums.txt: sha256 + relative path of every file
    under site/ (excluding the manifest itself). Integrity baseline:
    re-run the builder hourly; diff this file to detect content drift."""
    import hashlib
    entries = []
    for p in sorted(SITE.rglob('*')):
        if not p.is_file():
            continue
        rel = str(p.relative_to(SITE))
        if rel == 'data/sha256sums.txt':
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        entries.append(f'{h}  {rel}')
    (DATA / 'sha256sums.txt').write_text('\n'.join(entries) + '\n', encoding='utf-8')
    return len(entries)


def _today_utc():
    import datetime as _dt
    return _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%d')


def main():
    copied = collect_reports()
    static = deploy_static()
    rows = read_dataset()
    detail_names = build_details(rows)
    build(rows, detail_names)
    build_stats(rows)
    n_ctry = build_countries(rows, detail_names)
    n_new, latest_dg = build_new(rows, detail_names)
    n_feed = build_feed(rows, detail_names)
    n_rfeed = build_reports_feed()
    n_map = build_sitemap(rows, detail_names)
    n_man = build_manifest()
    n_html = len(list(REPORTS.glob('*.html')))
    print(f'archive built: {len(rows)} dataset rows, {n_feed} feed entries, '
          f'{n_rfeed} report-feed entries, {n_new} new-since-digest items '
          f'({latest_dg}), '
          f'{n_map} sitemap urls, {n_man} manifest entries, '
          f'{n_html} html reports, '
          f'{copied} newly copied, {static} static pages deployed')


if __name__ == '__main__':
    main()
