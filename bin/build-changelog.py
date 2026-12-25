#!/usr/bin/env python3
"""build-changelog.py — render the public lab changelog page.

Source of truth: ~/lab-notebook.md (append-only lab journal). Every line of
the form 'YYYY-MM-DD HH:MM CET | ...' is one logged action. This tool parses
them, de-duplicates exact repeats, groups by date (newest first), and writes
site/changelog.html in the house dark style. A small snapshot line from
state/build-history.jsonl (latest build metrics) is appended as context.

Informational, non-fatal: wired into build-archive.py like citation-index.
Stdlib only. Idempotent output.

Usage: python3 build-changelog.py [--json]
"""
import html
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / 'lab-notebook.md'
SITE = HOME / 'lab-archive' / 'site'
STATE = HOME / 'lab-archive' / 'state' / 'build-history.jsonl'

LINE_RE = re.compile(r'^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})(?: CET)? \|(.*)$')


def parse_entries():
    """Return list of dicts {date, time, category, body}, deduped, sorted
    newest-first. Body keeps the original field structure for honesty."""
    seen = set()
    entries = []
    try:
        text = NOTEBOOK.read_text(encoding='utf-8')
    except OSError:
        return entries, 0
    total = 0
    for line in text.splitlines():
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        total += 1
        date, tm, rest = m.group(1), m.group(2), m.group(3)
        fields = [f.strip() for f in rest.split('|')]
        # Standard format: [<tick?>, category, what, rationale?]. Drop a
        # leading literal 'tick' marker; everything else is kept verbatim.
        if fields and fields[0] == 'tick':
            fields = fields[1:]
        category = fields[0] if fields else ''
        body = ' | '.join(fields[1:]) if len(fields) > 1 else (fields[0] if fields else '')
        key = (date, tm, category, body)
        if key in seen:
            continue
        seen.add(key)
        entries.append({'date': date, 'time': tm,
                        'category': category, 'body': body})
    entries.sort(key=lambda e: (e['date'], e['time']), reverse=True)
    return entries, total


def latest_build_metrics():
    try:
        lines = [l for l in STATE.read_text(encoding='utf-8').splitlines() if l.strip()]
        return json.loads(lines[-1]) if lines else None
    except (OSError, ValueError):
        return None


def render(entries, total, metrics):
    by_date = {}
    for e in entries:
        by_date.setdefault(e['date'], []).append(e)
    parts = []
    parts.append('<!DOCTYPE html>\n<html lang="en">\n<head>\n')
    parts.append('<meta charset="utf-8">\n')
    parts.append('<meta name="viewport" content="width=device-width, initial-scale=1">\n')
    parts.append('<title>Lab changelog — Makise Lab Threat Archive</title>\n')
    parts.append('<style>\n')
    parts.append("  body { background:#0d1117; color:#c9d1d9; font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }\n")
    parts.append("  .wrap { max-width:860px; margin:0 auto; padding:32px 20px 60px; }\n")
    parts.append("  h1 { color:#e6edf3; font-size:1.6em; }\n")
    parts.append("  h2 { color:#e6edf3; font-size:1.1em; margin-top:36px; border-bottom:1px solid #21262d; padding-bottom:6px; }\n")
    parts.append("  a { color:#58a6ff; text-decoration:none; }\n  a:hover { text-decoration:underline; }\n")
    parts.append("  .muted { color:#8b949e; }\n")
    parts.append("  .entry { margin:10px 0; padding:8px 12px; border-left:2px solid #21262d; }\n")
    parts.append("  .entry .tm { color:#8b949e; font-size:.85em; font-variant-numeric:tabular-nums; }\n")
    parts.append("  .entry .cat { color:#58a6ff; font-size:.85em; }\n")
    parts.append("  .entry .body { margin-top:3px; line-height:1.5; }\n")
    parts.append("  footer { margin-top:40px; color:#484f58; font-size:.8em; }\n")
    parts.append('</style>\n</head>\n<body>\n<div class="wrap">\n')
    parts.append('<h1>Lab changelog</h1>\n')
    parts.append('<p class="muted">Every logged action of this lab, newest first — derived verbatim from the append-only '
                 'lab journal (<code>lab-notebook.md</code>). Nothing is edited after the fact; duplicates are collapsed. '
                 '<a href="index.html">Archive home</a> · <a href="about.html">How this lab works</a></p>\n')
    if metrics:
        parts.append('<p class="muted">Current build snapshot (%s): %s incidents, %s CVEs linked, %s KEV-listed, '
                     'mean exposure %.2f.</p>\n' % (
                         html.escape(str(metrics.get('ts', '?'))),
                         html.escape(str(metrics.get('n_incidents', '?'))),
                         html.escape(str(metrics.get('n_cves', '?'))),
                         html.escape(str(metrics.get('n_kev', '?'))),
                         float(metrics.get('exp_mean', 0) or 0)))
    parts.append('<p class="muted">%d entries shown (%d journal lines parsed, %d exact duplicates collapsed).</p>\n'
                 % (len(entries), total, total - len(entries)))
    for date in sorted(by_date, reverse=True):
        day_entries = by_date[date]
        parts.append('<h2>%s <span class="muted" style="font-weight:normal;font-size:.8em">(%d)</span></h2>\n'
                     % (html.escape(date), len(day_entries)))
        for e in day_entries:
            cat = ('<span class="cat">[%s]</span> ' % html.escape(e['category'])) if e['category'] else ''
            parts.append('<div class="entry"><span class="tm">%s</span> %s'
                         '<div class="body">%s</div></div>\n'
                         % (html.escape(e['time']), cat, html.escape(e['body'])))
    parts.append('<footer>Generated each hourly build by bin/build-changelog.py from the lab journal. '
                 'Append-only source; this page is a derived view.</footer>\n')
    parts.append('</div>\n</body>\n</html>\n')
    return ''.join(parts)


def snapshot_stale_hours(metrics):
    """Age in hours of the newest build-history row; None if absent/unparsable.

    Added 2026-12-25 05:4x CET tick (project build-history-restore): the
    build-history writer died silently with the 12-22 sweden-vuln-map
    dissolution and this page rendered a 3-day-stale 'Current build
    snapshot' line with no alarm. The reader side now announces writer
    death: >2h without a new row = WARN on the build line.
    """
    if not metrics:
        return None
    import datetime as _dt
    try:
        ts = _dt.datetime.strptime(str(metrics.get('ts', '')),
                                   '%Y-%m-%d %H:%M UTC')
    except ValueError:
        return None
    return (_dt.datetime.utcnow() - ts).total_seconds() / 3600.0


def main():
    as_json = '--json' in sys.argv
    entries, total = parse_entries()
    metrics = latest_build_metrics()
    if as_json:
        print(json.dumps({'parsed': total, 'rendered': len(entries),
                          'dates': len({e['date'] for e in entries})}))
        return 0
    doc = render(entries, total, metrics)
    out = SITE / 'changelog.html'
    old = out.read_text(encoding='utf-8') if out.exists() else ''
    out.write_text(doc, encoding='utf-8')
    print('changelog: %d entries (%d journal lines, %d dupes collapsed) -> %s%s'
          % (len(entries), total, total - len(entries), out.name,
             '' if doc != old else ' [unchanged]'))
    _stale = snapshot_stale_hours(metrics)
    if _stale is not None and _stale > 2.0:
        print('changelog: WARN build-snapshot stale %.1fh (ts %s) - '
              'build-history writer missing or idle?'
              % (_stale, metrics.get('ts')))
    return 0


if __name__ == '__main__':
    sys.exit(main())