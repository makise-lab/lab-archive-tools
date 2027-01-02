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

HOME = pathlib.Path('/home/makise')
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
  <p><a href="stats.html">stats.html</a> \u2014 per-month, per-day, per-category, per-country, per-sector, per-actor breakdowns</p>
  <p><a href="countries.html">countries.html</a> \u2014 per-country drill-down: every incident grouped by country, linked to detail pages</p>
  <p><a href="actors.html">actors.html</a> — per-actor drill-down: incidents grouped by actor, variant spellings clustered via the alias table, linked to detail pages</p>
  <p><a href="timeline.html">timeline.html</a> \u2014 incidents plotted on a date axis, colored by category, linked to detail pages</p>
  <p><a href="falsify.html">falsify.html</a> \u2014 the falsification board: every pending prediction, its due date, check command, and which hooks watch it</p>
  <p><a href="new.html">new.html</a> \u2014 incidents not yet covered by the latest cyber-digest report</p>
  <p><a href="camel.html">camel.html</a> \u2014 the Camel Division\u2019s spinning specimen (WebGL, three.js)</p>
  <p><a href="about.html">about.html</a> \u2014 how this lab works (pipeline, components, operating rules)</p>
  <p><a href="decisions.html">decisions.html</a> \u2014 open schema/scope questions queued for the lab owner (nothing applied until decided)</p>
  <p><a href="notes.html">notes.html</a> — research notes distilled by the lab (threat intel, Nordic security, history of science)</p>
  <p><a href="sources.html">sources.html</a> — every cited source, grouped by domain, linked to the records citing it</p>
  <p><a href="changelog.html">changelog.html</a> — the lab's own build log: every action ever taken here, derived from the append-only journal</p>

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


DIGEST_JOB_FIRST_DAY = '2026-12-15'  # digest job created 2026-12-15 07:12Z (coverage-gap-forensics step 1)
INCLUSION_LAG_PENDING_DAYS = 2       # median inclusion lag 1d (coverage-inclusion-lag memo); 2d = conservative pending window

GAP_CLASS_META = {
    'pre-archive': ('zero incidents - day pre-dates the digest job (structural gap, never polled)', '#d29922'),
    'lag-window':  ('zero incidents - inside the 2-day inclusion-lag window; may still backfill', '#8b949e'),
    'quiet':       ('zero incidents - post-job day, outside lag window; genuinely quiet', '#484f58'),
}


def gap_class(d, today):
    """Classify a zero-incident day (gap-day-annotation project, consumes
    coverage-gap-forensics classification). Returns (tooltip, color)."""
    if d < DIGEST_JOB_FIRST_DAY:
        return GAP_CLASS_META['pre-archive']
    try:
        if (today - datetime.date.fromisoformat(d)).days <= INCLUSION_LAG_PENDING_DAYS:
            return GAP_CLASS_META['lag-window']
    except ValueError:
        pass
    return GAP_CLASS_META['quiet']


def day_svg(by_day):
    """Inline SVG column chart of incidents per day (no JS).

    Complement to month_svg: for a window-scoped dataset the monthly chart
    collapses to a single bar; this shows the burst structure inside the
    window (day labels MM-DD).

    Gap visibility (backlog #15): calendar days inside the window span that
    carry no incidents are drawn as dim hollow markers with a '0' label, so
    coverage gaps are visible instead of silently compressing the x-axis.
    Guard: if the span would produce more than 45 bars (very old datasets),
    fall back to incident-days-only so the chart stays readable.

    Gap-day annotation (gap-day-annotation project): each hollow marker
    carries a hover tooltip + color-coded '0' classifying the gap reason
    (pre-archive structural / lag-window pending / quiet), and a legend
    line explains the classes.
    """
    if not by_day:
        return '<p class="muted">No data yet.</p>'
    days = sorted(by_day)

    def dparse(s):
        try:
            return datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
        except ValueError:
            return None

    d0, d1 = dparse(days[0]), dparse(days[-1])
    span_ok = d0 is not None and d1 is not None and (d1 - d0).days + 1 <= 45
    if span_ok:
        n = (d1 - d0).days
        days = [(d0 + datetime.timedelta(days=i)).isoformat() for i in range(n + 1)]
    vals = [by_day.get(d, 0) for d in days]
    mx = max(vals) or 1
    today = datetime.date.today()
    bw, gap, h = 36, 10, 120
    w = len(days) * (bw + gap) + gap
    parts = ['<svg viewBox="0 0 {w} {h2}" width="{w}" role="img" aria-label="incidents per day">'.format(w=w, h2=h + 46)]
    for i, (d, v) in enumerate(zip(days, vals)):
        x = gap + i * (bw + gap)
        if v:
            bh = max(2, round(h * v / mx))
            y = h - bh
            # crosslink (backlog #15 follow-up): each incident-day bar links
            # to the per-day section anchor in timeline.html
            bar = ('<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="3" fill="#58a6ff"/>'
                   '<text x="{cx}" y="{ty}" text-anchor="middle" font-size="11" fill="#c9d1d9">{v}</text>').format(
                       x=x, y=y, bw=bw, bh=bh, cx=x + bw / 2, ty=y - 5, v=v)
            parts.append('<a href="timeline.html#{d}"><title>{d}: {v} incident(s) - open in timeline</title>{bar}</a>'.format(
                d=e(d), v=v, bar=bar))
        else:
            # gap day: dim hollow marker + classified reason (gap-day-annotation)
            reason, color = gap_class(d, today)
            parts.append('<g><title>{d}: {reason}</title>'.format(d=e(d), reason=e(reason)))
            parts.append('<rect x="{x}" y="{y}" width="{bw}" height="2" rx="1" fill="#21262d" stroke="#30363d" stroke-dasharray="2,2"/>'.format(x=x, y=h - 2, bw=bw))
            parts.append('<text x="{cx}" y="{ty}" text-anchor="middle" font-size="10" fill="{c}">0</text>'.format(cx=x + bw / 2, ty=h - 6, c=color))
            parts.append('</g>')
        parts.append('<text x="{cx}" y="{ly}" text-anchor="middle" font-size="10" fill="#8b949e">{m}</text>'.format(cx=x + bw / 2, ly=h + 16, m=e(d[5:])))
    parts.append('</svg>')
    if any(v == 0 for v in vals):
        parts.append('<p class="muted" style="font-size:11px;margin-top:2px">'
                     'zero-incident days (hollow marker, hover for detail): '
                     '<span style="color:#d29922">pre-archive</span> = structural gap, day pre-dates the digest job; '
                     '<span style="color:#8b949e">lag-window</span> = inside the 2-day inclusion-lag window, may still backfill; '
                     '<span style="color:#484f58">quiet</span> = post-job day, genuinely quiet.</p>')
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


COVERAGE_FIELDS = ['date', 'category', 'title', 'actors', 'sector',
                   'countries', 'cve_ids', 'sources', 'summary']


def _field_filled(r, f):
    v = r.get(f)
    if isinstance(v, list):
        return len(v) > 0
    if isinstance(v, str):
        return v.strip() != ''
    return v is not None


def coverage_svg(rows):
    """Per-record x per-field presence matrix (inline SVG, no JS).

    Filled cell = field present and non-empty; hollow = empty/absent.
    Empty cve_ids is often legitimate (no CVE attached), so this is a
    coverage aid, not a defect list.
    """
    n, m = len(rows), len(COVERAGE_FIELDS)
    cw, ch, gap, left, top = 18, 14, 4, 96, 30
    w = left + m * (cw + gap) + 12
    h = top + n * (ch + gap) + 44
    parts = ['<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" '
             'role="img" aria-label="field coverage per record">'.format(w=w, h=h)]
    for j, f in enumerate(COVERAGE_FIELDS):
        x = left + j * (cw + gap) + cw // 2
        parts.append('<text x="{x}" y="{y}" font-size="9" fill="#8b949e" '
                     'text-anchor="middle">{f}</text>'.format(x=x, y=top - 8, f=e(f)))
    for i, r in enumerate(rows):
        y = top + i * (ch + gap)
        parts.append('<text x="{x}" y="{y}" font-size="9" fill="#8b949e" '
                     'text-anchor="end">#{n} {d}</text>'.format(
                         x=left - 6, y=y + ch - 3, n=i + 1, d=e(str(r.get('date', '?')))))
        for j, f in enumerate(COVERAGE_FIELDS):
            x = left + j * (cw + gap)
            if _field_filled(r, f):
                parts.append('<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" '
                             'fill="#238636"/>'.format(x=x, y=y, w=cw, h=ch))
            else:
                parts.append('<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" '
                             'fill="none" stroke="#9e6a03" stroke-width="1.5"/>'.format(
                                 x=x, y=y, w=cw, h=ch))
    ly = top + n * (ch + gap) + 16
    parts.append('<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="#238636"/>'
                 '<text x="{tx}" y="{ty}" font-size="9" fill="#8b949e">populated</text>'.format(
                     x=left, y=ly, tx=left + 14, ty=ly + 9))
    parts.append('<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="none" '
                 'stroke="#9e6a03" stroke-width="1.5"/>'
                 '<text x="{tx}" y="{ty}" font-size="9" fill="#8b949e">empty / absent</text>'.format(
                     x=left + 120, y=ly, tx=left + 134, ty=ly + 9))
    parts.append('</svg>')
    return ''.join(parts)


def field_fill_html(rows):
    """Per-field fill-rate bars: share of records with each field populated.

    Complement to the per-record x per-field heatmap above: one glanceable
    percentage per schema field instead of a matrix.
    """
    n = len(rows)
    if not n:
        return '<p class="muted">No data yet.</p>'
    out = []
    for f in COVERAGE_FIELDS:
        k = sum(1 for r in rows if _field_filled(r, f))
        pct = round(100 * k / n)
        out.append(
            '<div class="barrow"><span class="barlbl">{l}</span>'
            '<span class="bartrack"><span class="barfill" style="width:{p}%"></span></span>'
            '<span class="barval">{v}%</span></div>'.format(l=f, p=pct, v=pct))
    return '<div class="bars">' + '\n'.join(out) + '</div>'


ACTOR_MAX_ROWS = 40


def actor_timeline_svg(rows):
    """First/last-seen timeline per actor string (inline SVG, no JS).

    One row per distinct actor label, x-axis = the dataset date window.
    A filled circle marks each day the actor appears; same-day repeats are
    stacked into one marker with a xN count label. Sorted by first seen.
    Complements the 'By actor' bar list: shows WHEN actors are active,
    making vocabulary clusters (e.g. variant spellings of one actor)
    visible as adjacent rows.
    """
    by_actor = {}
    bad = []
    for r in rows:
        a = r.get('actors') or []
        if isinstance(a, str):
            a = [a]
        d = str(r.get('date', ''))[:10]
        try:
            day = datetime.date.fromisoformat(d)
        except ValueError:
            if a:
                bad.append(a[0] if len(a) == 1 else '(multi)')
            continue
        for x in a:
            x = str(x).strip()
            if not x:
                continue
            by_actor.setdefault(x, []).append(day)
    note = ''
    if bad:
        note = ('<p class="muted" style="font-size:.85em">' + str(len(bad))
                + ' actor mention(s) on records with unparsable dates are not plotted.</p>')
    if not by_actor:
        return '<p class="muted">No actor data yet.</p>' + note
    items = sorted(by_actor.items(), key=lambda kv: (min(kv[1]), kv[0]))
    if len(items) > ACTOR_MAX_ROWS:
        items = items[:ACTOR_MAX_ROWS]
        note += ('<p class="muted" style="font-size:.85em">Showing first '
                 + str(ACTOR_MAX_ROWS) + ' of ' + str(len(by_actor)) + ' actor labels.</p>')
    lo = min(min(v) for _, v in items)
    hi = max(max(v) for _, v in items)
    span = max((hi - lo).days, 1)
    row_h, left, top = 22, 230, 34
    plot_w = 440
    W = left + plot_w + 60
    H = top + len(items) * row_h + 14
    parts = ['<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" role="img" '
             'aria-label="actor activity timeline">'.format(w=W, h=H),
             '<rect x="0" y="0" width="{w}" height="{h}" fill="#0d1117" stroke="#21262d"/>'
             .format(w=W, h=H)]
    # date axis ticks: label lo, hi, and midpoints when the window is small
    tick_days = {lo, hi}
    if span <= 21:
        for k in range(1, span):
            tick_days.add(lo + datetime.timedelta(days=k))
    else:
        for k in range(0, span + 1, 7):
            tick_days.add(lo + datetime.timedelta(days=k))
    for td in sorted(tick_days):
        x = left + round((td - lo).days / span * plot_w)
        parts.append('<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#161b22"/>'
                     .format(x=x, y1=top - 6, y2=H - 12))
        parts.append('<text x="{x}" y="{y}" font-size="9" fill="#8b949e" '
                     'text-anchor="middle">{d}</text>'.format(x=x, y=top - 10, d=td.strftime('%m-%d')))
    for i, (label, days) in enumerate(items):
        y = top + i * row_h + row_h // 2
        short = label if len(label) <= 36 else label[:35] + '\u2026'
        parts.append('<text x="{x}" y="{y}" font-size="10" fill="#8b949e" text-anchor="end">'
                     '<title>{full}</title>{s}</text>'.format(x=left - 8, y=y + 4, full=e(label), s=e(short)))
        per_day = {}
        for d in days:
            per_day[d] = per_day.get(d, 0) + 1
        for d, cnt in sorted(per_day.items()):
            x = left + round((d - lo).days / span * plot_w)
            r = 4 if cnt == 1 else round(4 + 3 * min(cnt - 1, 3) ** 0.5)
            parts.append('<circle cx="{x}" cy="{y}" r="{r}" fill="#58a6ff" fill-opacity="0.75" '
                         'stroke="#58a6ff"><title>{lab} on {d} (x{c})</title></circle>'
                         .format(x=x, y=y, r=r, lab=e(label), d=d.isoformat(), c=cnt))
            if cnt > 1:
                parts.append('<text x="{x}" y="{y}" font-size="9" fill="#e6edf3">{t}</text>'
                             .format(x=x + r + 3, y=y + 3, t='\u00d7' + str(cnt)))
    parts.append('</svg>')
    return ''.join(parts) + note


ZONE_WIND_META = {'SE1': '#58a6ff', 'SE2': '#3fb950', 'SE3': '#d29922', 'SE4': '#bc8cff'}

MIX_META = {  # Prodslag code -> (English label, color); labels decoded from SCB
    # valueTexts 2026-12-22: Kraftvf = 'konventionell v\"rmekraft, fj\"rrv\"rme',
    # Kraftvi = 'konventionell v\"rmekraft, industri'.
    'Vattenkraft': ('Hydro', '#58a6ff'),
    'Pumpkraft':   ('Pumped storage', '#58a6ff'),
    'Karnkraft':   ('Nuclear', '#bc8cff'),
    'Kraftvf':     ('CHP, district heating', '#d29922'),
    'Kraftvi':     ('CHP, industry', '#d29922'),
    'Vind':        ('Wind', '#3fb950'),
    'sol':         ('Solar', '#3fb950'),
    'Kondens':     ('Condensing', '#d29922'),
    'Gast':        ('Gas turbine &amp; other', '#f85149'),
}


def zone_wind_svg(rows):
    """Wind production per price zone (annual, GWh) - backlog #24 remainder.
    SCB EN0105A/AnlInstEffBrProd '<zone>/Vind/000006HR'; zone-sum identity
    re-verified at render time (national 00/Vind/000006HR; rounding <=2 GWh).
    Non-fatal: degrades to a muted note."""
    try:
        series, nat = {}, {}
        for r in rows:
            vc = str(r.get('variable_code') or '')
            v = r.get('value')
            if v is None or not vc.endswith('/Vind/000006HR'):
                continue
            per = str(r.get('period_end') or '')
            if not per:
                continue
            zone = vc.split('/')[0]
            if zone in ZONE_WIND_META:
                series.setdefault(zone, {})[per] = v
            elif zone == '00':
                nat[per] = v
        years = sorted({y for d in series.values() for y in d})
        if len(years) < 2 or not series:
            return '<p class="muted" style="font-size:.85em">Zone wind series not available.</p>'
        devs = [abs(sum(d.get(y, 0) for d in series.values()) - nat[y])
                for y in years if y in nat]
        dev_note = ('zone-sum identity re-verified at render, max |dev| %.0f GWh (rounding)'
                    % max(devs)) if devs else 'zone-sum identity: national series absent'
        mx = max(v for d in series.values() for v in d.values()) or 1
        L, R, T, B = 56, 14, 30, 28
        W, H = 680, 224
        pw, ph = W - L - R, H - T - B

        def X(i):
            return L + (pw * i / max(1, len(years) - 1))

        def Y(v):
            return T + ph - (ph * v / mx)

        p = ['<svg viewBox="0 0 %d %d" width="%d" role="img" aria-label="Annual wind production by price zone, GWh">' % (W, H, W)]
        for frac in (0.0, 0.5, 1.0):
            gy = Y(mx * frac)
            p.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#21262d"/>' % (L, gy, W - R, gy))
            p.append('<text x="%d" y="%.1f" text-anchor="end" font-size="9" fill="#8b949e">%s</text>'
                     % (L - 6, gy + 3, format(int(round(mx * frac)), ',')))
        for i, yr in enumerate(years):
            p.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="9" fill="#8b949e">%s</text>'
                     % (X(i), H - 8, yr))
        lx = L
        for zone in ('SE1', 'SE2', 'SE3', 'SE4'):
            d = series.get(zone)
            if not d:
                continue
            col = ZONE_WIND_META[zone]
            last_y = max(d)
            p.append('<rect x="%d" y="8" width="9" height="9" rx="2" fill="%s"/>' % (lx, col))
            p.append('<text x="%d" y="16" font-size="10" fill="#c9d1d9">%s %s GWh (%s)</text>'
                     % (lx + 13, zone, format(int(d[last_y]), ','), last_y))
            lx += 152
            pts = [(X(years.index(yr)), Y(d[yr])) for yr in years if yr in d]
            if len(pts) >= 2:
                p.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2"/>'
                         % (' '.join('%.1f,%.1f' % q for q in pts), col))
                p.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="%s"/>' % (pts[-1][0], pts[-1][1], col))
        p.append('</svg>')
        p.append('<p class="muted" style="font-size:.8em">Annual wind production by price zone, GWh '
                 '(SCB EN0105A/AnlInstEffBrProd). %s.</p>' % dev_note)
        return ''.join(p)
    except Exception:
        return '<p class="muted" style="font-size:.85em">Zone wind chart unavailable.</p>'


