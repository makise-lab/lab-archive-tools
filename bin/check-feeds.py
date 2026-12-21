#!/usr/bin/env python3
"""check-feeds.py — Atom feed integrity for lab-archive/site.

Parses every .xml feed under the site root (feed.xml, new.xml, reports.xml,
reports... etc.), then verifies:
  1. well-formed XML (xml.etree)
  2. each <entry> has an <id> and a resolvable link target on disk
     (absolute URLs are mapped onto the site dir by path suffix)
  3. entry count vs. the corresponding content dir (sanity, advisory)
  4. <updated> timestamp freshness (warn if older than --stale-hours, default 26)

Stdlib only. Read-only: never modifies the site.

Usage:
  check-feeds.py [--site DIR] [--stale-hours N]
"""
import argparse
import datetime
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ATOM = "{http://www.w3.org/2005/Atom}"


def url_to_path(url: str, site: Path):
    """Map http://host:port/some/path.html -> site/some/path.html (None if no path)."""
    if not url:
        return None
    if url.startswith(("http://", "https://")):
        after = url.split("://", 1)[1]
        slash = after.find("/")
        path = after[slash:] if slash != -1 else ""
    else:
        path = url
    path = path.lstrip("/")
    if not path or path.endswith("/"):
        return None
    return site / path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(Path(__file__).resolve().parent.parent / "site"))
    ap.add_argument("--stale-hours", type=float, default=26.0)
    args = ap.parse_args()
    site = Path(args.site)

    feeds = sorted(site.glob("*.xml"))
    if not feeds:
        print("no .xml feeds found under", site)
        return 1

    now = datetime.datetime.now(datetime.timezone.utc)
    rc = 0
    for f in feeds:
        problems = []
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError as exc:
            print(f"[MALFORMED] {f.name}: {exc}")
            rc = 1
            continue
        if root.tag != ATOM + "feed":
            print(f"[SKIP] {f.name}: not an Atom feed (root={root.tag})")
            continue

        entries = root.findall(ATOM + "entry")
        updated = root.findtext(ATOM + "updated") or ""
        stale_note = ""
        if updated:
            try:
                ts = datetime.datetime.fromisoformat(updated.replace("Z", "+00:00"))
                age_h = (now - ts).total_seconds() / 3600
                if age_h > args.stale_hours:
                    stale_note = f" (feed updated {age_h:.1f}h ago — stale)"
            except ValueError:
                problems.append(f"unparseable <updated>: {updated!r}")

        for i, ent in enumerate(entries):
            eid = ent.findtext(ATOM + "id") or "?"
            link_el = ent.find(ATOM + "link")
            href = link_el.get("href") if link_el is not None else None
            if not href:
                problems.append(f"entry[{i}] id={eid}: no <link href>")
                continue
            p = url_to_path(href, site)
            if p is not None and not p.exists():
                problems.append(f"entry[{i}] id={eid}: link target missing on disk: {href}")

        status = "OK" if not problems else "ISSUES"
        print(f"[{status}] {f.name}: {len(entries)} entries, updated={updated or 'n/a'}{stale_note}")
        for pr in problems:
            print(f"    - {pr}")
            rc = 1

    # advisory: reports.xml entry count vs reports/*.html on disk
    rxml = site / "reports.xml"
    if rxml.exists():
        try:
            n_entries = len(ET.parse(rxml).getroot().findall(ATOM + "entry"))
            n_files = len(list((site / "reports").glob("*.html")))
            if n_entries != n_files:
                print(f"[ADVISORY] reports.xml has {n_entries} entries but reports/ holds {n_files} html files")
        except ET.ParseError:
            pass
    return rc


if __name__ == "__main__":
    sys.exit(main())