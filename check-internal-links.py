#!/usr/bin/env python3
"""check-internal-links.py — stdlib, read-only.

Scan every HTML page under the lab-archive site dir and verify that all
INTERNAL href/src targets resolve to real files. External URLs are skipped
(this complements check-source-links.py, which audits dataset source URLs).

Known false-positive class: frozen snapshots of external pages carry the
original site's relative links (e.g. /poddar inside
data/snapshots-*.html); these are reported as INTERNAL-ORIGIN, not BROKEN.

Usage: check-internal-links.py [site_dir]   (default: ~/lab-archive/site)
Exit code 0 = no broken internal links, 1 = broken found.
"""
import os
import re
import sys
from urllib.parse import urlparse, unquote

SKIP = ('http:', 'https:', 'mailto:', 'data:', 'javascript:', 'ftp:')
HREF_RE = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/lab-archive/site')
    html_files = []
    for root, _dirs, files in os.walk(site):
        for f in files:
            if f.endswith(('.html', '.htm')):
                html_files.append(os.path.join(root, f))

    checked = 0
    broken = []
    internal_origin = []
    for hf in sorted(html_files):
        base = os.path.dirname(hf)
        text = open(hf, encoding='utf-8', errors='replace').read()
        for href in sorted(set(HREF_RE.findall(text))):
            if href.startswith(SKIP) or href.startswith('//') or href.startswith('#'):
                continue
            target = unquote(href.split('#')[0].split('?')[0])
            if not target:
                continue
            checked += 1
            path = site + target if target.startswith('/') else os.path.normpath(os.path.join(base, target))
            if os.path.exists(path):
                continue
            rel = os.path.relpath(hf, site)
            # snapshot pages mirror an external site: relative links there
            # belong to the origin domain, not to our site
            if 'snapshots-' in rel and target.startswith('/'):
                internal_origin.append((rel, href))
            else:
                broken.append((rel, href))

    print(f"site: {site}")
    print(f"html pages: {len(html_files)} | internal links checked: {checked}")
    print(f"broken: {len(broken)} | snapshot-internal-origin (false positives): {len(internal_origin)}")
    for rel, href in broken:
        print(f"BROKEN: {rel} -> {href}")
    for rel, href in internal_origin:
        print(f"ORIGIN-LINK (ok): {rel} -> {href}")
    sys.exit(1 if broken else 0)


if __name__ == '__main__':
    main()