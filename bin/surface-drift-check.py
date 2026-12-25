#!/usr/bin/env python3
"""surface-drift-check.py — guard the src/(canonical) vs site/(deployed) split.

Failure class (found 2026-12-25 05:0x, decisions-page-refresh-redo):
hand-written pages live in TWO surfaces. deploy_static() copies src/*.html|txt
into site/ every hourly build, overwriting whatever site/ holds (unless sizes
match exactly). An edit that lands on site/ only is silently reverted by the
next build. This tool alarms BEFORE that happens.

Drift classes:
  DRIFT-SITE-NEWER  site/ file differs from src/ counterpart AND site mtime is
                    newer -> a site-only edit is pending and the next build
                    will revert it. ALARM (rc 1).
  STALE-SITE        src/ is newer than site/ -> normal; next build syncs. INFO.
  MISSING-DEPLOYED  src/ file has no site/ counterpart -> next build deploys. INFO.
  ORPHAN-SITE-ONLY  top-level site/ file that is neither hand-written (in src/)
                    nor build-derived -> not under canonical management. ALARM.

Derived allowlist (build-archive.py generated pages, verified 2026-12-25):
  index.html stats.html countries.html actors.html timeline.html new.html
  changelog.html notes.html sources.html feed.xml new.xml reports.xml
  sitemap.xml robots.txt (+ detail/, reports/, data/ subtrees excluded)

Usage: surface-drift-check.py [--src DIR] [--site DIR] [--json]
Exit: 0 = clean, 1 = drift/orphan alarm.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

LAB = Path.home() / 'lab-archive'
HAND_EXT = ('.html', '.txt')
DERIVED = {
    'index.html', 'stats.html', 'countries.html', 'actors.html',
    'timeline.html', 'new.html', 'changelog.html', 'notes.html',
    'sources.html', 'feed.xml', 'new.xml', 'reports.xml',
    'sitemap.xml', 'robots.txt',
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(src: Path, site: Path):
    findings = []
    src_files = sorted([p for p in src.iterdir()
                        if p.is_file() and p.suffix in HAND_EXT]) if src.is_dir() else []
    src_names = {p.name for p in src_files}

    for sp in src_files:
        dp = site / sp.name
        if not dp.exists():
            findings.append(('MISSING-DEPLOYED', sp.name, 'info',
                             'src file not yet in site; next build deploys it'))
            continue
        if sha(sp) == sha(dp):
            findings.append(('OK', sp.name, 'info', 'surfaces identical'))
            continue
        if dp.stat().st_mtime > sp.stat().st_mtime:
            findings.append(('DRIFT-SITE-NEWER', sp.name, 'alarm',
                             'site copy newer than src and differs -> '
                             'site-only edit pending; next build reverts it'))
        else:
            findings.append(('STALE-SITE', sp.name, 'info',
                             'src newer than site; next build syncs'))

    if site.is_dir():
        for dp in sorted(site.iterdir()):
            if not dp.is_file() or dp.suffix not in HAND_EXT:
                continue
            if dp.name in src_names or dp.name in DERIVED:
                continue
            findings.append(('ORPHAN-SITE-ONLY', dp.name, 'alarm',
                             'hand-written-class page on deployed surface '
                             'with no src/ counterpart and not build-derived'))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=str(LAB / 'src'))
    ap.add_argument('--site', default=str(LAB / 'site'))
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    findings = check(Path(a.src), Path(a.site))
    alarms = [f for f in findings if f[2] == 'alarm']
    if a.json:
        print(json.dumps([{'class': c, 'file': f, 'sev': s, 'note': n}
                          for c, f, s, n in findings], indent=1))
    else:
        for c, f, s, n in findings:
            print('%-16s %-16s %s' % (c, f, n))
        print('surface-drift: %d findings, %d alarms' % (len(findings), len(alarms)))
    return 1 if alarms else 0


if __name__ == '__main__':
    sys.exit(main())