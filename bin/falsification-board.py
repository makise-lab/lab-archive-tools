#!/usr/bin/env python3
"""falsification-board.py — render state/falsification-calendar.json as site/falsify.html.

Project falsification-board (seeded 2026-12-26 ~04:5x CET tick, menu-e):
the falsification-calendar project closed 03:0x with 11/11 watch coverage,
but the calendar lives only as a JSON state file. This tool gives it a
human-readable face on the private archive site: one page answering
"what falsifies when, watched by whom".

Stdlib only. Read-only on state/, writes site/falsify.html (regenerated
each run, append-only convention applies to the calendar source, not the
rendered page). Prints a one-line summary for build-archive.py wiring
(citation-index / ledger-census pattern: informational, never fatal).

Usage:
  python3 bin/falsification-board.py            # render + summary line
  python3 bin/falsification-board.py --out PATH # override output path
"""
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
CAL = HOME / 'lab-archive' / 'state' / 'falsification-calendar.json'
VERD = HOME / 'lab-archive' / 'state' / 'hook-verdicts.json'
SITE = HOME / 'lab-archive' / 'site'


def load_verdicts():
    """key -> verdict-record map from hook-verdicts.json; {} if absent/corrupt.

    Backlog #53 (2026-12-26): the board answers 'watched AND adjudicated'.
    hook-verdicts.json results[].key is the same '<file>:<line>' token the
    calendar stores in watching_hooks, so the join is exact. Degradation is
    explicit: a missing hook shows UNADJUDICATED (drift alarm), never silence.
    """
    try:
        d = json.loads(VERD.read_text(encoding='utf-8'))
        return {r['key']: r for r in d.get('results', []) if 'key' in r}
    except Exception:
        return {}

STYLE = """
  :root { color-scheme: dark; }
  body { background:#0d1117; color:#c9d1d9; font:15px/1.55 -apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }
  .wrap { max-width:960px; margin:0 auto; padding:32px 20px 60px; }
  h1 { font-size:1.5em; color:#e6edf3; margin:0 0 4px; }
  h2 { font-size:1.1em; color:#e6edf3; margin:36px 0 10px; border-bottom:1px solid #21262d; padding-bottom:6px; }
  .sub { color:#8b949e; margin:0 0 24px; font-size:.9em; }
  table { border-collapse:collapse; width:100%; font-size:.85em; }
  th { text-align:left; color:#8b949e; border-bottom:1px solid #21262d; padding:6px 8px; font-weight:600; }
  td { border-bottom:1px solid #161b22; padding:6px 8px; vertical-align:top; }
  tr:hover td { background:#161b22; }
  .id { color:#58a6ff; font-weight:600; white-space:nowrap; }
  .dl { color:#e6edf3; white-space:nowrap; }
  .st { color:#d29922; white-space:nowrap; }
  .st-blocked { color:#f85149; white-space:nowrap; }
  code { background:#161b22; border:1px solid #21262d; border-radius:4px; padding:1px 5px; font-size:.92em; color:#c9d1d9; word-break:break-all; }
  .hook { color:#8b949e; font-size:.95em; display:block; }
  .edge { color:#484f58; font-size:.85em; }
  .muted { color:#8b949e; }
  .v-pending { color:#d29922; font-size:.85em; }
  .v-fired { color:#3fb950; font-size:.85em; }
  .v-closed { color:#8b949e; font-size:.85em; }
  .v-unadj { color:#f85149; font-size:.85em; font-weight:600; }
  a { color:#58a6ff; text-decoration:none; }
  footer { margin-top:40px; color:#484f58; font-size:.8em; }
"""


def _verdict_chip(hook, verdicts):
    """Adjudication chip for one watched hook (backlog #53)."""
    v = verdicts.get(hook)
    if not v:
        return ' <span class="v-unadj">UNADJUDICATED</span>'
    status = str(v.get('status', '?'))
    cls = ('v-pending' if status.startswith('PENDING')
           else 'v-fired' if status.startswith('FIRED')
           else 'v-closed')
    return ' <span class="%s">[%s]</span>' % (cls, html.escape(status))


