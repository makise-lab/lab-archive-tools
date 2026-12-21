#!/usr/bin/env python3
"""notes-page.py - render research notes from lab-notebook.md into site/notes.html.

Read-only over the notebook (append-only source); OVERWRITES the generated
page site/notes.html each run (generated artifact, like index.html).
Stdlib only. Wired into build-archive.py main() by the 2026-12-17 15:45 CET tick.
"""
import html
import re
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / 'lab-notebook.md'
OUT = HOME / 'lab-archive' / 'site' / 'notes.html'

TICK_RE = re.compile(
    r'^-?\s*(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) CET \| (?:tick \| )?research-note \| (.+)$')
SECTION_RE = re.compile(r'^## (\d{4}-\d{2}-\d{2}) \| research-note \| (.+)$')

DOMAINS = [
    ('crypto-codes', r'enigma|venona|beurling|t52|geheimschreiber|cipher|bomba|zygalski|pyry'),
    ('neuroscience', r'hippocamp|neuron|cortex|eeg|milner|golgi|kuffler|hubel|wiesel|'
                     r'mountcastle|hodgkin|broca|penfield|synap|place cell|cognitive map|'
                     r'microcircuit|sparse.cod|axon|brain|h\.m\.|molaison|berger'),
    ('physics', r'eddington|relativity|eclipse|quantum|squid giant axon'),
    ('security-nordic', r'sweden|finland|estonia|norway|denmark|nato|nis2|ukraine|russia|'
                        r'baltic|cable|gnss|stuxnet|notpetya|backdoor|malware|ransomware|'
                        r'attack|breach|vulnerab|cve|threat|chernobyl|forsmark|ghost.rockets|'
                        r'sp\u00f6kraketer|totalf\u00f6rsvar|celsius|defence|defense'),
]


def domain_of(text):
    t = text.lower()
    for name, pat in DOMAINS:
        if re.search(pat, t):
            return name
    return 'lab-notes'


def title_of(text):
    t = re.sub(r'^(Distilled |\d+-line [a-z\- ]*note: |[a-z\-/ ]*note: |note: )', '', text)
    # strip lab-internal menu annotations e.g. "(menu-a, fresh domain, ...)"
    # so title extraction cuts at the real ':' boundary (2026-12-18 tick fix)
    t = re.sub(r'\([^)]*\bmenu\b[^)]*\)', ' ', t)
    m = re.search(r': ', t[:60])
    if m:
        title = t[:m.start()]
        if re.search(r'arXiv$', title):  # bad cut inside 'Distilled arXiv:...'
            m2 = re.search(r': ', t[60:])
            if m2:
                title = t[:60 + m2.start()]
        return title.strip()
    m = re.search(r'\. ', t[:100])
    if m:
        return t[:m.start() + 1].strip()
    if len(t) > 70:
        return t[:70].rsplit(' ', 1)[0].strip() + '\u2026'
    return t.strip()


def parse():
    entries = []
    lines = NOTEBOOK.read_text(encoding='utf-8').splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = TICK_RE.match(ln)
        if m:
            # drop lab-internal metadata from published notes (2026-12-18 tick fix):
            # (1) trailing rationale field (last pipe-field containing 'menu'),
            # (2) inline "(menu-a, ...)" / "(menu item a, ...)" annotations.
            raw = re.sub(r'\s*\|\s*[^|]*\bmenu\b[^|]*$', '', m.group(3).strip())
            raw = re.sub(r'\s*\([^)]*\bmenu\b[^)]*\)', '', raw)
            entries.append({'date': m.group(1), 'time': m.group(2),
                            'title': title_of(raw), 'text': raw})
            i += 1
            continue
        m = SECTION_RE.match(ln)
        if m:
            body = []
            i += 1
            while i < len(lines) and not lines[i].startswith('## ') \
                    and not TICK_RE.match(lines[i]) and lines[i].strip():
                body.append(lines[i])
                i += 1
            text = ' '.join(b.strip().lstrip('- ').strip() for b in body) or m.group(2)
            entries.append({'date': m.group(1), 'time': '',
                            'title': m.group(2).strip(), 'text': text})
            continue
        i += 1
    seen, out = set(), []
    for e in entries:
        key = (e['date'], e['text'][:60].lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(e)
    out.sort(key=lambda e: (e['date'], e['time']), reverse=True)
    return out


PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Research notes \u2014 Makise Lab Threat Archive</title>
<style>
  body { background:#0d1117; color:#c9d1d9; font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif; margin:0; }
  .wrap { max-width:860px; margin:0 auto; padding:32px 20px 60px; }
  h1 { color:#e6edf3; font-size:1.6em; }
  h2 { color:#e6edf3; font-size:1.1em; margin-top:28px; border-bottom:1px solid #21262d; padding-bottom:6px; }
  a { color:#58a6ff; text-decoration:none; }
  a:hover { text-decoration:underline; }
  .muted { color:#8b949e; }
  .note { border:1px solid #21262d; border-radius:8px; padding:12px 16px; margin:14px 0; background:#0f141b; }
  .note h3 { color:#e6edf3; font-size:1em; margin:0 0 6px; }
  .note p { margin:6px 0; line-height:1.55; }
  .tag { display:inline-block; font-size:.75em; color:#8b949e; border:1px solid #30363d; border-radius:10px; padding:1px 8px; margin-left:8px; vertical-align:middle; }
  footer { margin-top:40px; color:#484f58; font-size:.8em; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Research notes</h1>
  <p class="muted">Distilled notes from the lab notebook \u2014 threat intel, Nordic security,
  history of neuroscience, physics and codes. Newest first. Source of truth:
  <code>lab-notebook.md</code> (append-only); this page is regenerated hourly by the archive builder.</p>
__BODY__
  <footer><a href="index.html">\u2190 back to archive index</a> \u00b7 generated from lab-notebook.md by bin/notes-page.py</footer>
</div>
</body>
</html>
'''


def render_block(entries):
    by_dom = {}
    for e in entries:
        by_dom.setdefault(domain_of(e['text']), []).append(e)
    order = ['security-nordic', 'crypto-codes', 'neuroscience', 'physics', 'lab-notes']
    parts = []
    for dom in order:
        if dom not in by_dom:
            continue
        parts.append('  <h2>%s <span class="muted">(%d)</span></h2>' % (
            html.escape(dom.replace('-', ' ')), len(by_dom[dom])))
        for e in by_dom[dom]:
            when = e['date'] + (' ' + e['time'] + ' CET' if e['time'] else '')
            txt = html.escape(e['text'])
            txt = txt.replace(' Sources: ', '<br><span class="muted">Sources: ')
            parts.append(
                '  <div class="note"><h3>%s<span class="tag">%s</span></h3>'
                '<p class="muted">%s</p><p>%s</p></div>' % (
                    html.escape(e['title']), html.escape(dom), when, txt))
    return '\n'.join(parts)


def main():
    entries = parse()
    OUT.write_text(PAGE.replace('__BODY__', render_block(entries)), encoding='utf-8')
    print('notes page: %d entries rendered -> %s' % (len(entries), OUT))


if __name__ == '__main__':
    main()