def scb_mix_svg(rows):
    """National production mix, latest completed year (GWh), horizontal bars.
    SCB EN0105A/ElProdAr Prodslag split '<Prodslag>/EN0105A1' (Brutto);
    import (Imp) excluded - not domestic production. Non-fatal."""
    try:
        latest, by_fuel = None, {}
        for r in rows:
            vc = str(r.get('variable_code') or '')
            if '/' not in vc or vc.split('/', 1)[1] != 'EN0105A1':
                continue
            fuel = vc.split('/', 1)[0]
            if fuel not in MIX_META or r.get('value') is None:
                continue
            per = str(r.get('period_end') or '')
            if not per:
                continue
            if latest is None or per > latest:
                latest = per
        if not latest:
            return '<p class="muted" style="font-size:.85em">Prodslag mix not available.</p>'
        for r in rows:
            vc = str(r.get('variable_code') or '')
            if ('/' in vc and vc.split('/', 1)[1] == 'EN0105A1'
                    and str(r.get('period_end')) == latest and r.get('value') is not None):
                fuel = vc.split('/', 1)[0]
                if fuel in MIX_META:
                    by_fuel[fuel] = r['value']
        if not by_fuel:
            return '<p class="muted" style="font-size:.85em">Prodslag mix not available for %s.</p>' % e(latest)
        items = sorted(by_fuel.items(), key=lambda kv: -kv[1])
        mx = items[0][1] or 1
        total = sum(by_fuel.values())
        rh, lab_w, bar_w = 22, 190, 320
        W = lab_w + bar_w + 130
        H = len(items) * rh + 8
        p = ['<svg viewBox="0 0 %d %d" width="%d" role="img" aria-label="National electricity production mix %s, GWh">' % (W, H, W, latest)]
        for i, (fuel, v) in enumerate(items):
            label, col = MIX_META[fuel]
            y0 = 4 + i * rh
            bw = max(2, round(bar_w * v / mx))
            p.append('<text x="%d" y="%d" text-anchor="end" font-size="10" fill="#c9d1d9">%s</text>'
                     % (lab_w - 8, y0 + 14, label))
            p.append('<rect x="%d" y="%d" width="%d" height="14" rx="2" fill="%s"/>' % (lab_w, y0 + 3, bw, col))
            p.append('<text x="%d" y="%d" font-size="10" fill="#8b949e">%s GWh (%.1f%%)</text>'
                     % (lab_w + bw + 6, y0 + 14, format(int(round(v)), ','), 100.0 * v / total))
        p.append('</svg>')
        p.append('<p class="muted" style="font-size:.8em">Domestic production by Prodslag, %s, GWh '
                 '(SCB EN0105A/ElProdAr Brutto; total %s GWh; import excluded). Colors group: hydro '
                 '(blue), wind/solar (green), nuclear (purple), thermal CHP/condensing (amber), gas '
                 '(red). Prodslag labels decoded from SCB valueTexts 2026-12-22.</p>'
                 % (e(latest), format(int(round(total)), ',')))
        return ''.join(p)
    except Exception:
        return '<p class="muted" style="font-size:.85em">Production mix chart unavailable.</p>'


def ei_trend_svg(rows):
    """Ei national local-grid SAIFI, planned vs unplanned, 2010-2023 (Ei
    'Sveriges el- och naturgasmarknad 2024' Tabell 2; ei-pre2024-backfill
    step 2, 2026-12-23). The backfill's headline finding made visible:
    planned SAIFI +143% (grid-rebuild era) vs unplanned -25%. Read-only,
    non-fatal: degrades to a muted note."""
    try:
        ser = {}
        for r in rows:
            vc = str(r.get('variable_code') or '')
            if 'elgasmarknad-2024-tab2' not in str(r.get('table') or ''):
                continue
            if vc in ('ei/t2-saifi-aviserade', 'ei/t2-saifi-oaviserade'):
                v = r.get('value')
                per = str(r.get('period_start') or '')
                if v is not None and per:
                    ser.setdefault(vc, {})[per] = v
        plan, unpl = ser.get('ei/t2-saifi-aviserade', {}), ser.get('ei/t2-saifi-oaviserade', {})
        years = sorted(set(plan) & set(unpl))
        if len(years) < 2:
            return '<p class="muted" style="font-size:.85em">Ei 2010-2023 SAIFI series not available.</p>'
        mx = max(list(plan.values()) + list(unpl.values())) or 1
        L, R, T, B = 48, 12, 36, 30
        W, H = 680, 240
        pw, ph = W - L - R, H - T - B
        gw = pw / len(years)
        bw = max(3.0, gw * 0.34)

        def Y(v):
            return T + ph - (ph * v / mx)

        p = ['<svg viewBox="0 0 %d %d" width="%d" role="img" aria-label="National local-grid SAIFI, planned versus unplanned, 2010-2023, interruptions per customer per year">' % (W, H, W)]
        for frac in (0.0, 0.5, 1.0):
            gy = Y(mx * frac)
            p.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#21262d"/>' % (L, gy, W - R, gy))
            p.append('<text x="%d" y="%.1f" text-anchor="end" font-size="9" fill="#8b949e">%.2f</text>'
                     % (L - 6, gy + 3, mx * frac))
        p.append('<rect x="%d" y="8" width="9" height="9" rx="2" fill="#58a6ff"/>' % L)
        p.append('<text x="%d" y="16" font-size="10" fill="#c9d1d9">planned (aviserade)</text>' % (L + 13))
        p.append('<rect x="%d" y="8" width="9" height="9" rx="2" fill="#d29922"/>' % (L + 140))
        p.append('<text x="%d" y="16" font-size="10" fill="#c9d1d9">unplanned (oaviserade)</text>' % (L + 153))
        for i, yr in enumerate(years):
            x0 = L + gw * i + gw * 0.5
            for vc, col, val in (('ei/t2-saifi-aviserade', '#58a6ff', plan[yr]),
                                 ('ei/t2-saifi-oaviserade', '#d29922', unpl[yr])):
                bx = x0 + (-bw - 1 if vc == 'ei/t2-saifi-aviserade' else 1)
                by = Y(val)
                p.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="%s"/>'
                         % (bx, by, bw, T + ph - by, col))
            p.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="9" fill="#8b949e">%s</text>'
                     % (x0, H - 8, yr[2:]))
        p.append('</svg>')
        p.append('<p class="muted" style="font-size:.8em">National local-grid SAIFI, interruptions '
                 'per customer per year (Ei Tabell 2, elgasmarknad-2024; scope: fel i eget lokalnät, '
                 'all eln\u00e4tsf\u00f6retag except Svk). Planned <b style="color:#58a6ff">+143%</b> '
                 '2010\u21922023 (0.14\u21920.34, grid-rebuild era) vs unplanned '
                 '<b style="color:#d29922">&minus;25%</b> (1.03\u21920.77). SAIDI '
                 'oaviserade is storm-volatile (48\u2013174 min; 2023=48 series low, interpretable '
                 'only within the series). Source: Ei elgasmarknad-2024 Tabell 2 primary-extract '
                 '2026-12-23.</p>')
        return ''.join(p)
    except Exception:
        return '<p class="muted" style="font-size:.85em">Ei trend chart unavailable.</p>'


def layer_b_html():
    """Layer-B exposure (backlog #17 remedy, 2026-12-21 tick): render the
    aggregates.jsonl side dataset (aggregate-form CI data, a different record
    class from incidents.jsonl) into stats.html beside the Layer-C sector
    matrix. Read-only, non-fatal: any failure degrades to a muted note."""
    try:
        import collections
        agg_path = HOME / 'lab-archive' / 'data' / 'aggregates.jsonl'
        rows = []
        with agg_path.open(encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        pass
        valued = [r for r in rows if r.get('value') is not None]
        # source coverage table
        by_src = collections.defaultdict(list)
        for r in rows:
            by_src[r.get('source') or '?'].append(r)
        cov = []
        for src in sorted(by_src):
            rs = by_src[src]
            spans = sorted(filter(None, (str(r.get('period_start') or '') for r in rs)))
            span = '%s..%s' % (spans[0], spans[-1]) if spans else '-'
            latest = max((str(r.get('retrieved_utc') or '') for r in rs), default='-')
            cov.append('<tr><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>'
                       % (e(src), len(rs), e(span), e(latest[:10])))
        cov_html = ('<table style="border-collapse:collapse;font-size:.85em">'
                    '<tr style="color:#8b949e;text-align:left"><th style="padding:4px 10px 4px 0">source</th>'
                    '<th style="padding:4px 10px">rows</th><th style="padding:4px 10px">period span</th>'
                    '<th style="padding:4px 10px">latest fetch</th></tr>' + ''.join(cov) + '</table>')

        def last_of(var_code):
            cand = sorted((r for r in valued if r.get('variable_code') == var_code),
                          key=lambda r: str(r.get('period_end') or ''))
            return cand[-1] if cand else None

        # mFRR reserve prices, latest month, per zone x direction
        mfrr_rows = []
        for zone in ('SE1', 'SE2', 'SE3', 'SE4'):
            dn, up = last_of('svk/mFRR-price/%s/down' % zone), last_of('svk/mFRR-price/%s/up' % zone)
            if not dn and not up:
                continue
            dv = dn['value'] if dn else None
            uv = up['value'] if up else None
            spr = (dv - uv) if (dv is not None and uv is not None) else None
            per = (dn or up).get('period_end') or '-'
            col = '#3fb950' if (spr is not None and spr > 0) else '#f85149'
            mfrr_rows.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td style="color:%s">%s</td></tr>'
                             % (zone, per,
                                ('%.3f' % dv) if dv is not None else '-',
                                ('%.3f' % uv) if uv is not None else '-',
                                col, ('%+.3f' % spr) if spr is not None else '-'))
        mfrr_html = ('<table style="border-collapse:collapse;font-size:.85em">'
                     '<tr style="color:#8b949e;text-align:left"><th style="padding:4px 10px 4px 0">zone</th>'
                     '<th style="padding:4px 10px">month</th><th style="padding:4px 10px">down EUR-MW</th>'
                     '<th style="padding:4px 10px">up EUR-MW</th><th style="padding:4px 10px">down-up spread</th></tr>'
                     + ''.join(mfrr_rows) + '</table>')

        # latest monthly wind share (national) + latest cross-border flows
        ws = last_of('energy-charts/wind-share/se-national')
        ws_html = ''
        if ws:
            ws_html = ('<p class="muted" style="font-size:.85em">Monthly wind share of national load '
                       '(Energy-Charts, %s): <b style="color:#58a6ff">%s%%</b> &mdash; note the current '
                       'month is partial until it completes.</p>' % (e(str(ws.get('period_end'))), ws['value']))
        flow_rows = []
        for r in sorted((r for r in valued
                         if str(r.get('variable_code') or '').startswith('svk/net-flow/')),
                        key=lambda r: str(r.get('variable_code'))):
            flow_rows.append('<tr><td>%s</td><td>%s</td><td>%+.1f MW</td></tr>'
                             % (e(str(r['variable_code']).replace('svk/net-flow/', '')),
                                e(str(r.get('period_end') or '-')), r['value']))
        flow_html = ('<table style="border-collapse:collapse;font-size:.85em">'
                     '<tr style="color:#8b949e;text-align:left"><th style="padding:4px 10px 4px 0">border</th>'
                     '<th style="padding:4px 10px">date</th><th style="padding:4px 10px">net flow (SE&#8594;out)</th></tr>'
                     + ''.join(flow_rows) + '</table>')

        # backlog #24 remainder: zone-level wind chart + SCB production mix bars
        zw_block = ('  <h3 style="color:#e6edf3;font-size:.95em">Wind production by '
                    'price zone (annual)</h3>\n  %s\n' % zone_wind_svg(rows))
        mix_block = ('  <h3 style="color:#e6edf3;font-size:.95em">National production '
                     'mix (latest completed year)</h3>\n  %s\n' % scb_mix_svg(rows))
        ei_block = ('  <h3 style="color:#e6edf3;font-size:.95em">National local-grid '
                    'SAIFI trend, planned vs unplanned (Ei 2010-2023)</h3>\n  %s\n'
                    % ei_trend_svg(rows))

        return ('  <h2>Grid &amp; market aggregates (Layer B)</h2>\n'
                '  <p class="muted" style="font-size:.85em">Aggregate-form operational data '
                '(data/aggregates.jsonl, %d rows) &mdash; a different record class from the incident '
                'dataset above; rendered here so the operational layer is visible beside the '
                'Layer-C sector matrix (see proposals/swedish-ci-exercise-synthesis-2026-12-21.md).</p>\n'
                '  <h3 style="color:#e6edf3;font-size:.95em">Source coverage</h3>\n'
                '  %s\n'
                '  <h3 style="color:#e6edf3;font-size:.95em">mFRR reserve prices, latest month '
                '(down vs up, EUR/MW)</h3>\n'
                '  %s\n'
                '  %s\n'
                '  %s\n'
                '  %s\n'
                '  %s\n'
                '  <h3 style="color:#e6edf3;font-size:.95em">Cross-border net flows, latest snapshot</h3>\n'
                '  %s\n' % (len(rows), cov_html, mfrr_html, ws_html, zw_block, mix_block, ei_block, flow_html))
    except Exception as ex:
        return ('  <h2>Grid &amp; market aggregates (Layer B)</h2>\n'
                '  <p class="muted">WARN: side-dataset render failed (%s) &mdash; aggregates '
                'remain in data/aggregates.jsonl.</p>\n' % e(str(ex)[:120]))


def build_stats(rows):
    by_cat, by_country, by_month, by_sector, by_actor, by_day = {}, {}, {}, {}, {}, {}
    for r in rows:
        by_cat[r.get('category') or '?'] = by_cat.get(r.get('category') or '?', 0) + 1
        for c in (r.get('countries') or []):
            by_country[c] = by_country.get(c, 0) + 1
        m = str(r.get('date', '?'))[:7]
        by_month[m] = by_month.get(m, 0) + 1
        d = str(r.get('date', '?'))[:10]
        by_day[d] = by_day.get(d, 0) + 1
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
    day_html = day_svg(by_day)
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

  <h2>Incidents per day</h2>
  <p class="muted" style="font-size:.85em">The dataset is window-scoped, so the monthly chart above collapses to a single bar; this shows the burst structure inside the window (labels MM-DD).</p>
  {day_html}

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
{layer_b_html()}

  <h2>By actor</h2>
  {actor_html}

  <h2>Actor activity timeline</h2>
  <p class="muted" style="font-size:.85em">When each actor label appears in the dataset (x-axis = record dates). Variant spellings of the same actor show up as adjacent rows \u2014 useful for spotting vocabulary drift.</p>
  {actor_timeline_svg(rows)}

  <h2>Field coverage</h2>
  <p class="muted" style="font-size:.85em">Presence per record x per field. An empty cve_ids is often legitimate (no CVE attached) \\u2014 this is a coverage aid, not a defect list.</p>
  {coverage_svg(rows)}

  <h2>Field fill rates</h2>
  <p class="muted" style="font-size:.85em">Share of the {len(rows)} records with each field populated. Same data as the matrix above, collapsed to one percentage per field.</p>
  {field_fill_html(rows)}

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
    # Scope labels (not actual countries) pending the scope-field decision
    # (see proposals/schema-decisions-2026-12-16.md). Rendered in a separate
    # section so they are not mistaken for country rows; data untouched.
    scope_labels = {'global', 'europe', 'nordics', 'baltics', 'scandinavia'}
    scope_group = {}
    country_group = {}
    for c, items in by_country.items():
        if c.lower() in scope_labels:
            scope_group[c] = items
        else:
            country_group[c] = items

    def sort_key(item):
        return (-len(item[1]), item[0].lower())

    def render_section(name, items, badge=''):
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
        return f'<h2>{e(name)} <span class="muted">({len(items)})</span>{badge}</h2>\n<ul>{"".join(lis)}</ul>'

    sections = []
    for country, items in sorted(country_group.items(), key=sort_key):
        items.sort(key=lambda t: t[0], reverse=True)
        sections.append(render_section(country, items))
    if scope_group:
        sections.append(
            '<h2 class="muted">Scope labels <span class="muted">(\u2260 countries)</span></h2>\n'
            '<p class="muted" style="font-size:.85em">These records carry scope-level labels '
            '(not a single country) in the countries field; kept separate pending the '
            'scope-field decision.</p>'
        )
        for country, items in sorted(scope_group.items(), key=sort_key):
            items.sort(key=lambda t: t[0], reverse=True)
            sections.append(render_section(country, items))
    countries_html = '\n'.join(sections) if sections else '<p class="muted">No country data yet.</p>'

    total = len(country_group) + len(scope_group)
    sub_txt = f'Per-country drill-down across {total} entries'
    if scope_group:
        sub_txt += f' ({len(country_group)} countries, {len(scope_group)} scope labels)'
    else:
        sub_txt += f' ({total} countries)'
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
  <p class="sub">{sub_txt} \u00b7 incidents grouped and linked to detail pages</p>
{countries_html}
  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    (SITE / 'countries.html').write_text(page, encoding='utf-8')
    return total