def _e(entry, verdicts):
    """Render one calendar entry as a table row."""
    st = html.escape(str(entry.get('status', '')))
    stc = 'st st-blocked' if 'BLOCKED' in str(entry.get('status', '')).upper() else 'st'
    hooks = ''.join(
        '<span class="hook">%s%s</span>'
        % (html.escape(h), _verdict_chip(h, verdicts))
        for h in (entry.get('watching_hooks') or [])
    ) or '<span class="edge">no hook watch</span>'
    edges = ', '.join(
        '%s:%s' % (w.get('class', '?'), w.get('hook', '?').split(':')[-1])
        for w in (entry.get('watch_edges') or [])
    )
    blocked = html.escape(str(entry.get('blocked_on'))) if entry.get('blocked_on') else ''
    return (
        '<tr><td class="dl">%s</td><td class="id">%s</td>'
        '<td class="%s">%s%s</td><td>%s</td><td><code>%s</code></td>'
        '<td>%s<span class="edge">%s</span></td></tr>'
        % (
            html.escape(str(entry.get('deadline', '(event)'))),
            html.escape(str(entry.get('id', '?'))),
            stc, st,
            (' (blocked: %s)' % blocked) if blocked else '',
            html.escape(str(entry.get('source', ''))),
            html.escape(str(entry.get('check', ''))),
            hooks,
            (' [%s]' % html.escape(edges)) if edges else '',
        )
    )


def render(cal, out_path, verdicts):
    timeline = sorted(cal.get('timeline', []),
                      key=lambda e: str(e.get('deadline', '9999')))
    events = cal.get('event_driven', [])
    cov = cal.get('coverage_summary', {})
    gen = cal.get('generated', '')
    try:
        gen_dt = datetime.fromisoformat(gen.replace('Z', '+00:00'))
        gen_s = gen_dt.strftime('%Y-%m-%d %H:%M UTC')
    except Exception:
        gen_s = gen
    rows = '\n'.join(_e(e, verdicts) for e in timeline)
    evrows = '\n'.join(_e(e, verdicts) for e in events)
    page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Makise Lab — Falsification Board</title>
<style>%s</style>
</head>
<body>
<div class="wrap">
  <h1>Makise Lab — Falsification Board</h1>
  <p class="sub">Prediction registry &times; falsification-hook watch coverage · calendar generated %s · rebuilt hourly</p>

  <h2>Dated predictions</h2>
  <table>
<tr><th>Due</th><th>Entry</th><th>Status</th><th>Source memo</th><th>Check command</th><th>Watched by</th></tr>
%s
  </table>

  <h2>Event-driven predictions</h2>
  <p class="muted" style="font-size:.85em">No fixed deadline; falsified (or confirmed) when their trigger condition is observed. registry-recheck --run-events executes automatable ones.</p>
  <table>
<tr><th>Due</th><th>Entry</th><th>Status</th><th>Source memo</th><th>Check command</th><th>Watched by</th></tr>
%s
  </table>

  <h2>Coverage</h2>
  <p class="muted">Watch coverage: %s / %s registry entries have at least one falsification hook.
  Edge classes: %s. Live hooks tracked: %s. Each watched hook carries its adjudication
  status inline: amber PENDING* = awaiting falsification, green FIRED* = condition observed
  (resolved), grey = closed non-firing class, red UNADJUDICATED = hook missing from
  hook-verdicts.json (drift alarm).</p>

  <footer><a href="index.html">&larr; back to archive index</a> · rendered from state/falsification-calendar.json by bin/falsification-board.py (append-only source)</footer>
</div>
</body>
</html>
""" % (
        STYLE, gen_s, rows, evrows,
        html.escape(str(cov.get('entries_with_watch', '?'))),
        html.escape(str(cov.get('entries_total', '?'))),
        html.escape(', '.join('%s=%s' % kv for kv in sorted(
            (cov.get('edge_class_counts') or {}).items())) or 'none'),
        html.escape(str(cal.get('live_hook_count', '?'))),
    )
    out_path.write_text(page, encoding='utf-8')
    return cov


def main():
    out = SITE / 'falsify.html'
    if '--out' in sys.argv:
        out = Path(sys.argv[sys.argv.index('--out') + 1])
    if not CAL.exists():
        print('falsification-board: ERROR missing %s' % CAL)
        return 1
    cal = json.loads(CAL.read_text(encoding='utf-8'))
    verdicts = load_verdicts()
    cov = render(cal, out, verdicts)
    # adjudication telemetry: distinct watched hooks vs verdict coverage
    watched = set()
    for e in (cal.get('timeline', []) + cal.get('event_driven', [])):
        watched.update(e.get('watching_hooks') or [])
    adj = sum(1 for h in watched if h in verdicts)
    print('falsification-board: %s -> %s (watch %s/%s, live hooks %s, '
          'hook verdicts %s/%s adjudicated)' % (
              out.name, out,
              cov.get('entries_with_watch', '?'), cov.get('entries_total', '?'),
              cal.get('live_hook_count', '?'), adj, len(watched)))
    return 0


if __name__ == '__main__':
    sys.exit(main())