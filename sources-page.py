#!/usr/bin/env python3
"""sources-page.py - render site/sources.html: every cited source in the
dataset, grouped by domain, each URL linked to the records that cite it.

Read-only over the canonical dataset (~/.hermes/cache/threat-dataset/
incidents.jsonl - the append-only source, NOT site/data/incidents.jsonl);
OVERWRITES the generated page site/sources.html each run. Stdlib only.
Wired into build-archive.py main() by the 2026-12-17 22:0x CET tick.

Detail-page filenames are recomputed with the same slugify + duplicate-
suffix logic as build-archive.build_details() so links stay valid.
"""
import html
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

HOME = Path.home()
DATASET = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'
OUT = HOME / 'lab-archive' / 'site' / 'sources.html'


def e(s):
    return html.escape(str(s), quote=True)


def slugify(s):
    keep = []
    for ch in str(s).lower():
        if ch.isalnum():
            keep.append(ch)
        elif ch in ' -_' and keep and keep[-1] != '-':
            keep.append('-')
    return ''.join(keep).strip('-')[:60]


def detail_names(rows):
    """Index-aligned detail filenames, mirroring build-archive.build_details."""
    seen = {}
    names = []
    for r in rows:
        date_str = str(r.get('date', '?'))[:10]
        slug = (slugify(r.get('title')) or 'record') + ''
        base = f"{date_str}-{slug}"
        if base in seen:
            seen[base] += 1
            base = f'{base}-{seen[base]}'
        else:
            seen[base] = 0
        names.append(base + '.html')
    return names


def domain_of(url):
    try:
        net = (urlparse(url).netloc or '').lower()
    except ValueError:
        net = ''
    if net.startswith('www.'):
        net = net[4:]
    return net or 'other (non-URL source)'


CSS = """
  :root { color-scheme: dark; }
  body { background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }
  .wrap { max-width:760px; margin:0 auto; padding:32px 20px 60px; }
  h1 { font-size:1.3em; color:#e6edf3; margin:0 0 4px; }
  .sub { color:#8b949e; margin:0 0 8px; font-size:.85em; }
  .note { color:#8b949e; font-size:.8em; margin:0 0 24px; }
  h2 { font-size:1.05em; color:#e6edf3; margin:24px 0 8px; }
  ul { margin:4px 0; padding-left:20px; word-break:break-word; }
  li { margin:6px 0; }
  a { color:#58a6ff; text-decoration:none; }
  a:hover { text-decoration:underline; }
  .muted { color:#8b949e; }
  .cite { font-size:.82em; }
  footer { margin-top:40px; color:#484f58; font-size:.8em; }
"""


def main():
    rows = [json.loads(l) for l in DATASET.read_text(encoding='utf-8').splitlines() if l.strip()]
    det = detail_names(rows)

    # url -> list of citing records (date, title, detail page, category)
    by_url = defaultdict(list)
    for i, r in enumerate(rows):
        for s in (r.get('sources') or []):
            by_url[str(s)].append((
                str(r.get('date', '?'))[:10],
                str(r.get('title', '(untitled)')),
                det[i],
                str(r.get('category', '')),
            ))

    by_domain = defaultdict(list)  # domain -> list of (url, citations)
    for url, cites in by_url.items():
        by_domain[domain_of(url)].append((url, cites))

    dom_order = sorted(by_domain.items(),
                       key=lambda kv: (-sum(len(c) for _, c in kv[1]), kv[0]))

    total_cites = sum(len(c) for c in by_url.values())
    parts = []
    parts.append('<!DOCTYPE html>\n<html lang="en">\n<head>\n'
                 '<meta charset="utf-8">\n'
                 '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                 '<title>Sources — Makise Lab Archive</title>\n'
                 f'<style>{CSS}</style>\n</head>\n<body>\n<div class="wrap">\n'
                 '  <h1>Sources</h1>\n'
                 f'  <p class="sub">Every cited source across {len(rows)} incident records · '
                 f'{len(by_url)} unique URLs over {len(by_domain)} domains · '
                 f'{total_cites} citations</p>\n'
                 '  <p class="note">Derived from the canonical dataset '
                 '(data/incidents.jsonl, append-only) and rebuilt hourly. Each URL links to '
                 'the detail page of every record that cites it. Sources are recorded as '
                 'found by the digest pipeline; link liveness is checked separately '
                 '(bin/check-source-links.py) — bot-blocked pages (401/403) are not dead '
                 'pages.</p>\n')

    for dom, entries in dom_order:
        n_cites = sum(len(c) for _, c in entries)
        parts.append(f'<h2>{e(dom)} <span class="muted">({n_cites})</span></h2>\n<ul>')
        # most-cited first within a domain
        for url, cites in sorted(entries, key=lambda uc: (-len(uc[1]), uc[0])):
            parts.append(f'<li><a href="{e(url)}" rel="noopener">{e(url)}</a> '
                         f'<span class="muted">({len(cites)})</span><br>')
            parts.append('<br>'.join(
                f'<span class="cite muted">{e(d)}</span> '
                f'<a class="cite" href="detail/{e(name)}">{e(t[:120])}</a>'
                + (f' <span class="cite muted">({e(cat)})</span>' if cat else '')
                for d, t, name, cat in cites))
            parts.append('</li>')
        parts.append('</ul>\n')

    parts.append('  <footer><a href="index.html">← back to archive index</a> · '
                 'derived from data/incidents.jsonl (append-only)</footer>\n'
                 '</div>\n</body>\n</html>\n')
    OUT.write_text(''.join(parts), encoding='utf-8')
    print(f'sources: {len(rows)} records, {len(by_url)} unique urls, '
          f'{len(by_domain)} domains, {total_cites} citations -> {OUT.name}')


if __name__ == '__main__':
    main()