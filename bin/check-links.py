#!/usr/bin/env python3
"""check-links.py — internal link integrity for lab-archive/site.

Scans all .html and .xml files under the site root, extracts href/src
attributes, and verifies every INTERNAL (relative) link resolves to an
existing file on disk. External (http/https) links are skipped unless
--external is passed (then checked with a 20s timeout, browser-like UA).

Stdlib only. Read-only: never modifies the site.

Usage:
  check-links.py [--site DIR] [--external]
"""
import argparse
import os
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlparse

ATTR_RE = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(Path(__file__).resolve().parent.parent / "site"))
    ap.add_argument("--external", action="store_true",
                    help="also HEAD/GET-check http(s) links")
    args = ap.parse_args()
    site = Path(args.site)

    files = sorted([p for p in site.rglob("*")
                    if p.suffix in (".html", ".xml") and p.is_file()])
    internal_checked = 0
    internal_broken = []
    snapshot_abs = []
    external = []
    for f in files:
        base = f.parent
        rel_f = str(f.relative_to(site))
        # Frozen snapshots (data/snapshots-*) preserve root-absolute paths from
        # the ORIGINAL site; those resolve against our site root only by luck.
        # Treat them as informational, not broken.
        is_snapshot = rel_f.startswith(os.path.join("data", "snapshots-"))
        for link in ATTR_RE.findall(f.read_text(encoding="utf-8", errors="replace")):
            link = link.strip()
            if not link or link.startswith(("#", "mailto:", "javascript:")):
                continue
            parsed = urlparse(link)
            if parsed.scheme in ("http", "https"):
                external.append((f, link))
                continue
            # internal: resolve relative to file's dir (absolute site paths too)
            if link.startswith("/"):
                target = site / unquote(link.lstrip("/"))
            else:
                target = base / unquote(link)
            internal_checked += 1
            # strip anchors
            target_no_anchor = target
            if "#" in str(target):
                target_no_anchor = type(target)(str(target).split("#")[0])
            if not target_no_anchor.exists():
                rel = f.relative_to(site)
                if is_snapshot and link.startswith("/"):
                    snapshot_abs.append(f"{rel} -> {link}")
                else:
                    internal_broken.append(f"{rel} -> {link}")

    print(f"scanned {len(files)} files; {internal_checked} internal links, "
          f"{len(internal_broken)} broken; {len(snapshot_abs)} snapshot-absolute "
          f"(ignored, frozen external site); {len(external)} external links")
    for b in snapshot_abs:
        print(f"  SNAPSHOT-ABS: {b}")
    for b in internal_broken:
        print(f"  BROKEN: {b}")

    ext_fail = 0
    if args.external and external:
        print("checking external links...")
        for f, link in external:
            req = urllib.request.Request(link, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    code = r.status
            except Exception as e:
                code = str(e)[:60]
            ok = code == 200
            if not ok:
                ext_fail += 1
            print(f"  {'OK ' if ok else 'WARN'} {code} {link[:90]} ({f.name})")

    sys.exit(1 if internal_broken else 0)


if __name__ == "__main__":
    main()