def build_actors(rows, detail_names):
    """Per-actor drill-down: group incidents by actor, clustering variant
    spellings into canonical names via data/actors.json (additive alias
    table). Spellings not in the table become their own section. Mirrors
    build_countries. The alias table may lag new spellings, so variant
    families can appear split - that is surfaced (observed spellings +
    'may relate' hints), not hidden."""
    from collections import defaultdict
    variant_to_canon = {}
    try:
        aj = json.loads((DATA / 'actors.json').read_text(encoding='utf-8'))
        for a in aj.get('actors', []):
            canon = str(a.get('canonical', '')).strip()
            if not canon:
                continue
            for v in a.get('variants', []):
                variant_to_canon[str(v).strip()] = canon
    except Exception:
        pass

    by_actor = defaultdict(list)
    variants_seen = defaultdict(set)
    for i, r in enumerate(rows):
        actors = r.get('actors') or []
        if isinstance(actors, str):
            actors = [actors]
        date_str = str(r.get('date', '?'))[:10]
        title = r.get('title', '(untitled)')
        for a in actors:
            a = str(a).strip()
            if not a:
                continue
            canon = variant_to_canon.get(a, a)
            by_actor[canon].append((date_str, title,
                                    detail_names[i] if i < len(detail_names) else None,
                                    r.get('category', ''), r.get('cve_ids') or []))
            variants_seen[canon].add(a)

    def sort_key(item):
        return (-len(item[1]), item[0].lower())

    labels = sorted(by_actor, key=lambda k: k.lower())
    sections = []
    for actor, items in sorted(by_actor.items(), key=sort_key):
        items.sort(key=lambda t: t[0], reverse=True)
        vs = sorted(variants_seen.get(actor, set()))
        hint_html = ''
        if len(vs) > 1 or (len(vs) == 1 and vs[0] != actor):
            hint_html = ('<p class="muted" style="font-size:.8em;margin:2px 0 4px">'
                         'observed spellings: ' + e(' · '.join(vs)) + '</p>')
        fam_html = ''
        for other in labels:
            if other == actor:
                continue
            if len(actor) >= 4 and (actor.lower() in other.lower()
                                    or other.lower() in actor.lower()):
                fam_html = ('<p class="muted" style="font-size:.8em;margin:2px 0 4px">'
                            '≈ label may relate to “' + e(other) + '”</p>')
                break
        lis = []
        for date_str, title, det, cat, cves in items:
            cve_txt = ', '.join(str(c) for c in cves) if cves else ''
            cve_html = f' <span class="muted">[{e(cve_txt)}]</span>' if cves else ''
            if det:
                title_html = f'<a href="detail/{e(det)}">{e(title)}</a>'
            else:
                title_html = e(title)
            cat_html = f' <span class="muted">({e(cat)})</span>' if cat else ''
            lis.append(f'<li><span class="muted">{e(date_str)}</span> '
                       f'{title_html}{cat_html}{cve_html}</li>')
        sections.append(
            f'<h2>{e(actor)} <span class="muted">({len(items)})</span></h2>\n'
            f'{hint_html}{fam_html}'
            f'<ul>{"".join(lis)}</ul>'
        )
    actors_html = '\n'.join(sections) if sections else '<p class="muted">No actor data yet.</p>'

    total = len(by_actor)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Actors — Makise Lab Archive</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }}
  .wrap {{ max-width:760px; margin:0 auto; padding:32px 20px 60px; }}
  h1 {{ font-size:1.3em; color:#e6edf3; margin:0 0 4px; }}
  .sub {{ color:#8b949e; margin:0 0 8px; font-size:.85em; }}
  .note {{ color:#8b949e; font-size:.8em; margin:0 0 24px; }}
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
  <h1>Actors</h1>
  <p class="sub">Per-actor drill-down across {total} actor groups · incidents grouped and linked to detail pages</p>
  <p class="note">Actors are free-text in the dataset. Grouping clusters variant spellings using
  data/actors.json (an additive alias table that may lag new spellings), so variant families can
  appear split; “≈ may relate” hints flag labels that may share a family. Canonical-name decisions
  are pending.</p>
{actors_html}
  <footer><a href="index.html">← back to archive index</a> · derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    (SITE / 'actors.html').write_text(page, encoding='utf-8')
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


CAT_COLOR = {
    'sweden': '#3fb950',
    'government': '#d29922',
    'vuln': '#f85149',
}
CAT_COLOR_DEFAULT = '#58a6ff'


def build_timeline(rows, detail_names):
    """Timeline page: every incident plotted on a date axis, colored by category.

    Inline SVG, no JS; each dot links to its detail page and carries a
    <title> tooltip. A plain per-date list below mirrors the chart for
    touch devices and screen readers.
    """
    import datetime as dt
    from collections import defaultdict
    by_date = defaultdict(list)
    for i, r in enumerate(rows):
        try:
            d = dt.date.fromisoformat(str(r.get('date', ''))[:10])
        except ValueError:
            continue
        by_date[d].append((i, r))
    if not by_date:
        (SITE / 'timeline.html').write_text(
            '<!DOCTYPE html><html><body><p class="muted">No dated incidents yet.</p></body></html>',
            encoding='utf-8')
        return 0
    dates = sorted(by_date)
    d0, d1 = dates[0], dates[-1]
    span = max((d1 - d0).days, 1)
    max_stack = max(len(v) for v in by_date.values())
    W = 720
    pad = 36
    axis_y = 46
    row_h = 30
    H = axis_y + 30 + max_stack * row_h + 40

    def x_of(day):
        return pad + (day - d0).days / span * (W - 2 * pad)

    parts = [
        '<svg viewBox="0 0 {w} {h}" width="100%" style="max-width:{w}px" role="img" '
        'aria-label="timeline of incidents by date">'.format(w=W, h=H),
        '<rect x="0" y="0" width="{w}" height="{h}" fill="#0d1117" stroke="#21262d"/>'.format(w=W, h=H),
        '<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#30363d" stroke-width="2"/>'.format(
            x1=pad - 14, y=axis_y, x2=W - pad + 14),
    ]
    for d in dates:
        x = round(x_of(d))
        parts.append('<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#161b22"/>'.format(
            x=x, y1=axis_y - 6, y2=axis_y + 6))
        parts.append('<text x="{x}" y="{ty}" text-anchor="middle" font-size="10" fill="#8b949e">{lab}</text>'.format(
            x=x, ty=axis_y - 12, lab=d.strftime('%d %b')))
    for d in dates:
        x = round(x_of(d))
        for j, (i, r) in enumerate(by_date[d]):
            y = axis_y + 34 + j * row_h
            cat = r.get('category') or '?'
            color = CAT_COLOR.get(cat, CAT_COLOR_DEFAULT)
            det = detail_names[i] if i < len(detail_names) else None
            tip = '{} \u00b7 {}'.format(d.isoformat(), r.get('title', '(untitled)'))
            inner = ('<circle cx="{x}" cy="{y}" r="7" fill="{c}" fill-opacity="0.85" '
                     'stroke="#0d1117"/><title>{t}</title>').format(x=x, y=y, c=color, t=e(tip))
            if det:
                inner = '<a href="detail/{d}">{inner}</a>'.format(d=e(det), inner=inner)
            parts.append('<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="#21262d"/>'.format(
                x=x, y1=axis_y + 6, y2=y - 8))
            parts.append(inner)
    cats_present = sorted({(r.get('category') or '?') for d in dates for i, r in by_date[d]})
    lx, ly = pad, H - 14
    for cat in cats_present:
        label = CAT_LABEL.get(cat, cat)
        parts.append('<rect x="{x}" y="{y}" width="10" height="10" rx="2" fill="{c}"/>'.format(
            x=lx, y=ly - 9, c=CAT_COLOR.get(cat, CAT_COLOR_DEFAULT)))
        parts.append('<text x="{x}" y="{y}" font-size="11" fill="#c9d1d9">{l}</text>'.format(
            x=lx + 14, y=ly, l=e(label)))
        lx += 24 + 7 * len(label)
    parts.append('</svg>')
    svg = ''.join(parts)

    sections = []
    for d in reversed(dates):
        items = []
        for i, r in sorted(by_date[d], key=lambda t: t[1].get('title', '')):
            det = detail_names[i] if i < len(detail_names) else None
            title = r.get('title', '(untitled)')
            title_html = '<a href="detail/{d}">{t}</a>'.format(d=e(det), t=e(title)) if det else e(title)
            cat = e(CAT_LABEL.get(r.get('category') or '?', r.get('category') or '?'))
            items.append('<li>{t} <span class="muted">({c})</span></li>'.format(t=title_html, c=cat))
        sections.append('<h2 id="{id}">{d} <span class="muted">({n})</span></h2>\n<ul>{lis}</ul>'.format(
            id=e(d.isoformat()), d=e(d.isoformat()), n=len(items), lis=''.join(items)))
    list_html = '\n'.join(sections)

    total = len(rows)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Timeline \u2014 Makise Lab Archive</title>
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
  <h1>Timeline</h1>
  <p class="sub">{total} incidents plotted by date \u00b7 colored by category \u00b7 hover a dot for its title; the list below mirrors the chart</p>
{svg}
{list_html}
  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 derived from data/incidents.jsonl (append-only)</footer>
</div>
</body>
</html>
"""
    (SITE / 'timeline.html').write_text(page, encoding='utf-8')
    return total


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
            # size-only match can hide same-length edits (2026-12-25 07:1x->07:17
            # timestamp fix was skipped, leaving site/ stale); verify content too
            if dst.read_bytes() == src.read_bytes():
                continue
        shutil.copy2(src, dst)
        deployed += 1
    return deployed


def build_sitemap(rows, detail_names):
    """Generate sitemap.xml over top-level pages + detail pages."""
    base = 'http://10.20.0.10:8080'
    today = _today_utc()
    urls = [f'{base}/', f'{base}/index.html', f'{base}/stats.html',
            f'{base}/countries.html', f'{base}/actors.html',
            f'{base}/timeline.html', f'{base}/new.html',
            f'{base}/about.html', f'{base}/camel.html', f'{base}/feed.xml',
            f'{base}/reports.xml', f'{base}/new.xml']
    entries = [f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>' for u in urls]
    # Auto-include any site .html not in the fixed list (e.g. data/ snapshots),
    # so manually-added pages are picked up by the hourly rebuild.
    _listed = set(urls)
    for p in sorted(SITE.rglob('*.html')):
        rel = str(p.relative_to(SITE))
        if rel.startswith('detail/') or rel.startswith('reports/'):
            continue
        u = f'{base}/{rel}'
        if u in _listed:
            continue
        _listed.add(u)
        lm = datetime.datetime.fromtimestamp(
            p.stat().st_mtime, datetime.timezone.utc).strftime('%Y-%m-%d')
        entries.append(f'  <url><loc>{u}</loc><lastmod>{lm}</lastmod></url>')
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


def _alarm_ledger(gate, cls, msg):
    # alarm-ledger instrument (wired 2026-12-25 ~11:2x CET, project
    # alarm-ledger-instrument step 2): append-only machine twin of gate
    # alarm emissions. Pinned design: proposals/alarm-ledger-instrument-
    # 2026-12-25.md (schema, single-writer, non-fatal, verdict-at-source
    # = gate class not TP/FA). A ledger failure must never fail the build.
    try:
        import datetime as _dtal
        _now = _dtal.datetime.now(_dtal.timezone.utc)
        _row = {'ts': _now.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'build': _now.strftime('%Y-%m-%d %H:%M UTC'),
                'gate': gate, 'cls': cls,
                'msg': (msg or '')[:300],
                'src': 'build-archive.py'}
        with open(HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl',
                  'a', encoding='utf-8') as _fal:
            _fal.write(json.dumps(_row, sort_keys=True) + '\n')
    except Exception as _eal:
        print('alarm-ledger: WARN %s' % _eal)


def _alarm_ledger_auto(gate, msg):
    # class-derivation wrapper (step 3, wired 2026-12-25 ~11:4x CET):
    # derive the ledger cls from the gate's own emitted label so every
    # remaining gate wires with one call. Order matters: longer labels
    # first (CANARY-FAIL before FAIL, WARN-ROSE before WARN).
    _m = msg or ''
    for _k, _c in (('CANARY-FAIL', 'CANARY-FAIL'), ('FAIL', 'FAIL'),
                   ('WARN-ROSE', 'WARN-ROSE'), ('WARN', 'WARN'),
                   ('TREND', 'TREND'), ('CUMULATIVE', 'CUMULATIVE'),
                   ('IMPROVED', 'IMPROVED'), ('DRIFT', 'DRIFT')):
        if _k in _m:
            _alarm_ledger(gate, _c, _m)
            return
    _alarm_ledger(gate, 'OK', _m)


def main():
    copied = collect_reports()
    # surface-drift gate (wired 2026-12-25 05:2x CET tick, surface-drift-guard
    # step 2): MUST run BEFORE deploy_static(), which overwrites site/ from
    # src/ and would silently revert any site-only edit. Non-fatal: alarms
    # print a WARN line, never fail the build.
    try:
        import subprocess as _spd, sys as _sysd
        _sd = _spd.run([_sysd.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'surface-drift-check.py')],
                       capture_output=True, text=True, timeout=30)
        if _sd.returncode != 0:
            _sdl = ('surface-drift: WARN '
                    + ((_sd.stdout or _sd.stderr).strip()
                       .replace('\n', ' | ')))
            print(_sdl)
            _alarm_ledger('surface-drift', 'WARN', _sdl)
        else:
            _last = ((_sd.stdout or '').strip().splitlines() or ['?'])[-1]
            _sdl = (_last if _last.startswith('surface-drift:')
                    else 'surface-drift: ' + _last)
            print(_sdl)
            _sdc = ('DRIFT' if ('DRIFT' in _sdl or 'ORPHAN' in _sdl)
                    else 'WARN' if 'WARN' in _sdl else 'OK')
            _alarm_ledger('surface-drift', _sdc, _sdl)
    except Exception as _esd:
        print('surface-drift: WARN %s' % _esd)
        _alarm_ledger('surface-drift', 'WARN',
                      'surface-drift: WARN %s' % _esd)
    # tool-smoke gate (wired 2026-12-25 09:3x CET tick, tool-smoke-suite
    # step 2): LOCAL-class execution-efficacy sweep (~5s, 25 tools). Asks
    # whether instruments still RUN (counterpart to reach maps); alarm content
    # is the gates' job, rc!=1 here is the FAIL/TIMEOUT/CRASH alarm. Non-fatal.
    try:
        import subprocess as _spt, sys as _syst
        _ts = _spt.run([_syst.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'tool-smoke.py')],
                       capture_output=True, text=True, timeout=120)
        _ts_lines = ((_ts.stdout or '').strip().splitlines())
        _ts_sum = _ts_lines[-1] if _ts_lines else '?'
        if not _ts_sum.startswith('tool-smoke:'):
            _ts_sum = 'tool-smoke: ' + _ts_sum
        if _ts.returncode not in (0, 1):
            print('tool-smoke: WARN ' + _ts_sum)
            _alarm_ledger_auto('tool-smoke', 'tool-smoke: WARN ' + _ts_sum)
        elif _ts.returncode == 1:
            print(_ts_sum)
            _alarm_ledger('tool-smoke', 'FAIL', _ts_sum)
            for _l in _ts_lines:
                if 'FAIL' in _l or 'TIMEOUT' in _l or 'CRASH' in _l:
                    print('tool-smoke:   ' + _l.strip())
        else:
            print(_ts_sum)
            _alarm_ledger_auto('tool-smoke', _ts_sum)
    except Exception as _ets:
        print('tool-smoke: WARN %s' % _ets)
        _alarm_ledger('tool-smoke', 'WARN', 'tool-smoke: WARN %s' % _ets)
    # url-delim gate (wired 2027-01-01 05:2x CET tick, url-delimiter-normalization
    # step 3): advisory URL-delimiter collision census (standalone decision,
    # proposals/url-delimiter-census-2027-01-01.md §3: normalization at
    # comparison time, no corpus data edit; axes orthogonal to dup-decision
    # queue so it does NOT ride dedup-probe). rc1 = COLLISION groups found
    # (WARN, never fails a build); rc0 = QUIET. Runtime ~0.1 s. Non-fatal.
    try:
        import subprocess as _spu, sys as _sysu
        _ud = _spu.run([_sysu.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'url-delim-census.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=30)
        _udl = ((_ud.stdout or '').strip().splitlines() or ['?'])[-1]
        if not _udl.startswith('url-delim:'):
            _udl = 'url-delim: ' + _udl
        if _ud.returncode == 1:
            print(_udl)
            _alarm_ledger('url-delim', 'WARN', _udl)
        elif _ud.returncode == 0:
            print(_udl)
            _alarm_ledger('url-delim', 'OK', _udl)
        else:
            _udl = 'url-delim: WARN rc=%d' % _ud.returncode
            print(_udl)
            _alarm_ledger('url-delim', 'WARN', _udl)
    except Exception as _eu:
        print('url-delim: WARN %s' % _eu)
        _alarm_ledger('url-delim', 'WARN', 'url-delim: WARN %s' % _eu)
    # anchor-leak gate (wired 2027-01-01 05:5x CET tick, anchor-leak-lint-candidate
    # step 2): pairwise title-gated anchor-leak census (memo#71 payload-2 as an
    # advisory instrument; as-specified per-CVE-id check over-flags at 37, the
    # sound instrument is same-CVE AND title-sim >= 0.5, then classify).
    # rc1 = gated pairs found (WARN, never fails a build); rc0 = QUIET.
    # Standalone advisory: keep/drop policy rides pending dup-decision.
    # Runtime ~0.5 s. Non-fatal.
    try:
        import subprocess as _spa, sys as _sysa
        _al = _spa.run([_sysa.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'anchor-leak-census.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=60)
        _all = ((_al.stdout or '').strip().splitlines() or ['?'])[-1]
        if not _all.startswith('anchor-leak:'):
            _all = 'anchor-leak: ' + _all
        if _al.returncode == 0:
            print(_all)
            _alarm_ledger('anchor-leak', 'OK', _all)
        elif _al.returncode == 1:
            print(_all)
            _alarm_ledger('anchor-leak', 'WARN', _all)
        else:
            _all = 'anchor-leak: WARN rc=%d' % _al.returncode
            print(_all)
            _alarm_ledger('anchor-leak', 'WARN', _all)
    except Exception as _eua:
        print('anchor-leak: WARN %s' % _eua)
        _alarm_ledger('anchor-leak', 'WARN', 'anchor-leak: WARN %s' % _eua)
    # growth-day trigger gate (wired 2027-01-02 05:34 CET tick,
    # growth-day-trigger step 2): mechanical enforcement of the
    # "first non-holiday build day with corpus growth (earliest 2027-01-02)"
    # trigger the H73-3 re-verify residual + r2 window T2 wait on (was
    # prose-only). rc0 = TRIGGERED (EVENT: gated residuals now ripe),
    # rc1 = NOT-YET (flat/below baseline, normal), rc2 = WARN. Non-fatal.
    try:
        import subprocess as _spg, sys as _sysg
        _gd = _spg.run([_sysg.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'growth-day-trigger.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=60)
        import json as _jsg
        try:
            _gdj = _jsg.loads(_gd.stdout or '{}')
            _gdt = _gdj.get('triggered')
            _gdm = ('growth-day: TRIGGERED %s (n=%s > baseline %s)'
                    % (_gdt, _gdj.get('latest_max_n'), _gdj.get('baseline_recs'))
                    if _gdt else
                    'growth-day: NOT-YET (latest %s max n=%s, baseline %s)'
                    % (_gdj.get('latest_day'), _gdj.get('latest_max_n'),
                       _gdj.get('baseline_recs')))
        except Exception:
            _gdt = None
            _gdm = 'growth-day: %s rc=%d' % ((_gd.stdout or '').strip()[:120] or 'no output', _gd.returncode)
        if _gd.returncode == 0:
            print(_gdm)
            _alarm_ledger('growth-day', 'EVENT', _gdm)
        elif _gd.returncode == 1:
            print(_gdm)
            _alarm_ledger('growth-day', 'OK', _gdm)
        else:
            _gdm = 'growth-day: WARN rc=%d' % _gd.returncode
            print(_gdm)
            _alarm_ledger('growth-day', 'WARN', _gdm)
    except Exception as _eug:
        print('growth-day: WARN %s' % _eug)
        _alarm_ledger('growth-day', 'WARN', 'growth-day: WARN %s' % _eug)
    # proposal-decay gate (wired 2027-01-01 09:0x CET tick,
    # proposal-decay-census step 3): recurring staleness census over
    # proposals/ - pinned numeric claims adjudicated against the corpus
    # size AT THE DOCUMENT'S DATE (date-axis reference + 3-day ingest-lag
    # window + historical-marker and ack-file suppression; calibrated
    # 2027-01-01: 0 candidates on the live corpus, rc1 verified on a
    # synthetic stale pin). rc1 = unadjudicated stale candidates found
    # (WARN, never fails a build); rc0 = QUIET. Runtime ~0.3 s. Non-fatal.
    try:
        import subprocess as _spd, sys as _sysd
        _pd = _spd.run([_sysd.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'proposal-decay-census.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=60)
        _pdlines = ((_pd.stdout or '').strip().splitlines() or [])
        _pdl = next((l for l in _pdlines
                     if l.startswith('proposal-decay:')),
                    'proposal-decay: <no output>')
        if _pd.returncode == 0:
            print(_pdl)
            _alarm_ledger('proposal-decay', 'OK', _pdl)
        elif _pd.returncode == 1:
            print(_pdl)
            _alarm_ledger('proposal-decay', 'WARN', _pdl)
        else:
            _pdl = 'proposal-decay: WARN rc=%d' % _pd.returncode
            print(_pdl)
            _alarm_ledger('proposal-decay', 'WARN', _pdl)
    except Exception as _eupd:
        print('proposal-decay: WARN %s' % _eupd)
        _alarm_ledger('proposal-decay', 'WARN',
                      'proposal-decay: WARN %s' % _eupd)
    # recap-format gate (wired 2027-01-02 05:5x CET tick,
    # recap-format-gate step 3): mechanical enforcement of the tick-post
    # FORMAT LOCK (prose convention in jobs.json: '\U0001f52c HH:MM CET
    # tick:' prefix + <500 chars) - the interfaces-without-enforcement
    # class (memo#1/#54 lineage). Read-only REST fetch of newest 50
    # #lab-recaps messages; rc0=clean, rc1=violations (WARN+ledger),
    # rc2=degraded. Non-fatal.
    try:
        import subprocess as _srf, sys as _sysrf
        _rf = _srf.run([_sysrf.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'recap-format-lint.py')],
                       capture_output=True, text=True, timeout=45)
        _rfl = ((_rf.stdout or '').strip().splitlines() or [])
        _rfo = next((l for l in _rfl if l.startswith('recap-format:')),
                    'recap-format: <no output>')
        if _rf.returncode == 0:
            print(_rfo)
            _alarm_ledger('recap-format', 'OK', _rfo)
        elif _rf.returncode == 1:
            print(_rfo)
            _alarm_ledger('recap-format', 'WARN', _rfo)
        else:
            _rfo = 'recap-format: WARN rc=%d' % _rf.returncode
            print(_rfo)
            _alarm_ledger('recap-format', 'WARN', _rfo)
    except Exception as _erf:
        print('recap-format: WARN %s' % _erf)
        _alarm_ledger('recap-format', 'WARN',
                      'recap-format: WARN %s' % _erf)
    # reference-resolution gate (wired 2027-01-01 12:5x CET tick,
    # gateable-now-wiring step 2): REFERENCE-RESOLUTION class of memo#29
    # had ZERO standing coverage. Scans proposals/*.md for reference
    # resolution: clock-times-as-line-refs and cross-file-shorthand are
    # the two seeded FP classes (extraction-fp-audit) - adjudicated in-tool
    # (clock/biblio/self/xref rules); ack file state/ref-resolution-ack.json
    # suppresses adjudicated findings. Calibrated 2027-01-01: 256 live
    # files rc0, rc1 verified on synthetic dangling/ambiguous refs.
    # rc1 = unadjudicated candidates (WARN, never fails a build); rc0 =
    # QUIET; rc2 = tool error. Runtime ~0.5 s. Non-fatal.
    try:
        import subprocess as _srr, sys as _sysr
        _rr = _srr.run([_sysr.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'reference-resolution.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=60)
        _rrl = ((_rr.stdout or '').strip().splitlines() or [])
        _rrl = next((l for l in _rrl if l.startswith('ref-resolution:')),
                    'ref-resolution: <no output>')
        if _rr.returncode == 0:
            print(_rrl)
            _alarm_ledger('ref-resolution', 'OK', _rrl)
        elif _rr.returncode == 1:
            print(_rrl)
            _alarm_ledger('ref-resolution', 'WARN', _rrl)
        else:
            _rrl = 'ref-resolution: WARN rc=%d' % _rr.returncode
            print(_rrl)
            _alarm_ledger('ref-resolution', 'WARN', _rrl)
    except Exception as _eurr:
        print('ref-resolution: WARN %s' % _eurr)
        _alarm_ledger('ref-resolution', 'WARN',
                      'ref-resolution: WARN %s' % _eurr)
    # truncation-scan gate (wired 2027-01-01 13:0x CET tick,
    # gateable-now-wiring step 3): EXTRACTION-KEYING class of memo#29.
    # truncation_scan.py existed in bin unwired since 12-27; adjudicated
    # this tick: wire in --truncated-only alarm mode. The PARTIAL class
    # (4 persistent, all benign: ledger conditions capture the operational
    # claim as a faithful prefix; source blocks carry trailing commentary)
    # is demoted to INFO; only the namesake TRUNCATED class (condition ==
    # line 1 only, continuation lost) sets rc1. rc1 = TRUNCATED present
    # (WARN, never fails a build); rc0 = quiet; rc2 = tool error.
    # Non-fatal. Runtime ~0.3 s.
    try:
        import subprocess as _str, sys as _syst
        _st = _syst  # keep name distinct
        _stc = _str.run([_syst.executable,
                         str(HOME / 'lab-archive' / 'bin'
                             / 'truncation_scan.py'),
                         '--census', '--truncated-only', '--quiet'],
                        capture_output=True, text=True, timeout=60)
        _stl = ((_stc.stdout or '').strip().splitlines() or [])
        _stl = next((l for l in _stl if l.startswith('truncation-scan:')),
                    'truncation-scan: <no output>')
        if _stc.returncode == 0:
            print(_stl)
            _alarm_ledger('truncation-scan', 'OK', _stl)
        elif _stc.returncode == 1:
            print(_stl)
            _alarm_ledger('truncation-scan', 'WARN', _stl)
        else:
            _stl = 'truncation-scan: WARN rc=%d' % _stc.returncode
            print(_stl)
            _alarm_ledger('truncation-scan', 'WARN', _stl)
    except Exception as _etr:
        print('truncation-scan: WARN %s' % _etr)
        _alarm_ledger('truncation-scan', 'WARN',
                      'truncation-scan: WARN %s' % _etr)
    # gated-work reminder gate (wired 2027-01-01 10:5x CET tick,
    # q1-gated-work-calendar step 2): prints the next-due date-gated
    # commitment from state/q1-gated-work-calendar-2027-01-01.json so a
    # dated commitment can never be lost across the four state surfaces.
    # rc1 = overdue items exist (WARN, never fails a build); rc0 = quiet;
    # rc2 = tool error. Runtime ~0.1 s. Non-fatal.
    try:
        import subprocess as _sws, sys as _syss
        _sw = _sws.run([_syss.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'gated-work-reminder.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=30)
        _swl = ((_sw.stdout or '').strip().splitlines() or [])
        _swl = next((l for l in _swl if l.startswith('gated-work:')),
                    'gated-work: <no output>')
        if _sw.returncode == 0:
            print(_swl)
            _alarm_ledger('gated-work', 'OK', _swl)
        elif _sw.returncode == 1:
            print(_swl)
            _alarm_ledger('gated-work', 'WARN', _swl)
        else:
            _swl = 'gated-work: WARN rc=%d' % _sw.returncode
            print(_swl)
            _alarm_ledger('gated-work', 'WARN', _swl)
    except Exception as _ewg:
        print('gated-work: WARN %s' % _ewg)
        _alarm_ledger('gated-work', 'WARN', 'gated-work: WARN %s' % _ewg)
    # calendar-coverage-audit gate (wired 2027-01-01 13:3x CET tick,
    # calendar-coverage-audit project step 2): cross-checks every date-gated
    # PENDING hook against state/q1-gated-work-calendar-2027-01-01.json, so a
    # dated commitment living only in proposal prose can never be lost (the
    # 12-28 residual-trigger-audit failure class). rc1 = unmapped date-gated
    # hook (WARN, never fails a build); rc0 = quiet; rc2 = tool error.
    # Runtime ~0.1 s. Non-fatal.
    try:
        import subprocess as _sca, sys as _syc
        _sc = _sca.run([_syc.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'calendar-coverage-audit.py')],
                       capture_output=True, text=True, timeout=60)
        _scl = ((_sc.stdout or '').strip().splitlines() or [])
        _scl = next((l for l in _scl
                     if l.startswith('calendar-coverage-audit:')),
                    'calendar-coverage-audit: <no output>')
        if _sc.returncode == 0:
            print(_scl)
            _alarm_ledger('calendar-coverage-audit', 'OK', _scl)
        elif _sc.returncode == 1:
            print(_scl)
            _alarm_ledger('calendar-coverage-audit', 'WARN',
                          _scl + ' | gaps: see bin/calendar-coverage-audit.py')
        else:
            _scl = 'calendar-coverage-audit: WARN rc=%d' % _sc.returncode
            print(_scl)
            _alarm_ledger('calendar-coverage-audit', 'WARN', _scl)
    except Exception as _eca:
        print('calendar-coverage-audit: WARN %s' % _eca)
        _alarm_ledger('calendar-coverage-audit', 'WARN',
                      'calendar-coverage-audit: WARN %s' % _eca)
    # pin-gate-matrix gate (wired 2026-12-29 15:5x CET tick, pin-gate-matrix-tool
    # step 3): re-derives the memo#52 prompt-pin x gate x drift matrix from live
    # sources (digest job f4e3df0 prompt, validate-dataset.py, corpus n=175).
    # rc1 = DIVERGENCE vs memo#52 EXPECTED (prompt/gate edits or drift-state
    # changes since the audit) - converts silent schema-tooling regression into
    # an alarmed class. Runtime ~0.05 s. Non-fatal.
    try:
        import subprocess as _spg, sys as _sysg
        _pg = _spg.run([_sysg.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'pin-gate-matrix.py'),
                        '--check'],
                       capture_output=True, text=True, timeout=60)
        _pg_lines = ((_pg.stdout or '').strip().splitlines())
        _pg_div = [_l.strip() for _l in _pg_lines
                   if 'DIVERGENCES' in _l or 'expected' in _l]
        if _pg.returncode == 0:
            _pg_n = (_pg_lines[0].split('@ ')[-1].split(' ')[0]
                     if _pg_lines and '@ ' in _pg_lines[0] else '?')
            _pg_sum = ('pin-gate-matrix: OK matrix matches memo#52 EXPECTED '
                       '(@ %s)' % _pg_n)
            print(_pg_sum)
            _alarm_ledger('pin-gate-matrix', 'OK', _pg_sum)
        elif _pg.returncode == 1:
            _pg_sum = 'pin-gate-matrix: DIVERGENCE ' + ' | '.join(_pg_div[:6])
            print(_pg_sum)
            _alarm_ledger('pin-gate-matrix', 'FAIL', _pg_sum)
            for _l in _pg_div:
                print('pin-gate-matrix:   ' + _l)
        else:
            _pg_sum = ('pin-gate-matrix: WARN '
                       + ((_pg.stdout or _pg.stderr).strip().replace('\n', ' | ')[:200]
                          or 'rc=%d' % _pg.returncode))
            print(_pg_sum)
            _alarm_ledger('pin-gate-matrix', 'WARN', _pg_sum)
    except Exception as _epg:
        print('pin-gate-matrix: WARN %s' % _epg)
        _alarm_ledger('pin-gate-matrix', 'WARN',
                      'pin-gate-matrix: WARN %s' % _epg)
    # weekday-presence gate (wired 2026-12-30 05:3x CET tick,
    # weekday-presence-gate project step-2): alarms on zero-record WEEKDAYS
    # inside the corpus effective window (>=2026-12-14 per year-end retro
    # finding 1); current day excluded (03:00 build precedes 07:30 digest).
    # rc1 = ALARM, rc0 = OK, other = WARN. Runtime <0.1 s. Non-fatal.
    try:
        import subprocess as _spw, sys as _sysw
        _wp = _spw.run([_sysw.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'weekday-presence-gate.py')],
                       capture_output=True, text=True, timeout=60)
        _wp_sum = ((_wp.stdout or _wp.stderr).strip()
                   .replace('\n', ' | ')[:300] or 'rc=%d' % _wp.returncode)
        if _wp.returncode == 0:
            print('weekday-presence: OK ' + _wp_sum)
            _alarm_ledger('weekday-presence', 'OK', _wp_sum)
        elif _wp.returncode == 1:
            print('weekday-presence: ALARM ' + _wp_sum)
            _alarm_ledger('weekday-presence', 'FAIL', _wp_sum)
        else:
            print('weekday-presence: WARN ' + _wp_sum)
            _alarm_ledger('weekday-presence', 'WARN', _wp_sum)
    except Exception as _epw:
        print('weekday-presence: WARN %s' % _epw)
        _alarm_ledger('weekday-presence', 'WARN',
                      'weekday-presence: WARN %s' % _epw)
    # H60-2 baseline re-derivation gate (wired 2026-12-31 06:5x CET tick,
    # h60-2-rederivation project): mechanically re-derives the memo#60
    # December profile from the live corpus and diffs vs the pinned baseline
    # (state/corpus-december-close-profile.json). rc1 = DRIFT (falsification
    # candidate per H60-2 - adjudicate against documented corpus events),
    # rc0 = OK, other = WARN. Non-fatal. Runtime <0.5 s.
    try:
        import subprocess as _spb, sys as _sysb
        _hb = _spb.run([_sysb.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'corpus-baseline-rederive.py')],
                       capture_output=True, text=True, timeout=60)
        _hb_sum = ((_hb.stdout or _hb.stderr).strip()
                   .replace('\n', ' | ')[:300] or 'rc=%d' % _hb.returncode)
        if _hb.returncode == 0:
            print('h60-2-baseline: OK ' + _hb_sum)
            _alarm_ledger('h60-2-baseline', 'OK', _hb_sum)
        elif _hb.returncode == 1:
            print('h60-2-baseline: ALARM ' + _hb_sum)
            _alarm_ledger('h60-2-baseline', 'FAIL', _hb_sum)
        else:
            print('h60-2-baseline: WARN ' + _hb_sum)
            _alarm_ledger('h60-2-baseline', 'WARN', _hb_sum)
    except Exception as _ehb:
        print('h60-2-baseline: WARN %s' % _ehb)
        _alarm_ledger('h60-2-baseline', 'WARN',
                      'h60-2-baseline: WARN %s' % _ehb)
    # append-only integrity gate (wired 2026-12-31 05:2x CET tick,
    # append-only-integrity-gate project step-2): prefix-hash check on the
    # baselined head of protected append-only files (lab-notebook.md);
    # rc1 = ALARM (in-place edit/shrink of history), rc0 = OK/intact.
    # Non-fatal. Runtime <0.1 s.
    try:
        import subprocess as _spo, sys as _syso
        _ao = _spo.run([_syso.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'append-only-check.py')],
                       capture_output=True, text=True, timeout=60)
        _ao_sum = ((_ao.stdout or _ao.stderr).strip()
                   .replace('\n', ' | ')[:300] or 'rc=%d' % _ao.returncode)
        if _ao.returncode == 0:
            print('append-only: OK ' + _ao_sum)
            _alarm_ledger('append-only', 'OK', _ao_sum)
        elif _ao.returncode == 1:
            print('append-only: ALARM ' + _ao_sum)
            _alarm_ledger('append-only', 'FAIL', _ao_sum)
        else:
            print('append-only: WARN ' + _ao_sum)
            _alarm_ledger('append-only', 'WARN', _ao_sum)
    except Exception as _epao:
        print('append-only: WARN %s' % _epao)
        _alarm_ledger('append-only', 'WARN',
                      'append-only: WARN %s' % _epao)
    # port-surface gate (wired 2026-12-31 06:1x CET tick, port-surface-audit
    # project step-2): LISTEN-socket surface vs adjudicated baseline;
    # rc1 = ALARM (new listener or bind widened past baseline scope),
    # rc0 = OK (info-only drift: port-changed/missing), other = WARN.
    # Guards the hard limit "no new listening ports / no exposure beyond
    # the private interface without a report first". Runtime ~1-2 s
    # (proc scan). Non-fatal.
    try:
        import subprocess as _spp, sys as _syst
        _ps = _spp.run([_syst.executable,
                        str(HOME / 'lab-archive' / 'bin'
                            / 'port-surface-audit.py')],
                       capture_output=True, text=True, timeout=60)
        _ps_lines = ((_ps.stdout or _ps.stderr).strip()
                     .replace('\n', ' | ')[:300] or 'rc=%d' % _ps.returncode)
        if _ps.returncode == 0:
            print('port-surface: OK ' + _ps_lines)
            _alarm_ledger('port-surface', 'OK', _ps_lines)
        elif _ps.returncode == 1:
            print('port-surface: ALARM ' + _ps_lines)
            _alarm_ledger('port-surface', 'FAIL', _ps_lines)
        else:
            print('port-surface: WARN ' + _ps_lines)
            _alarm_ledger('port-surface', 'WARN', _ps_lines)
    except Exception as _epps:
        print('port-surface: WARN %s' % _epps)
        _alarm_ledger('port-surface', 'WARN',
                      'port-surface: WARN %s' % _epps)
    # stdlib-import gate (wired 2026-12-31 07:5x CET tick,
    # stdlib-import-audit project): AST-scans every bin/*.py import and
    # classifies STDLIB/LOCAL/THIRD-PARTY against the 'never install
    # packages; stdlib only' hard limit. rc1 = third-party import found
    # (ALARM), rc0 = clean, rc2 = bad dir/syntax error. Non-fatal.
    # Runtime <0.5 s.
    try:
        import subprocess as _ssi, sys as _syss
        _sia = _ssi.run([_syss.executable,
                         str(HOME / 'lab-archive' / 'bin'
                             / 'stdlib-import-audit.py')],
                        capture_output=True, text=True, timeout=60)
        _sia_sum = ((_sia.stdout or _sia.stderr).strip()
                    .replace('\n', ' | ')[:300] or 'rc=%d' % _sia.returncode)
        if _sia.returncode == 0:
            print('stdlib-import: OK ' + _sia_sum)
            _alarm_ledger('stdlib-import', 'OK', _sia_sum)
        elif _sia.returncode == 1:
            print('stdlib-import: ALARM ' + _sia_sum)
            _alarm_ledger('stdlib-import', 'FAIL', _sia_sum)
        else:
            print('stdlib-import: WARN ' + _sia_sum)
            _alarm_ledger('stdlib-import', 'WARN', _sia_sum)
    except Exception as _esia:
        print('stdlib-import: WARN %s' % _esia)
        _alarm_ledger('stdlib-import', 'WARN',
                      'stdlib-import: WARN %s' % _esia)
    static = deploy_static()
    # research-notes page from lab-notebook.md (wired 2026-12-17 15:4x CET tick);
    # failure here must not fail the build - site is already written.
    try:
        import subprocess as _spn, sys as _sysn
        _rn = _spn.run([_sysn.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'notes-page.py')],
                       capture_output=True, text=True, timeout=30)
        print('notes: ' + ((_rn.stdout or _rn.stderr).strip() or 'rc=%d' % _rn.returncode))
    except Exception as _en:
        print(f'notes: WARN {_en}')
    # sources page (wired 2026-12-17 22:0x CET tick); same non-fatal pattern.
    try:
        import subprocess as _sps, sys as _syss
        _rs = _sps.run([_syss.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'sources-page.py')],
                       capture_output=True, text=True, timeout=30)
        print('sources: ' + ((_rs.stdout or _rs.stderr).strip() or 'rc=%d' % _rs.returncode))
    except Exception as _es:
        print(f'sources: WARN {_es}')
    rows = read_dataset()
    detail_names = build_details(rows)
    build(rows, detail_names)
    build_stats(rows)
    n_ctry = build_countries(rows, detail_names)
    n_act = build_actors(rows, detail_names)
    n_tl = build_timeline(rows, detail_names)
    n_new, latest_dg = build_new(rows, detail_names)
    n_feed = build_feed(rows, detail_names)
    n_rfeed = build_reports_feed()
    n_map = build_sitemap(rows, detail_names)
    n_man = build_manifest()
    n_html = len(list(REPORTS.glob('*.html')))
    print(f'archive built: {len(rows)} dataset rows, {n_act} actor groups, '
          f'{n_tl} timeline points, '
          f'{n_feed} feed entries, '
          f'{n_rfeed} report-feed entries, {n_new} new-since-digest items '
          f'({latest_dg}), '
          f'{n_map} sitemap urls, {n_man} manifest entries, '
          f'{n_html} html reports, '
          f'{copied} newly copied, {static} static pages deployed')

    # integrity audit trail: append one hash-log entry per build so the
    # append-only record stays current even when no interactive run of
    # dataset-integrity.py happens (wired 2026-12-17 06:2x CET tick; the
    # log was previously only updated manually and went hours stale).
    # Failure here must not fail the build - site is already written.
    try:
        import subprocess as _sp
        import sys as _sys
        _r = _sp.run([_sys.executable,
                      str(HOME / 'lab-archive' / 'bin' / 'dataset-integrity.py')],
                     capture_output=True, text=True, timeout=30)
        print(f'integrity: {(_r.stdout or _r.stderr).strip() or "rc=%d" % _r.returncode}')
    except Exception as _e:
        print(f'integrity: WARN {_e}')

    # sidecar-coverage gate (wired 2026-12-26 14:2x CET tick, project
    # sidecar-coverage-gate step 2): corpus-vs-sidecar actor drift detector;
    # the 4x-hand-repaired sidecar drift class becomes hourly-observable.
    # Non-fatal: rc1 (DRIFT) prints a WARN line; failures degrade to a note.
    try:
        import subprocess as _sp4
        import sys as _sys4
        _r4 = _sp4.run([_sys4.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'sidecar-coverage.py'),
                        '--quiet'],
                       capture_output=True, text=True, timeout=30)
        _out4 = (_r4.stdout or _r4.stderr).strip() or 'rc=%d' % _r4.returncode
        if not _out4.startswith('sidecar-coverage:'):
            _out4 = 'sidecar-coverage: ' + _out4
        if _r4.returncode == 0:
            print(_out4)
        else:
            print(_out4.replace('sidecar-coverage: ', 'sidecar-coverage: WARN ', 1))
            _alarm_ledger('sidecar-coverage', 'WARN', _out4.replace('sidecar-coverage: ', 'sidecar-coverage: WARN ', 1))
    except Exception as _e4:
        print('sidecar-coverage: WARN %s' % _e4)

    # state-backup ring (wired 2026-12-26 15:2x CET tick, project
    # state-backup-ring step 1): hourly snapshot of the autonomy state.json;
    # the 14:51 corruption class (raw bypass write, backlog declared
    # unrecoverable) becomes a one-command restore. Non-fatal: rc!=0 or
    # exception prints a WARN line only.
    try:
        import subprocess as _sp5
        import sys as _sys5
        _r5 = _sp5.run([_sys5.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'state-backup.py')],
                       capture_output=True, text=True, timeout=30)
        _out5 = (_r5.stdout or _r5.stderr).strip() or 'rc=%d' % _r5.returncode
        if not _out5.startswith('state-backup:'):
            _out5 = 'state-backup: ' + _out5
        if _r5.returncode == 0 and 'CORRUPT-snapshot' not in _out5:
            print(_out5)
        else:
            _w5 = _out5.replace('state-backup: ', 'state-backup: WARN ', 1)
            print(_w5)
            _alarm_ledger('state-backup', 'WARN', _w5)
    except Exception as _e5:
        print('state-backup: WARN %s' % _e5)

    # restore-readiness-wiring step 2 (wired 2027-01-01 14:5x CET tick):
    # H1 ring-integrity enforcement. The snapshot above proves the ring
    # GROWS; this proves the ring is RESTORABLE (newest member parses +
    # key shapes match live). Hook H1 (state-backup-ring-2026-12-26.md:49)
    # conditions on '--verify rc0 at any build'; audit F1 found the
    # condition was satisfied only outside builds (memo#1 pattern:
    # claimed interface, unenforced). Non-fatal: rc!=0 or exception
    # prints a WARN line only, never fails the build.
    try:
        import subprocess as _sp5v
        import sys as _sys5v
        _r5v = _sp5v.run([_sys5v.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'state-backup.py'),
                          '--verify'],
                         capture_output=True, text=True, timeout=30)
        _out5v = (_r5v.stdout or _r5v.stderr).strip() or 'rc=%d' % _r5v.returncode
        if not _out5v.startswith('state-backup'):
            _out5v = 'state-backup-verify: ' + _out5v
        if _r5v.returncode == 0:
            print(_out5v)
        else:
            _w5v = _out5v.replace('state-backup: ', 'state-backup-verify: WARN ', 1)
            print(_w5v)
            _alarm_ledger('state-backup-verify', 'WARN', _w5v)
    except Exception as _e5v:
        print('state-backup-verify: WARN %s' % _e5v)

    # user-question-watch gate (wired 2027-01-01 16:3x CET tick, project
    # user-question-watch step 2): watches the USER->LAB direction - flags
    # #general user messages older than --age-min with no textual bot reply
    # after. Non-fatal: rc1 (unanswered found) prints a WARN line + alarm
    # ledger; rc2 (fetch/token error) degrades to a note. Never fails build.
    try:
        import subprocess as _spuq
        import sys as _sysuq
        _ruq = _spuq.run([_sysuq.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'user-question-watch.py')],
                         capture_output=True, text=True, timeout=40)
        _outq = (_ruq.stdout or _ruq.stderr).strip() or 'rc=%d' % _ruq.returncode
        if _ruq.returncode == 0:
            print('user-question-watch: %s' % _outq.splitlines()[-1])
        else:
            _wq = 'user-question-watch: WARN ' + ' | '.join(_outq.splitlines())
            print(_wq)
            if _ruq.returncode == 1:
                _alarm_ledger('user-question-watch', 'UNANSWERED', _wq)
    except Exception as _euq:
        print('user-question-watch: WARN %s' % _euq)

    # post-build sync guard (wired 2026-12-17 21:1x CET tick): build() copies
    # the canonical dataset to site/data/incidents.jsonl; deploy-sync.py
    # verifies the copy landed byte-identical. Catches a swallowed copy failure
    # or any divergence. Failure here must not fail the build - site is written.
    try:
        import subprocess as _sp3
        import sys as _sys3
        _r3 = _sp3.run([_sys3.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'deploy-sync.py')],
                       capture_output=True, text=True, timeout=30)
        _out3 = (_r3.stdout or _r3.stderr).strip()
        _status = next((l for l in _out3.splitlines()
                        if l.startswith(('SYNC OK', 'DIVERGED', 'ERROR'))),
                       'rc=%d' % _r3.returncode)
        print(f'sync: {_status}')
    except Exception as _e3:
        print(f'sync: WARN {_e3}')

    # schema drift alarm (wired 2026-12-17 22:3x CET tick): run
    # validate-dataset.py against both dataset copies every build.
    # rc=1 = findings; known baseline is the sector/countries type drift
    # (proposals/schema-drift-repair-map-2026-12-17.md, user decision
    # pending) - the alarm's value is the DELTA: new drift (e.g. a digest
    # record with string sector) is caught within the hour instead of at
    # the next ad-hoc tick check. Failure here must not fail the build.
    try:
        import subprocess as _sp4
        import sys as _sys4
        _r4 = _sp4.run([_sys4.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'validate-dataset.py')],
                       capture_output=True, text=True, timeout=60)
        _out4 = (_r4.stdout or _r4.stderr) or ''
        _nfind = sum(1 for _l in _out4.splitlines() if _l.strip().startswith('- '))
        _v4 = ('validate: %s (%d findings)' % (
            'CLEAN' if _r4.returncode == 0 else 'DRIFT', _nfind))
        print(_v4)
        _alarm_ledger_auto('validate', _v4)
    except Exception as _e4:
        print('validate: WARN %s' % _e4)
        _alarm_ledger('validate', 'WARN', 'validate: WARN %s' % _e4)

    # lint-gate (wired 2026-12-18 04:2x CET tick): schema-lint.py --json gives
    # a stable per-record issue count (validate-dataset double-counts rec-31
    # across canonical+site paths, inflating its count - idea_backlog item
    # 'lint-gate'). Warn (never fail) when the count RISES vs the stored
    # baseline; delta-alarm semantics: the baseline is refreshed every build,
    # so each rise alerts once. Baseline file is derived state (rewritten each
    # build, like sha256sums.txt), not persistent dataset data.
    try:
        import subprocess as _sp5
        import sys as _sys5
        _r5 = _sp5.run([_sys5.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'schema-lint.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=60)
        _cur = json.loads(_r5.stdout)['summary']
        _base_path = HOME / 'lab-archive' / 'state' / 'lint-gate.json'
        _base_path.parent.mkdir(exist_ok=True)
        _base = None
        if _base_path.exists():
            try:
                _base = json.loads(_base_path.read_text()).get('issues')
            except Exception:
                _base = None
        _now5 = datetime.datetime.now(datetime.timezone.utc).strftime(
            '%Y-%m-%dT%H:%M:%SZ')
        if _base is None:
            _cls5 = 'OK'
            _msg = 'lint-gate: baseline %d issues (%d records)' % (
                _cur['issues'], _cur['records'])
        elif _cur['issues'] > _base:
            _cls5 = 'WARN-ROSE'
            _msg = 'lint-gate: WARN ROSE %d -> %d (+%d)' % (
                _base, _cur['issues'], _cur['issues'] - _base)
        elif _cur['issues'] < _base:
            _cls5 = 'IMPROVED'
            _msg = 'lint-gate: improved %d -> %d (-%d)' % (
                _base, _cur['issues'], _base - _cur['issues'])
        else:
            _cls5 = 'OK'
            _msg = 'lint-gate: ok %d issues (%d records)' % (
                _cur['issues'], _cur['records'])
        _tmp5 = _base_path.with_suffix('.json.tmp')
        _tmp5.write_text(json.dumps(
            {'issues': _cur['issues'], 'records': _cur['records'],
             'ts': _now5}) + '\n')
        _tmp5.replace(_base_path)  # atomic write (tick-telemetry convention)
        print(_msg)
        _alarm_ledger('lint-gate', _cls5, _msg)
        # drift-history remedy (2026-12-21, interfaces-without-enforcement
        # step 3): append-only history + memory alarms. Detection semantics
        # above are unchanged (baseline still refreshed every build); this
        # adds (a) a consecutive-rise trend line at >=3 rises and (b) a
        # cumulative line when the count exceeds the ORIGINAL baseline +10.
        # Append-only file; failure here is non-fatal (WARN).
        try:
            _hist_path = HOME / 'lab-archive' / 'state' / 'lint-gate-history.jsonl'
            _hist = []
            if _hist_path.exists():
                for _hl in _hist_path.read_text().splitlines():
                    try:
                        _hist.append(json.loads(_hl))
                    except Exception:
                        pass
            with open(_hist_path, 'a') as _hf:
                _hf.write(json.dumps({'ts': _now5,
                                      'issues': _cur['issues'],
                                      'records': _cur['records']}) + '\n')
            _seq = [_h.get('issues') for _h in _hist[-5:]] + [_cur['issues']]
            _streak = 0
            for _i in range(len(_seq) - 1, 0, -1):
                if (_seq[_i] is not None and _seq[_i - 1] is not None
                        and _seq[_i] > _seq[_i - 1]):
                    _streak += 1
                else:
                    break
            if _streak >= 3:
                _msgt = ('lint-gate: TREND %d consecutive rises %s '
                         '(first build in chain %s)' % (
                             _streak,
                             ' -> '.join(str(x) for x in
                                         _seq[-(_streak + 1):]),
                             _hist[-(_streak + 1)].get('ts', '?')
                             if len(_hist) >= _streak + 1 else 'n/a'))
                print(_msgt)
                _alarm_ledger('lint-gate', 'TREND', _msgt)
            if _hist and _hist[0].get('issues') is not None:
                _first = _hist[0]['issues']
                if _cur['issues'] > _first + 10:
                    _msgc = ('lint-gate: CUMULATIVE +%d vs original '
                             'baseline %d (%s, %d builds ago)' % (
                                 _cur['issues'] - _first, _first,
                                 _hist[0].get('ts', '?'), len(_hist)))
                    print(_msgc)
                    _alarm_ledger('lint-gate', 'CUMULATIVE', _msgc)
        except Exception as _eh:
            print('lint-gate: history WARN %s' % _eh)
            _alarm_ledger('lint-gate', 'WARN',
                          'lint-gate: history WARN %s' % _eh)
    except Exception as _e5:
        print('lint-gate: WARN %s' % _e5)
        _alarm_ledger('lint-gate', 'WARN', 'lint-gate: WARN %s' % _e5)

    # vocab-drift gate (wired 2026-12-18 13:0x CET tick): vocab-drift.py
    # --json summary gives a stable drift-site count (actor-variant
    # clusters + sector-variant domains + unmapped labels). Same
    # delta-alarm semantics as lint-gate: baseline in
    # state/vocab-drift.json is refreshed every build, so each RISE
    # alerts once. Warn only, never fail the build. Baseline file is
    # derived state (rewritten each build), not persistent dataset data.
    try:
        import subprocess as _sp6
        import sys as _sys6
        _r6 = _sp6.run([_sys6.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'vocab-drift.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=60)
        _s6 = json.loads(_r6.stdout)['summary']
        _base6_path = HOME / 'lab-archive' / 'state' / 'vocab-drift.json'
        _base6_path.parent.mkdir(exist_ok=True)
        _base6 = None
        if _base6_path.exists():
            try:
                _base6 = json.loads(_base6_path.read_text()).get('issues')
            except Exception:
                _base6 = None
        _now6 = datetime.datetime.now(datetime.timezone.utc).strftime(
            '%Y-%m-%dT%H:%M:%SZ')
        if _base6 is None:
            _cls6 = 'OK'
            _msg6 = ('vocab-drift: baseline %d issues '
                     '(actor=%d, sector-variants=%d, unmapped=%d, '
                     '%d records)' % (
                         _s6['issues'], _s6['actor_drift'],
                         _s6['sector_variants'], _s6['sector_unmapped'],
                         _s6['records']))
        elif _s6['issues'] > _base6:
            _cls6 = 'WARN-ROSE'
            _msg6 = ('vocab-drift: WARN ROSE %d -> %d (+%d) '
                     '[actor=%d, sector-variants=%d, unmapped=%d]' % (
                         _base6, _s6['issues'], _s6['issues'] - _base6,
                         _s6['actor_drift'], _s6['sector_variants'],
                         _s6['sector_unmapped']))
        elif _s6['issues'] < _base6:
            _cls6 = 'IMPROVED'
            _msg6 = ('vocab-drift: improved %d -> %d (-%d)' % (
                _base6, _s6['issues'], _base6 - _s6['issues']))
        else:
            _cls6 = 'OK'
            _msg6 = ('vocab-drift: ok %d issues '
                     '(actor=%d, sector-variants=%d, unmapped=%d)' % (
                         _s6['issues'], _s6['actor_drift'],
                         _s6['sector_variants'], _s6['sector_unmapped']))
        _tmp6 = _base6_path.with_suffix('.json.tmp')
        _tmp6.write_text(json.dumps({
            'issues': _s6['issues'],
            'actor_drift': _s6['actor_drift'],
            'sector_variants': _s6['sector_variants'],
            'sector_unmapped': _s6['sector_unmapped'],
            'records': _s6['records'],
            'ts': _now6}) + '\n')
        _tmp6.replace(_base6_path)  # atomic write (tick-telemetry convention)
        print(_msg6)
        _alarm_ledger('vocab-drift', _cls6, _msg6)
        # drift-history remedy (2026-12-21, backlog #27, mirrors the
        # lint-gate history block shipped by interfaces-without-enforcement
        # step 3): append-only history + memory alarms. Detection semantics
        # above are unchanged (baseline still refreshed every build); this
        # adds (a) a consecutive-rise trend line at >=3 rises and (b) a
        # cumulative line when the count exceeds the ORIGINAL baseline +10.
        # Append-only file; failure here is non-fatal (WARN).
        try:
            _vhist_path = (HOME / 'lab-archive' / 'state'
                           / 'vocab-drift-history.jsonl')
            _vhist = []
            if _vhist_path.exists():
                for _vhl in _vhist_path.read_text().splitlines():
                    try:
                        _vhist.append(json.loads(_vhl))
                    except Exception:
                        pass
            with open(_vhist_path, 'a') as _vhf:
                _vhf.write(json.dumps({'ts': _now6,
                                       'issues': _s6['issues'],
                                       'records': _s6['records']}) + '\n')
            _vseq = ([_h.get('issues') for _h in _vhist[-5:]]
                     + [_s6['issues']])
            _vstreak = 0
            for _i in range(len(_vseq) - 1, 0, -1):
                if (_vseq[_i] is not None and _vseq[_i - 1] is not None
                        and _vseq[_i] > _vseq[_i - 1]):
                    _vstreak += 1
                else:
                    break
            if _vstreak >= 3:
                _msgt6 = ('vocab-drift: TREND %d consecutive rises %s '
                          '(first build in chain %s)' % (
                              _vstreak,
                              ' -> '.join(str(x) for x in
                                          _vseq[-(_vstreak + 1):]),
                              _vhist[-(_vstreak + 1)].get('ts', '?')
                              if len(_vhist) >= _vstreak + 1 else 'n/a'))
                print(_msgt6)
                _alarm_ledger('vocab-drift', 'TREND', _msgt6)
            if _vhist and _vhist[0].get('issues') is not None:
                _vfirst = _vhist[0]['issues']
                if _s6['issues'] > _vfirst + 10:
                    _msgc6 = ('vocab-drift: CUMULATIVE +%d vs original '
                              'baseline %d (%s, %d builds ago)' % (
                                  _s6['issues'] - _vfirst, _vfirst,
                                  _vhist[0].get('ts', '?'), len(_vhist)))
                    print(_msgc6)
                    _alarm_ledger('vocab-drift', 'CUMULATIVE', _msgc6)
        except Exception as _evh:
            print('vocab-drift: history WARN %s' % _evh)
            _alarm_ledger('vocab-drift', 'WARN',
                          'vocab-drift: history WARN %s' % _evh)
    except Exception as _e6:
        print('vocab-drift: WARN %s' % _e6)
        _alarm_ledger('vocab-drift', 'WARN', 'vocab-drift: WARN %s' % _e6)

    # decisions-page drift gate (wired 2026-12-18 14:0x CET tick): the
    # decisions page went ~30 h stale once while a notebook entry claimed a
    # refresh that never landed on disk. decisions-drift.py compares the
    # page's as-of tag against state.json mtime; WARN when >6 h behind.
    # Same non-fatal pattern - the site is already written by this point.
    try:
        import subprocess as _spd
        import sys as _sysd
        _rd = _spd.run([_sysd.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'decisions-drift.py')],
                       capture_output=True, text=True, timeout=30)
        _ddd = (_rd.stdout or _rd.stderr).strip() or 'decisions-drift: rc=%d' % _rd.returncode
        print(_ddd)
        _alarm_ledger_auto('decisions-drift', _ddd)
    except Exception as _ed:
        print('decisions-drift: WARN %s' % _ed)
        _alarm_ledger('decisions-drift', 'WARN', 'decisions-drift: WARN %s' % _ed)

    # brief-numbers gate (wired 2026-12-24 10:1x CET tick): the pending-
    # decision brief's corpus-count claims went stale 3x in 24 h (94->106->
    # 120) while the digest kept appending; the decision-decay memo (12-22)
    # predicted the recurrence. This gate alarms when the live corpus has
    # grown past the brief's latest claim. Same non-fatal pattern.
    try:
        import subprocess as _spb
        import sys as _sysb
        _rb = _spb.run([_sysb.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'brief-numbers-check.py')],
                       capture_output=True, text=True, timeout=30)
        _dbb = (_rb.stdout or _rb.stderr).strip() or 'brief-numbers-check: rc=%d' % _rb.returncode
        print(_dbb)
        _alarm_ledger_auto('brief-numbers-check', _dbb)
    except Exception as _eb:
        print('brief-numbers-check: WARN %s' % _eb)
        _alarm_ledger('brief-numbers-check', 'WARN', 'brief-numbers-check: WARN %s' % _eb)

    # source-corroboration informational line (wired 2026-12-24 10:5x CET
    # tick): distinct-domain corroboration census (memo
    # proposals/source-corroboration-census-2026-12-24.md) - makes drift in
    # the single-publisher share visible at every build. Informational only.
    try:
        import subprocess as _spcor
        import sys as _syscor
        _rc = _spcor.run([_syscor.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'source-corroboration.py')],
                         capture_output=True, text=True, timeout=30)
        print((_rc.stdout or _rc.stderr).strip() or 'source-corroboration: rc=%d' % _rc.returncode)
    except Exception as _ebcor:
        print('source-corroboration: WARN %s' % _ebcor)

    # cron-ref gate (wired 2026-12-24 14:1x CET tick): path references inside
    # cron job prompts must resolve (the 2026-12-17 rename broke /home/hermes
    # paths; nothing checked prompt-side references). Non-fatal warn pattern.
    try:
        import subprocess as _spr
        import sys as _sysr
        _rr = _spr.run([_sysr.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'cron-ref-check.py')],
                       capture_output=True, text=True, timeout=30)
        _dcr = (_rr.stdout or _rr.stderr).strip() or 'cron-ref-check: rc=%d' % _rr.returncode
        print(_dcr)
        _alarm_ledger_auto('cron-ref-check', _dcr)
    except Exception as _ebr:
        print('cron-ref-check: WARN %s' % _ebr)
        _alarm_ledger('cron-ref-check', 'WARN', 'cron-ref-check: WARN %s' % _ebr)

    # gate-existence gate (wired 2026-12-24 14:3x CET tick, gate-coverage-map
    # step 2): every build-wired guard label must still appear in a recent
    # build log; a guard that silently stops running (swallowed exception,
    # refactor casualty - the 12:17 three-gate simultaneous decay) alarms
    # within the hour. Non-fatal warn pattern.
    try:
        import subprocess as _spge
        import sys as _sysge
        _rge = _spge.run([_sysge.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'gate-existence-check.py')],
                         capture_output=True, text=True, timeout=30)
        _dge = (_rge.stdout or _rge.stderr).strip() or 'gate-existence-check: rc=%d' % _rge.returncode
        print(_dge)
        _alarm_ledger_auto('gate-existence-check', _dge)
    except Exception as _ebge:
        print('gate-existence-check: WARN %s' % _ebge)
        _alarm_ledger('gate-existence-check', 'WARN', 'gate-existence-check: WARN %s' % _ebge)

    # gate-canary gate (wired 2026-12-24 15:2x CET tick, gate-canary-suite
    # step 3): presence (gate-existence) proves labels print; EFFICACY
    # proves alarms fire. 13 drills over 12 labels run each gate against a
    # synthetic stale/broken input (scratch fixtures only, read-only vs
    # live data). Wiring decision: BUILD-WIRED non-fatal - runtime 0.43 s,
    # no persistent writes. A gate whose alarm path dies shows CANARY-FAIL.
    try:
        import subprocess as _spgc
        import sys as _sysgc
        _rgc = _spgc.run([_sysgc.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'gate-canary.py')],
                         capture_output=True, text=True, timeout=120)
        _out = (_rgc.stdout or _rgc.stderr).strip()
        # print only the summary line + any FAIL lines (keep build log tight)
        _keep = [l for l in _out.splitlines()
                 if 'CANARY-FAIL' in l or l.startswith('canary:')]
        _cgc = '\n'.join(_keep) or 'gate-canary: rc=%d' % _rgc.returncode
        print(_cgc)
        _alarm_ledger_auto('gate-canary', _cgc)
    except Exception as _ebgc:
        print('gate-canary: WARN %s' % _ebgc)
        _alarm_ledger('gate-canary', 'WARN', 'gate-canary: WARN %s' % _ebgc)

    # citation-index informational line (wired 2026-12-18 ~15:2x CET tick):
    # consolidation framing (notebook 2026-12-18 12:01 Ribot-gradient note;
    # synthesis memo #3; proposals/citation-index-2026-12-18.md). Prints how
    # many incident records are cross-referenced vs orphan. Informational
    # only - never fails the build (lint-gate pattern).
    try:
        import subprocess as _spc
        import sys as _sysc
        _jc = _spc.run([_sysc.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'citation-index.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _jc.returncode == 0 and _jc.stdout.strip():
            _d = json.loads(_jc.stdout)
            print('citation-index: %d recs - consolidated=%d thin=%d '
                  'orphan=%d ghost=%d' % (
                      _d['total_records'], _d['consolidated'], _d['thin'],
                      _d['orphan'], len(_d['ghost_positions'])))
        else:
            print('citation-index: WARN rc=%d' % _jc.returncode)
    except Exception as _ec:
        print('citation-index: WARN %s' % _ec)

    # ledger-census informational line (wired 2026-12-26 ~04:4x CET tick,
    # project ledger-census-build-wiring): gives state/alarm-ledger.jsonl a
    # continuous reader - the 03:16 memo named 'an instrument without a
    # reader is an unmeasured instrument'. Prints the v2 delta-constancy
    # class counts (authoritative boundary per ledger-census-v2 memo H2).
    # Informational only - never fails the build (citation-index pattern).
    try:
        import subprocess as _spl
        import sys as _sysl
        _jcl = _spl.run([_sysl.executable,
                         str(HOME / 'lab-archive' / 'bin' /
                             'alarm-ledger-census.py'), '--summary'],
                        capture_output=True, text=True, timeout=30)
        if _jcl.returncode == 0 and _jcl.stdout.strip():
            print(_jcl.stdout.strip())
        else:
            print('ledger-census: WARN rc=%d' % _jcl.returncode)
    except Exception as _ecl:
        print('ledger-census: WARN %s' % _ecl)

    # frozen-archive trigger line (wired 2026-12-28 ~07:0x CET tick,
    # project frozen-archive-precursor STEP2): hourly trigger status for
    # backlog #60 - prints FROZEN rows / ledger bytes vs the 300-row /
    # 1.0MB trigger; on MET the tool self-executes (writes the derived
    # view + meta), so the trigger tick is pure observation. Non-fatal
    # (ledger-census pattern).
    try:
        import subprocess as _spf
        import sys as _sysf
        _jf = _spf.run([_sysf.executable,
                        str(HOME / 'lab-archive' / 'bin' /
                            'frozen-archive.py')],
                       capture_output=True, text=True, timeout=180)
        if _jf.returncode == 0 and _jf.stdout.strip():
            print(_jf.stdout.strip())
        else:
            print('frozen-archive: WARN rc=%d' % _jf.returncode)
    except Exception as _ef:
        print('frozen-archive: WARN %s' % _ef)

    # trigger-eta forecast line (wired 2026-12-28 ~09:0x CET tick,
    # project trigger-eta-tool STEP2): hourly two-factor forecast for the
    # memo#36 5000-row watch threshold - builds x rate model, so every
    # future threshold ETA is visible without a tick (frozen-archive
    # pattern, non-fatal).
    try:
        import subprocess as _spt
        import sys as _syt
        _jt = _spt.run([_syt.executable,
                        str(HOME / 'lab-archive' / 'bin' /
                            'trigger-eta.py'),
                        '--metric', 'rows', '--threshold', '5000'],
                       capture_output=True, text=True, timeout=120)
        if _jt.returncode == 0 and _jt.stdout.strip():
            # only the FORECAST lines, not the backtest block
            _keep = [l for l in _jt.stdout.splitlines()
                     if l.startswith(('trigger-eta:', 'FORECAST',
                                      '  (calendar'))]
            print('\n'.join(_keep) if _keep else _jt.stdout.strip())
        else:
            print('trigger-eta: WARN rc=%d' % _jt.returncode)
    except Exception as _et:
        print('trigger-eta: WARN %s' % _et)

    # ledger-5k watch line (wired 2026-12-28 ~09:5x CET tick, project
    # ledger-5k-consolidation-review STEP1): status for the memo#36
    # 5000-row WATCH threshold; on MET points at the pre-written response
    # checklist (state/ledger-5k-consolidation-review-checklist.md) so the
    # crossing tick executes instead of improvising. Non-fatal
    # (ledger-census pattern).
    try:
        _ledger5k = HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'
        _n5k = sum(1 for _ in open(_ledger5k)) if _ledger5k.exists() else 0
        _chk5k = HOME / 'lab-archive' / 'state' / \
            'ledger-5k-consolidation-review-checklist.md'
        if _n5k >= 5000:
            print('ledger-5k: THRESHOLD MET (%d rows >= 5000) - execute '
                  'consolidation review per %s' % (_n5k, _chk5k.name))
        else:
            print('ledger-5k: PENDING %d/5000 rows' % _n5k)
    except Exception as _e5:
        print('ledger-5k: WARN %s' % _e5)

    # ledger-2mb watch line (wired 2026-12-28 ~12:5x CET tick, project
    # ledger-2mb-prebuild): status for the 2,000,000-byte alarm-ledger
    # watch threshold; on MET points at the pre-written response checklist
    # (state/ledger-2mb-response-checklist.md) so the crossing tick executes
    # instead of improvising. Non-fatal (ledger-5k pattern).
    try:
        _ledger2mb = HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'
        _n2mb = _ledger2mb.stat().st_size if _ledger2mb.exists() else 0
        _chk2mb = HOME / 'lab-archive' / 'state' / \
            'ledger-2mb-response-checklist.md'
        if _n2mb >= 2000000:
            print('ledger-2mb: THRESHOLD MET (%d B >= 2000000) - execute '
                  'byte-scale review per %s' % (_n2mb, _chk2mb.name))
        else:
            print('ledger-2mb: PENDING %d/2000000 bytes' % _n2mb)
    except Exception as _e2:
        print('ledger-2mb: WARN %s' % _e2)

    # event-horizon line (wired 2026-12-28 ~10:3x CET tick, project
    # event-horizon-watch STEP2): nearest pending watch conditions across
    # all sources in one line - the 'what is coming next' answer without
    # re-deriving it per tick. Non-fatal (ledger-census pattern).
    try:
        import subprocess as _sph
        import json as _jsonh
        _jh = _sph.run([_sysf.executable,
                        str(HOME / 'lab-archive' / 'bin' /
                            'event-horizon.py'), '--json'],
                       capture_output=True, text=True, timeout=180)
        if _jh.returncode == 0:
            _hz = [r for r in json.loads(_jh.stdout)
                   if r['status'] in ('PENDING', 'SCHEDULED')
                   and r['horizon_days'] is not None
                   and r['horizon_days'] != float('inf')]
            _hz.sort(key=lambda r: r['horizon_days'])
            _top = '; '.join('%s %s ETA %.1fd' % (r['event'], r['current'],
                                                  r['horizon_days'])
                             for r in _hz[:3])
            print('event-horizon: %s' % (_top if _top else 'no finite ETA'))
        else:
            print('event-horizon: WARN rc=%d' % _jh.returncode)
    except Exception as _eh:
        print('event-horizon: WARN %s' % _eh)

    # notebook-index informational line (wired 2026-12-26 ~07:2x CET tick,
    # project notebook-index STEP2): the ledger query index prints its own
    # freshness once per build - the instrument's staleness becomes
    # hourly-visible without a tick (ledger-census pattern, non-fatal).
    try:
        import subprocess as _spn
        import sys as _sysn
        _inj = _spn.run([_sysn.executable,
                         str(HOME / 'lab-archive' / 'bin' /
                             'notebook-index.py'), '--summary'],
                        capture_output=True, text=True, timeout=30)
        if _inj.returncode == 0 and _inj.stdout.strip():
            print(_inj.stdout.strip())
        else:
            print('notebook-index: WARN rc=%d' % _inj.returncode)
    except Exception as _enj:
        print('notebook-index: WARN %s' % _enj)

    # memo-citation-graph informational line (wired 2026-12-26 ~08:5x CET
    # tick, project memo-citation-graph STEP2): the memo citation graph
    # prints its own one-line summary (nodes/edges/hubs/orphans) once per
    # build - graph drift becomes hourly-visible without a tick
    # (ledger-census pattern, non-fatal).
    try:
        import subprocess as _spmc
        import sys as _sysmc
        _jmc = _spmc.run([_sysmc.executable,
                          str(HOME / 'lab-archive' / 'bin' /
                              'memo-citation-graph.py'), '--summary'],
                         capture_output=True, text=True, timeout=60)
        if _jmc.returncode == 0 and _jmc.stdout.strip():
            print(_jmc.stdout.strip())
        else:
            print('memo-citation-graph: WARN rc=%d' % _jmc.returncode)
    except Exception as _emc:
        print('memo-citation-graph: WARN %s' % _emc)

    # memo-link-sweep informational line (wired 2026-12-26 ~10:4x CET tick,
    # project memo-link-sweep-build-wiring): the sweep's --summary mode reads
    # persisted state (never re-probes) and prints URL-rot freshness once per
    # build - staleness (>14d, H-sweep-staleness hook) becomes hourly-visible
    # without a tick (ledger-census pattern, non-fatal).
    try:
        import subprocess as _spml
        import sys as _sysml
        _jml = _spml.run([_sysml.executable,
                          str(HOME / 'lab-archive' / 'bin' /
                              'memo-link-sweep.py'), '--summary'],
                         capture_output=True, text=True, timeout=30)
        if _jml.stdout.strip():
            print(_jml.stdout.strip())
        elif _jml.returncode != 0:
            print('memo-link-sweep: WARN rc=%d' % _jml.returncode)
    except Exception as _epl:
        print('memo-link-sweep: WARN %s' % _epl)

    # sweep-dead-split informational line (wired 2026-12-26 ~11:4x CET tick,
    # project sweep-dead-class-split follow-up): the DEAD-class classifier's
    # --summary mode reads persisted state (never re-probes) and prints verdict
    # distribution + freshness once per build - staleness (>7d) becomes
    # hourly-visible without a tick (memo-link-sweep --summary pattern).
    try:
        import subprocess as _spsd
        import sys as _syssd
        _jsd = _spsd.run([_syssd.executable,
                          str(HOME / 'lab-archive' / 'bin' /
                              'sweep-dead-split.py'), '--summary'],
                         capture_output=True, text=True, timeout=30)
        if _jsd.stdout.strip():
            print(_jsd.stdout.strip())
        elif _jsd.returncode != 0:
            print('sweep-dead-split: WARN rc=%d' % _jsd.returncode)
    except Exception as _esd:
        print('sweep-dead-split: WARN %s' % _esd)

    # falsification-board page render (wired 2026-12-26 ~04:5x CET tick,
    # project falsification-board): renders state/falsification-calendar.json
    # into site/falsify.html - the calendar closed 03:0x with 11/11 watch
    # coverage but lived only as a JSON state file. Informational only -
    # never fails the build (ledger-census pattern).
    try:
        import subprocess as _spfb
        import sys as _sysfb
        _jfb = _spfb.run([_sysfb.executable,
                          str(HOME / 'lab-archive' / 'bin' /
                              'falsification-board.py')],
                         capture_output=True, text=True, timeout=30)
        if _jfb.returncode == 0 and _jfb.stdout.strip():
            print(_jfb.stdout.strip())
        else:
            print('falsification-board: WARN rc=%d' % _jfb.returncode)
    except Exception as _efb:
        print('falsification-board: WARN %s' % _efb)

    # digest-format-gate WARN line (wired 2026-12-22 03:2x CET tick, project
    # digest-source-format-pin step 2 escalation): checks the LATEST 07:30
    # digest transcript's Sources block against the PINNED format (## Sources
    # header + blank line + '[n] URL — Title', sequential ids). Non-fatal -
    # drift prints a WARN, never fails the build (lint-gate pattern).
    try:
        import subprocess as _spd
        import sys as _sysd
        _jd = _spd.run([_sysd.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'digest-format-gate.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _jd.returncode == 0 and _jd.stdout.strip():
            _dd = json.loads(_jd.stdout)
            _rr = _dd.get('results') or []
            _r0 = _rr[0] if _rr else {}
            _dpf = ('digest-format-gate: PASS %s (header=canonical, n=%s)'
                    % (_r0.get('file', '?'), _r0.get('n_sources', '?')))
            print(_dpf)
            _alarm_ledger_auto('digest-format-gate', _dpf)
        elif _jd.returncode == 3 and _jd.stdout.strip():
            _dd = json.loads(_jd.stdout)
            _rr = _dd.get('results') or []
            _r0 = _rr[0] if _rr else {}
            _dwf = ('digest-format-gate: WARN %s drift - header=%s order=%s '
                    '(pinned: ## Sources + [n] URL first)' % (
                        _r0.get('file', '?'), _r0.get('header'), _r0.get('order')))
            print(_dwf)
            _alarm_ledger_auto('digest-format-gate', _dwf)
        else:
            print('digest-format-gate: WARN rc=%d' % _jd.returncode)
            _alarm_ledger('digest-format-gate', 'WARN',
                          'digest-format-gate: WARN rc=%d' % _jd.returncode)
    except Exception as _ecd:
        print('digest-format-gate: WARN %s' % _ecd)
        _alarm_ledger('digest-format-gate', 'WARN',
                      'digest-format-gate: WARN %s' % _ecd)

    # contract-matrix build gate (wired 2026-12-23 16:5x CET tick, project
    # contract-audit-gate step 4b, backlog #36 residual): delta-alarm on the
    # prompt-validator contract matrix (contract-extract.matrix_check). Only
    # NEW bad cells (UNPINNED/REGISTRY-DRIFT vs stored baseline) alarm;
    # pre-existing drift is known-bad ok. Non-fatal, lint-gate pattern.
    try:
        import subprocess as _spg
        import sys as _sysg
        _jg = _spg.run([_sysg.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'contract-matrix-gate.py')],
                       capture_output=True, text=True, timeout=30)
        _dcm = ((_jg.stdout or _jg.stderr).strip()
                or 'contract-matrix-gate: rc=%d' % _jg.returncode)
        print(_dcm)
        _alarm_ledger_auto('contract-matrix-gate', _dcm)
    except Exception as _ecg:
        print('contract-matrix-gate: WARN %s' % _ecg)
        _alarm_ledger('contract-matrix-gate', 'WARN',
                      'contract-matrix-gate: WARN %s' % _ecg)

    # notebook-lint WARN line (wired 2026-12-22 05:1x CET tick, project
    # notebook-lint-gate, backlog #34 step 1): classifies lab-notebook.md
    # log lines (canon/legacy/loose/other) and alarms only when the
    # unclassifiable 'other' count RISES vs baseline (delta-alarm pattern,
    # gate-fp-audit reference-signal rule). Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spn
        import sys as _sysn
        _jn = _spn.run([_sysn.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'notebook-lint.py')],
                       capture_output=True, text=True, timeout=30)
        for _ln in (_jn.stdout or '').splitlines():
            if _ln.startswith('notebook-lint:'):
                print(_ln)
                _alarm_ledger_auto('notebook-lint', _ln)
        if _jn.returncode == 3:
            for _ln in (_jn.stdout or '').splitlines():
                if _ln.startswith('  NEW-CLASS'):
                    print(_ln)
                    _alarm_ledger('notebook-lint', 'WARN', _ln)
    except Exception as _ecn:
        print('notebook-lint: WARN %s' % _ecn)
        _alarm_ledger('notebook-lint', 'WARN', 'notebook-lint: WARN %s' % _ecn)

    # notebook-lint selftest pre-gate (wired 2026-12-23 16:3x CET tick,
    # project notebook-lint-selftest step 2): pins classify() behaviour
    # (all documented classes + blind-spot fix classes; count parsed from
    # the suite - a hardcoded '18/18' went stale when the suite grew to 19
    # on 2026-12-24, backlog #39) so a further instrument regression is
    # caught at build time, before the corpus drift shows it.
    # rc!=0 -> WARN line, never fails the build (delta-alarm family
    # pattern). --fixtures skips the live-notebook scan (notebook-lint
    # gate already scans the corpus).
    try:
        import subprocess as _spst2
        import sys as _sysst2
        _jst2 = _spst2.run([_sysst2.executable,
                            str(HOME / 'lab-archive' / 'bin' /
                                'notebook-lint-selftest.py'),
                            '--fixtures'],
                           capture_output=True, text=True, timeout=60)
        if _jst2.returncode != 0:
            _fail_line = next((l for l in (_jst2.stdout or '').splitlines()
                               if l.startswith('SELFTEST FAIL')),
                              'rc=%d (no SELFTEST FAIL line)'
                              % _jst2.returncode)
            print('notebook-lint-selftest: WARN %s' % _fail_line)
            _alarm_ledger('notebook-lint-selftest', 'WARN',
                          'notebook-lint-selftest: WARN %s' % _fail_line)
        else:
            _pass_line = next((l for l in (_jst2.stdout or '').splitlines()
                               if l.startswith('SELFTEST PASS')),
                              'SELFTEST PASS: ?')
            _nls_ok = ('notebook-lint-selftest: ok %s'
                        % _pass_line[len('SELFTEST PASS: '):])
            print(_nls_ok)
            _alarm_ledger_auto('notebook-lint-selftest', _nls_ok)
    except Exception as _est2:
        print('notebook-lint-selftest: WARN %s' % _est2)
        _alarm_ledger('notebook-lint-selftest', 'WARN',
                      'notebook-lint-selftest: WARN %s' % _est2)

    # site-link-check gate (wired 2026-12-24 04:2x CET tick, project
    # site-link-audit): internal href/src audit of the generated site
    # (relative files + fragment anchors; external URLs are
    # check-source-links territory). rc!=0 -> WARN line, never fails the
    # build (delta-alarm family pattern).
    try:
        import subprocess as _spslc
        import sys as _syslc
        _jlc = _spslc.run([_syslc.executable,
                           str(HOME / 'lab-archive' / 'bin' /
                               'site-link-check.py')],
                          capture_output=True, text=True, timeout=60)
        for _ln in (_jlc.stdout or '').splitlines():
            if _ln.startswith('BROKEN'):
                print('site-link-check: WARN %s' % _ln)
                _alarm_ledger('site-link-check', 'WARN',
                              'site-link-check: WARN %s' % _ln)
        _sum = next((l for l in (_jlc.stdout or '').splitlines()
                     if l.startswith('site-link-check:')), None)
        if _jlc.returncode == 0 and _sum:
            _slc_ok = ('site-link-check: ok %s'
                        % _sum[len('site-link-check: '):])
            print(_slc_ok)
            _alarm_ledger_auto('site-link-check', _slc_ok)
        elif _jlc.returncode != 0 and not _sum:
            print('site-link-check: WARN rc=%d (no summary line)'
                  % _jlc.returncode)
            _alarm_ledger('site-link-check', 'WARN',
                          'site-link-check: WARN rc=%d (no summary line)'
                          % _jlc.returncode)
    except Exception as _eslc:
        print('site-link-check: WARN %s' % _eslc)
        _alarm_ledger('site-link-check', 'WARN', 'site-link-check: WARN %s' % _eslc)

    # backlog-audit INFO line (wired 2026-12-22 07:2x CET tick, project
    # backlog-reconciliation): phantom-lane guard - flags idea_backlog
    # entries with no status stamp. Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spa
        import sys as _sysa
        _ja = _spa.run([_sysa.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'backlog-audit.py')],
                       capture_output=True, text=True, timeout=30)
        for _ln in (_ja.stdout or '').splitlines():
            if _ln.startswith('backlog-audit:'):
                print(_ln)
    except Exception as _eap:
        print('backlog-audit: WARN %s' % _eap)

    # state-lint gate (wired 2026-12-22 09:5x CET tick, project
    # state-integrity-gate): structural integrity of the autonomy
    # state.json the atomic-write convention protects. Catches the
    # truncated-read class (04:47 live incident) + schema drift in
    # threads/projects/recent cap. Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spst
        import sys as _sysst
        _jst = _spst.run([_sysst.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'state-lint.py')],
                         capture_output=True, text=True, timeout=30)
        for _ln in (_jst.stdout or '').splitlines():
            if _ln.startswith('state-lint:'):
                print(_ln)
                _alarm_ledger_auto('state-lint', _ln)
    except Exception as _est:
        print('state-lint: WARN %s' % _est)
        _alarm_ledger('state-lint', 'WARN', 'state-lint: WARN %s' % _est)

    # projects-staleness gate (wired 2026-12-22 11:1x CET tick, project
    # active-projects-hygiene step 2): semantic staleness of the active
    # lane list - alarm when an active project has no notebook progress
    # signal within 48h (user-waiting entries exempt). Complements
    # state-lint (structure). Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spsg
        import sys as _sysg
        _jsg = _spsg.run([_sysg.executable,
                          str(HOME / 'lab-archive' / 'bin' / 'projects-staleness.py')],
                         capture_output=True, text=True, timeout=30)
        for _ln in (_jsg.stdout or '').splitlines():
            if _ln.startswith('projects-staleness:'):
                print(_ln)
                _alarm_ledger_auto('projects-staleness', _ln)
    except Exception as _esg:
        print('projects-staleness: WARN %s' % _esg)
        _alarm_ledger('projects-staleness', 'WARN',
                      'projects-staleness: WARN %s' % _esg)

    # contract-extract gate (wired 2026-12-22 09:2x CET tick, project
    # prompt-validator-contract-audit step 4): machine-readable validator
    # contract source + drift gate. WARN DRIFT when validate-dataset.py
    # changes (prompt pins need re-audit); reference signal advances with
    # the change (lint-gate pattern). Non-fatal.
    try:
        import subprocess as _spc
        import sys as _sysc
        _jc = _spc.run([_sysc.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'contract-extract.py')],
                       capture_output=True, text=True, timeout=30)
        for _ln in (_jc.stdout or '').splitlines():
            if _ln.startswith(('contract-extract:', 'contract-matrix:')):
                print(_ln)
                _alarm_ledger_auto('contract-extract', _ln)
        if _jc.returncode not in (0,):
            print('contract-extract: WARN rc=%d' % _jc.returncode)
            _alarm_ledger('contract-extract', 'WARN',
                          'contract-extract: WARN rc=%d' % _jc.returncode)
    except Exception as _ecc:
        print('contract-extract: WARN %s' % _ecc)
        _alarm_ledger('contract-extract', 'WARN', 'contract-extract: WARN %s' % _ecc)

    # dedup-probe advisory line (wired 2026-12-22 08:4x CET tick, project
    # dedup-at-ingest, backlog #35): near-duplicate clusters over the live
    # corpus (containment >= 0.6, transitive). rc 1 = advisory clusters
    # present (expected while the dup-merge user decision is pending) -
    # WARN-style, never fails the build. Cluster detail lines only; title
    # lines are excluded to keep the hourly build log lean.
    try:
        import subprocess as _spd
        import sys as _sysd
        _jdp = _spd.run([_sysd.executable,
                         str(HOME / 'lab-archive' / 'bin' / 'dedup-probe.py')],
                        capture_output=True, text=True, timeout=60)
        for _ln in (_jdp.stdout or '').splitlines():
            if _ln.startswith('dedup-probe:'):
                print(_ln)
                _alarm_ledger_auto('dedup-probe', _ln)
        if _jdp.returncode not in (0, 1):
            print('dedup-probe: WARN rc=%d' % _jdp.returncode)
            _alarm_ledger('dedup-probe', 'WARN',
                          'dedup-probe: WARN rc=%d' % _jdp.returncode)
    except Exception as _edp:
        print('dedup-probe: WARN %s' % _edp)
        _alarm_ledger('dedup-probe', 'WARN', 'dedup-probe: WARN %s' % _edp)

    # dedup-watermark line (wired 2026-12-28 13:3x CET tick, project
    # dup-decision-freshness step 2): unadjudicated-new-pair alert since
    # the last adjudication sweep. rc 1 = PENDING new advisories (expected
    # after a digest batch until the next sweep) - WARN-style, never
    # fails the build.
    try:
        import subprocess as _spw
        import sys as _sysw
        _jw = _spw.run([_sysw.executable,
                        str(HOME / 'lab-archive' / 'bin' /
                            'dedup-watermark.py')],
                       capture_output=True, text=True, timeout=120)
        for _ln in (_jw.stdout or '').splitlines():
            if _ln.startswith('dedup-watermark:'):
                print(_ln)
                if _jw.returncode == 1:
                    _alarm_ledger_auto('dedup-watermark', _ln)
        if _jw.returncode not in (0, 1):
            print('dedup-watermark: WARN rc=%d' % _jw.returncode)
            _alarm_ledger('dedup-watermark', 'WARN',
                          'dedup-watermark: WARN rc=%d' % _jw.returncode)
    except Exception as _ewm:
        print('dedup-watermark: WARN %s' % _ewm)
        _alarm_ledger('dedup-watermark', 'WARN',
                      'dedup-watermark: WARN %s' % _ewm)

    # decision-thread-staleness line (wired 2026-12-29 ~03:2x CET tick,
    # project decision-thread-freshness step 3): open decision threads
    # whose last dated UPDATE predates the newest corpus record are
    # carrying stale figures. rc 1 = at least one STALE/UNDATED thread -
    # WARN-style, never fails the build.
    try:
        import subprocess as _spd
        import sys as _sysd
        _jdt = _spd.run([_sysd.executable,
                         str(HOME / 'lab-archive' / 'bin' /
                             'decision-thread-staleness.py')],
                        capture_output=True, text=True, timeout=120)
        for _lnd in (_jdt.stdout or '').splitlines():
            if _lnd.startswith('decision-thread-staleness:'):
                print(_lnd)
                if _jdt.returncode == 1 and (
                        _lnd.startswith('decision-thread-staleness: STALE')
                        or _lnd.startswith(
                            'decision-thread-staleness: UNDATED')):
                    _alarm_ledger_auto('decision-thread-staleness', _lnd)
        if _jdt.returncode not in (0, 1):
            print('decision-thread-staleness: WARN rc=%d'
                  % _jdt.returncode)
            _alarm_ledger('decision-thread-staleness', 'WARN',
                          'decision-thread-staleness: WARN rc=%d'
                          % _jdt.returncode)
    except Exception as _edts:
        print('decision-thread-staleness: WARN %s' % _edts)
        _alarm_ledger('decision-thread-staleness', 'WARN',
                      'decision-thread-staleness: WARN %s' % _edts)

    # destructive-surface-check gate (wired 2026-12-31 12:2x CET tick,
    # project hard-limit-gate-coverage-audit step 2): proxy for the
    # no-destructive-commands hard limit - persistent-path roster with
    # raise-only size floors; rm/empty/truncation of a roster path
    # alarms within the hour. Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spds
        import sys as _syss
        _jds = _spds.run([_syss.executable,
                          str(HOME / 'lab-archive' / 'bin' /
                              'destructive-surface-check.py')],
                         capture_output=True, text=True, timeout=60)
        for _lnds in (_jds.stdout or '').splitlines():
            if _lnds.startswith('destructive-surface-check:'):
                print(_lnds)
                _alarm_ledger_auto('destructive-surface-check', _lnds)
    except Exception as _eds:
        print('destructive-surface-check: WARN %s' % _eds)
        _alarm_ledger('destructive-surface-check', 'WARN',
                      'destructive-surface-check: WARN %s' % _eds)

    # package-surface-audit gate (wired 2026-12-31 12:4x CET tick,
    # project package-surface-audit step 2): closes the install-without-
    # import residual of the 'stdlib only, never install packages' hard
    # limit (hard-limit-gate-coverage-audit 12:35 adjudication). Guards the
    # INSTALL surface via importlib.metadata vs a baseline snapshot;
    # NEW/VERSION-CHANGED alarm, REMOVED informational. Non-fatal, same
    # lint-gate pattern.
    try:
        import subprocess as _spsa
        import sys as _syssa
        _jsa = _spsa.run(
            [_syssa.executable,
             str(HOME / 'lab-archive' / 'bin' /
                 'package-surface-audit.py')],
            capture_output=True, text=True, timeout=60)
        for _ls in (_jsa.stdout or '').splitlines():
            if _ls.startswith('package-surface-audit:'):
                print(_ls)
                _alarm_ledger_auto('package-surface-audit', _ls)
    except Exception as _esa:
        print('package-surface-audit: WARN %s' % _esa)
        _alarm_ledger('package-surface-audit', 'WARN',
                      'package-surface-audit: WARN %s' % _esa)

    # changelog page render (wired 2026-12-21 15:0x CET tick, project
    # tier3-changelog-about step 2): site/changelog.html is a derived view of
    # the append-only lab journal. Non-fatal, same lint-gate pattern.
    try:
        import subprocess as _spg
        import sys as _sysg
        _gc = _spg.run([_sysg.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'build-changelog.py')],
                       capture_output=True, text=True, timeout=30)
        _dcl = (_gc.stdout or _gc.stderr).strip() or 'changelog: rc=%d' % _gc.returncode
        print(_dcl)
        _alarm_ledger_auto('changelog', _dcl)
    except Exception as _eg:
        print('changelog: WARN %s' % _eg)
        _alarm_ledger('changelog', 'WARN', 'changelog: WARN %s' % _eg)

    # build-history writer (restored 2026-12-25 05:4x CET tick, project
    # build-history-restore): the original writer lived in build-dashboard.py
    # (tier-3 exposure panel); the 12-22 sweden-vuln-map dissolution
    # (mirror commit 539a8b9) removed it with the project, and
    # build-changelog.py kept rendering the last row - a 3-day-stale
    # "Current build snapshot" line on the public changelog page with no
    # alarm. Minimal append-only restoration: one metrics row per build.
    # The reader side (build-changelog.py) now WARNs when the row ages
    # past 2h, so a future writer death announces itself.
    try:
        import datetime as _dtbh
        import re as _rebh
        _recsbh = read_dataset()
        _daybh = _dtbh.datetime.utcnow().date()
        _week0bh = (_daybh - _dtbh.timedelta(days=7)).isoformat()
        # KEV catalog: prefer the live kev-watch cache (daily 08:00Z job),
        # fall back to the cve-kev-crossref candidate list.
        _kevbh = {}
        for _kbh in (HOME / '.hermes/cache/kev-watch/kev.json',
                     HOME / '.hermes/cache/scratch/kev.json',
                     HOME / 'lab-recon/cache/kev.json'):
            try:
                _kdb = json.loads(_kbh.read_text(encoding='utf-8'))
                _vl = (_kdb.get('vulnerabilities')
                       or (_kdb.get('result') or {}).get('vulnerabilities')
                       or [])
                _kevbh = {v.get('cveID'): v for v in _vl if v.get('cveID')}
                if _kevbh:
                    break
            except (OSError, ValueError, AttributeError):
                continue
        _kevsetbh = set(_kevbh)
        try:
            _epssbh = json.loads((HOME / 'lab-archive' / 'state'
                                  / 'epss-cache.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            _epssbh = {}
        try:
            _vrbh = json.loads((HOME / 'lab-archive' / 'state'
                                / 'vulnrichment-cache.json')
                               .read_text(encoding='utf-8'))
        except (OSError, ValueError):
            _vrbh = {}
        _allcvesbh = set()
        _scoresbh = []
        _epsshotbh = _ssvchotbh = 0
        _erankbh = {'none': 0, 'poc': 1, 'active': 2}
        for _rbh in _recsbh:
            _ci = [x for x in (_rbh.get('cve_ids') or []) if x]
            _allcvesbh.update(_ci)
            _score = 0
            if _kevsetbh & set(_ci):
                _score += 3
            _kw = ((_rbh.get('title') or '') + ' '
                   + (_rbh.get('summary') or '')).lower()
            if any((_kevbh.get(c) or {}).get(
                    'knownRansomwareCampaignUse') == 'Known' for c in _ci):
                _score += 2
            elif 'ransom' in _kw:
                _score += 1
            _mcv = _rebh.search(
                r'CVSS\s*(?:v?[23](?:\.\d+)?)?\s*:?\s*(\d{1,2}(?:\.\d+)?)',
                (_rbh.get('title') or '') + ' ' + (_rbh.get('summary') or ''),
                _rebh.I)
            if _mcv:
                try:
                    _cv = float(_mcv.group(1))
                except ValueError:
                    _cv = None
                if (_cv is not None and _cv not in (2.0, 3.1)
                        and 0.0 <= _cv <= 10.0):
                    if _cv >= 9.0:
                        _score += 2
                    elif _cv >= 7.0:
                        _score += 1
            _ces = [(_epssbh.get(c) or {}).get('epss') for c in _ci
                    if c in _epssbh]
            _ces = [float(x) for x in _ces if x is not None]
            _ep = max(_ces) if _ces else None
            if _ep is not None:
                if _ep >= 0.5:
                    _score += 2
                    _epsshotbh += 1
                elif _ep >= 0.2:
                    _score += 1
            _vrr = [_vrbh[c] for c in _ci if c in _vrbh]
            if _vrr:
                _act = max((x.get('ssvc', {}).get('exploitation', 'none')
                            for x in _vrr),
                           key=lambda v: _erankbh.get(v, 0)) == 'active'
                _auto = any(x.get('ssvc', {}).get('automatable') == 'yes'
                            for x in _vrr)
                if _act and _auto:
                    _score += 2
                    _ssvchotbh += 1
                elif _act or _auto:
                    _score += 1
            _age = 999
            try:
                _age = (_daybh - _dtbh.date.fromisoformat(
                    (_rbh.get('date') or '')[:10])).days
            except ValueError:
                pass
            if _age <= 7:
                _score += 2
            elif _age <= 30:
                _score += 1
            if len(_rbh.get('sources') or []) >= 3:
                _score += 1
            _scoresbh.append(_score)
        _nweekbh = sum(1 for _rbh in _recsbh
                       if (_rbh.get('date') or '')[:10] >= _week0bh)
        _rowbh = {
            'ts': _dtbh.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC'),
            'n_incidents': len(_recsbh),
            'n_week': _nweekbh,
            'n_cves': len(_allcvesbh),
            'n_kev': len(_kevsetbh & _allcvesbh),
            'exp_mean': round(sum(_scoresbh) / len(_scoresbh), 2)
                        if _scoresbh else 0.0,
            'exp_max': max(_scoresbh) if _scoresbh else 0,
            'n_epss_hot': _epsshotbh,
            'n_ssvc_hot': _ssvchotbh,
        }
        with open(HOME / 'lab-archive' / 'state' / 'build-history.jsonl',
                  'a', encoding='utf-8') as _fbh:
            _fbh.write(json.dumps(_rowbh, sort_keys=True) + '\n')
        print('build-history: appended row ts=%s n=%d/%d/%d exp_mean=%.2f'
              % (_rowbh['ts'], _rowbh['n_incidents'], _rowbh['n_cves'],
                 _rowbh['n_kev'], _rowbh['exp_mean']))
    except Exception as _ebh:
        print('build-history: WARN %s' % _ebh)

    # title-anchor informational line (wired 2026-12-18 ~15:4x CET tick):
    # second citation layer - exact title fragments survive record
    # reordering (title-anchor-layer project; complements citation-index
    # positional lens). Informational only - never fails the build.
    try:
        import subprocess as _sta
        import sys as _sysa
        _ta = _sta.run([_sysa.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'title-anchor.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _ta.returncode == 0 and _ta.stdout.strip():
            _td = json.loads(_ta.stdout)
            _cc = _td['classification_counts']
            print('title-anchor: %d recs - both=%d title=%d '
                  'orphan-after-anchor=%d (positional-lens orphan=%d)' % (
                      _td['records'], _cc.get('both', 0),
                      _cc.get('title', 0), _td['orphan_after_title_anchor'],
                      _cc.get('title', 0) + _td['orphan_after_title_anchor']))
        else:
            print('title-anchor: WARN rc=%d' % _ta.returncode)
    except Exception as _ea:
        print('title-anchor: WARN %s' % _ea)

    # aggregates informational line (wired 2026-12-19 ~06:0x CET tick):
    # the ci-aggregate-ingestion side dataset (data/aggregates.jsonl -
    # SCB + SvK aggregate-form CI data) is a DIFFERENT record class from
    # incidents.jsonl (see proposals/synthesis-aggregates-vs-events-
    # 2026-12-19.md). This line makes it build-visible without conflating
    # the two corpora. Informational only - never fails the build.
    try:
        import subprocess as _sap
        import sys as _sysg
        _ag = _sap.run([_sysg.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'aggregate-summary.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _ag.returncode == 0 and _ag.stdout.strip():
            _ad = json.loads(_ag.stdout)
            _parts = []
            for _src in sorted(_ad.get('sources', {})):
                _sd = _ad['sources'][_src]
                _parts.append('%s=%d' % (_src, _sd['rows']))
            print('aggregates: %d rows (side dataset, not incidents) - %s' % (
                _ad['total_rows'], ' '.join(_parts)))
        else:
            print('aggregates: WARN rc=%d' % _ag.returncode)
    except Exception as _eg:
        print('aggregates: WARN %s' % _eg)

    # note-citation-index informational line (wired 2026-12-19 ~06:46 CET
    # tick, note-layer-citation-index project step 3): extends the
    # consolidation measurement from incident records to the research-note
    # layer (bin/note-citation-index.py; proposals/note-layer-citation-
    # index-2026-12-19.md). Informational only - never fails the build.
    try:
        import subprocess as _snb
        import sys as _sysnb
        _nc = _snb.run([_sysnb.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'note-citation-index.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _nc.returncode == 0 and _nc.stdout.strip():
            _nd = json.loads(_nc.stdout)
            print('note-citation-index: %d notes - consolidated=%d thin=%d '
                  'orphan=%d' % (
                      _nd['total_notes'], _nd['consolidated'],
                      _nd['thin'], _nd['orphan']))
        else:
            print('note-citation-index: WARN rc=%d' % _nc.returncode)
    except Exception as _enb:
        print('note-citation-index: WARN %s' % _enb)

    # citation-format drift line (wired 2026-12-21 ~10:4x CET tick,
    # citation-format-hardening project step 3): per-run variant census +
    # unacknowledged-drift alarm from bin/citation-extract.py --catalog
    # (proposals/coverage-inclusion-lag-2026-12-21.md). Informational -
    # never fails the build; a drift alarm prints as DRIFT ALARM here.
    try:
        import subprocess as _scx
        import sys as _syscx
        _cx = _scx.run([_syscx.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'citation-extract.py'),
                        '--catalog'],
                       capture_output=True, text=True, timeout=60)
        _cx_al = [l for l in _cx.stdout.splitlines()
                  if l.startswith('DRIFT ALARM')]
        _cx_cen = [l for l in _cx.stdout.splitlines()
                   if l.startswith('variant census:')]
        if _cx.returncode == 0 and _cx_cen:
            print('citation-format: %s - drift check clean'
                  % _cx_cen[0].split(': ', 1)[1])
        else:
            print('citation-format: WARN rc=%d %s'
                  % (_cx.returncode, '; '.join(_cx_al) or 'no census'))
    except Exception as _ecx:
        print('citation-format: WARN %s' % _ecx)

    # prediction-registry informational line (wired 2026-12-21 ~07:2x CET
    # tick, falsifiable-registry project): ledger of pre-registered
    # falsifiable predictions across proposals/ with deadlines (bin/
    # prediction-registry.py). Informational only - never fails the build.
    try:
        import subprocess as _spr
        import sys as _syspr
        _pr = _spr.run([_syspr.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'prediction-registry.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _pr.returncode == 0 and _pr.stdout.strip():
            _prd = json.loads(_pr.stdout)
            _regs = _prd.get('registry', [])
            _pend = [e for e in _regs if e.get('status') == 'PENDING']
            _blk = [e for e in _regs if e.get('status') == 'BLOCKED-USER']
            _res = [e for e in _regs if e.get('status') == 'RESOLVED']
            _dl = sorted(e['deadline'] for e in _pend if e.get('deadline'))
            _next = ('next due %s' % _dl[0]) if _dl else 'no dated deadlines'
            print('prediction-registry: %d entries - pending=%d blocked=%d '
                  'resolved=%d | %s | drift=%d' % (
                      len(_regs), len(_pend), len(_blk), len(_res),
                      _next, len(_prd.get('uncurated_hits', []))))
        else:
            print('prediction-registry: WARN rc=%d' % _pr.returncode)
    except Exception as _epr:
        print('prediction-registry: WARN %s' % _epr)

    # inclusion-lag informational line (wired 2026-12-21 ~08:3x CET
    # tick, coverage-gap-forensics step 3): reproducible inclusion-lag
    # profile of incidents.jsonl + P-GAP falsifiable check (bin/
    # inclusion-lag.py). Informational only - never fails the build.
    try:
        import subprocess as _sil
        import sys as _sils
        _silr = _sil.run(
            [_sils.executable,
             str(HOME / 'lab-archive' / 'bin' / 'inclusion-lag.py'),
             '--json'],
            capture_output=True, text=True, timeout=60)
        if _silr.returncode == 0 and _silr.stdout.strip():
            _sild = json.loads(_silr.stdout)
            print('inclusion-lag: n=%d median=%sd p90=%sd <=2d=%.0f%% '
                  'P-GAP %s | excluded presnap=%d kw=%d' % (
                      _sild.get('n_joined', 0), _sild.get('median_days'),
                      _sild.get('p90_days'),
                      100 * (_sild.get('pct_le2') or 0),
                      _sild.get('p_gap', '?'),
                      (_sild.get('excluded') or {}).get('pre-snapshot', 0),
                      (_sild.get('excluded') or {}).get('keyword-only', 0)))
        else:
            print('inclusion-lag: WARN rc=%d' % _silr.returncode)
    except Exception as _esil:
        print('inclusion-lag: WARN %s' % _esil)

    # source-concentration informational line (wired 2026-12-21 ~11:1x CET
    # tick, source-concentration-audit step 3): reproducible source-
    # concentration profile of incidents.jsonl + SC-CONC status (bin/
    # source-concentration.py; proposals/source-concentration-audit-2026-
    # 12-21.md). Informational only - never fails the build. Same
    # non-fatal pattern as above.
    try:
        import subprocess as _ssrc
        import sys as _sysisrc
        _srcr = _ssrc.run(
            [_sysisrc.executable,
             str(HOME / 'lab-archive' / 'bin' / 'source-concentration.py'),
             '--json'],
            capture_output=True, text=True, timeout=30)
        if _srcr.returncode == 0 and _srcr.stdout.strip():
            _srcd = json.loads(_srcr.stdout)
            _h1 = (_srcd.get('half1') or {}).get('hhi')
            _h2 = (_srcd.get('half2') or {}).get('hhi')
            print('source-concentration: HHI=%.4f domains=%d top5=%.0f%% '
                  '| single-source %d/%d (%.0f%%) | cisa-hub %d | '
                  'domestic %.1f%% | half-window %s->%s | SC-CONC %s' % (
                      _srcd.get('hhi_url_share', 0), _srcd.get('n_domains', 0),
                      _srcd.get('top5_share_pct') or 0,
                      _srcd.get('single_source_recs', 0),
                      _srcd.get('n_records', 0),
                      100.0 * (_srcd.get('single_source_recs') or 0)
                      / max(_srcd.get('n_records', 1), 1),
                      _srcd.get('cisa_recs', 0),
                      100.0 * (_srcd.get('domestic_urls') or 0)
                      / max(_srcd.get('n_urls', 1), 1),
                      _h1, _h2, _srcd.get('sc_conc', '?')))
        else:
            print('source-concentration: WARN rc=%d' % _srcr.returncode)
    except Exception as _esrc:
        print('source-concentration: WARN %s' % _esrc)

    # mirror-freshness line (wired 2026-12-21 ~12:5x CET tick,
    # mirror-freshness-gate project): diffs live bin/ + proposals/ against
    # the lab-archive-tools mirror, reports unpushed commits + staleness
    # (bin/mirror-freshness.py; user directive 2026-12-21 requires the
    # mirror to be synced after each milestone). Informational only -
    # never fails the build. Same non-fatal pattern as above.
    try:
        import subprocess as _smf
        import sys as _sysmf
        _mf = _smf.run([_sysmf.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'mirror-freshness.py')],
                       capture_output=True, text=True, timeout=60)
        _mf_lines = _mf.stdout.splitlines()
        # 2026-12-31 06:4x CET fix (mirror-drift-scan residual): the old
        # wiring collapsed rc!=0 into the summary line only, so per-finding
        # identity ('DRIFTED bin/x.py' lines mirror-freshness prints) was
        # lost in the build log and NOTHING reached the alarm ledger.
        # Evidence: the 06:00 CET build DID flag the build-archive.py
        # drift (bin.py 117/118) 16 min before the 06:16 audit found it
        # manually - the gate fired but its output was unobservable.
        # Now: per-finding lines echoed (capped) + ledger journal,
        # same pattern as port-surface (wired 2026-12-31 06:0x).
        _mf_findings = [l for l in _mf_lines
                        if l.startswith('mirror-freshness: ')
                        and not l.startswith(('mirror-freshness: clean',
                                              'mirror-freshness: idle-clean',
                                              'mirror-freshness: REGEN',
                                              'mirror-freshness: WARN',
                                              'mirror-freshness: DRIFT DETECTED'))]
        if _mf.returncode == 0:
            _clean = [l for l in _mf_lines if 'clean' in l]
            _cleanline = (_clean[0].split('clean - ', 1)[-1] if _clean
                          else _mf_lines[0] if _mf_lines else 'clean')
            print('mirror-freshness: %s' % _cleanline)
            _alarm_ledger('mirror-freshness', 'OK', _cleanline)
        else:
            _det = [l for l in _mf_lines if 'DRIFT DETECTED' in l]
            print('mirror-freshness: WARN %s' % (
                _det[0].split('DRIFT DETECTED - ', 1)[-1] if _det
                else (_mf_lines[0] if _mf_lines else 'rc=%d' % _mf.returncode)))
            for _l in _mf_findings[:10]:
                print('mirror-freshness: finding %s'
                      % _l.split('mirror-freshness: ', 1)[-1])
            _alarm_ledger('mirror-freshness', 'FAIL',
                          '%d finding(s): %s' % (
                              len(_mf_findings),
                              '; '.join(l.split('mirror-freshness: ', 1)[-1]
                                        for l in _mf_findings[:5])))
    except Exception as _emf:
        print('mirror-freshness: WARN %s' % _emf)
        try:
            _alarm_ledger('mirror-freshness', 'WARN',
                          'wiring exception: %s' % _emf)
        except Exception:
            pass

    # incident-profile informational line (wired 2026-12-19 ~09:5x CET
    # tick, incident-corpus-archaeology project step 3): reproducible
    # corpus profile of incidents.jsonl (bin/incident-profile.py;
    # proposals/incident-corpus-archaeology-2026-12-19.md). Informational
    # only - never fails the build. Same non-fatal pattern as above.
    try:
        import subprocess as _sip
        import sys as _sysip
        _ip = _sip.run([_sysip.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'incident-profile.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _ip.returncode == 0 and _ip.stdout.strip():
            _ipd = json.loads(_ip.stdout)
            _ac = _ipd['actor_classes']
            _drift = _ac['A'] + _ac['B'] + _ac['D']
            print('incident-profile: %d recs %s..%s | actors empty %d/%d '
                  '| actor strings %d - drift %d (A=%d B=%d D=%d) '
                  '| country splits=%d pseudo=%d sweden-mismatch=%d' % (
                      _ipd['total'], _ipd['date_min'], _ipd['date_max'],
                      _ipd['empty']['actors'], _ipd['total'],
                      _ipd['actor_strings'], _drift,
                      _ac['A'], _ac['B'], _ac['D'],
                      len(_ipd['country_splits']), len(_ipd['country_pseudo']),
                      _ipd['sweden_country_mismatch']))
        else:
            print('incident-profile: WARN rc=%d' % _ip.returncode)
    except Exception as _eip:
        print('incident-profile: WARN %s' % _eip)

    # kev-cadence informational line (wired 2026-12-19 ~10:2x CET tick,
    # kev-cadence-archaeology project step 3): cadence/concentration
    # profile of the daily KEV cache (bin/kev-cadence.py;
    # proposals/kev-cadence-archaeology-2026-12-19.md). Informational
    # only - never fails the build. Same non-fatal pattern as above.
    try:
        import subprocess as _skc
        import sys as _syskc
        _kc = _skc.run([_syskc.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'kev-cadence.py'),
                        '--json'],
                       capture_output=True, text=True, timeout=30)
        if _kc.returncode == 0 and _kc.stdout.strip():
            _kcd = json.loads(_kc.stdout)
            print('kev-cadence: %s n=%d | YTD %d | retro-additions %d '
                  '(%.0f%%) | batch dates %d | BOD-26-04 refs %d | '
                  'swedish probes %d' % (
                      _kcd['catalog'], _kcd['n'], _kcd['ytd'],
                      _kcd['retro'],
                      100.0 * _kcd['retro'] / max(_kcd['n'], 1),
                      _kcd['batches'], _kcd['bod2604'],
                      _kcd['swedish_hits']))
        else:
            print('kev-cadence: WARN rc=%d' % _kc.returncode)
    except Exception as _ekc:
        print('kev-cadence: WARN %s' % _ekc)


    # hook-verdicts coverage line (wired 2026-12-25 ~15:5x CET tick,
    # hook-registry-census step 3): condition-level verdict coverage of the
    # falsification-hook registry (bin/hook-verdicts.py; authoritative curated
    # table in that file). Non-fatal: prints coverage + live-hook count;
    # rc=1 (inventory/verdict drift - a new memo hook without a verdict, or an
    # orphan verdict) is a WARN alarm, never a build failure.
    try:
        import subprocess as _shv
        import sys as _syshv
        _hv = _shv.run([_syshv.executable,
                        str(HOME / 'lab-archive' / 'bin' / 'hook-verdicts.py')],
                       capture_output=True, text=True, timeout=30)
        if _hv.returncode == 0:
            _hvlive = [l for l in _hv.stdout.splitlines() if l.startswith('LIVE hooks')]
            _hvout = _hvlive[0] if _hvlive else 'no live-count line'
            _alarm_ledger('hook-verdicts', 'OK', _hvout)
        else:
            _alarm_ledger('hook-verdicts', 'WARN',
                          'coverage drift rc=%d' % _hv.returncode)
            print('hook-verdicts: WARN rc=%d - %s' % (
                _hv.returncode, _hv.stdout.strip().splitlines()[-1:]))
            # verdict-gap-gate backstop (memo-ship-verdict-gap-gate step2,
            # 2026-12-27): detection-only left 8 manual repair ticks; print
            # the one-call repair so the next tick (or a human) closes the
            # gap without re-deriving the procedure. Ship/edit-time firing
            # remains the writer contract: run the gate in the ship tick.
            print('hook-verdicts: repair with bin/verdict-gap-gate.py '
                  '--autostub (then re-run hook-verdicts.py)')
    except Exception as _ehv:
        print('hook-verdicts: WARN %s' % _ehv)


if __name__ == '__main__':
    main()
