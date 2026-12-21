#!/usr/bin/env python3
"""enrich-cves.py — mine CVE IDs from incident text, merge into cve_ids.

Keystone for the TI-platform shortlist: EPSS and Vulnrichment joins both
key on cve_ids, so every CVE mentioned anywhere in a record must land in
the structured field before enrichment can run.

- Scans every string field (title, summary, and list members) for the
  CVE-YYYY-NNNNN pattern.
- Merges into the existing cve_ids list (dedupe, stable sort).
- Atomic write (temp file + os.replace). Idempotent: re-running adds
  nothing new.
- Backs up the canonical file once per run unless --no-backup.

Usage: enrich-cves.py [--dataset PATH] [--no-backup] [--dry-run]
"""
import argparse
import json
import os
import re
import shutil
import sys
import time

DEFAULT = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
CVE_RE = re.compile(r"CVE-\d{4}-\d{4,7}")


def strings(r):
    out = []
    for v in r.values():
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, list):
            out.extend(x for x in v if isinstance(x, str))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default=DEFAULT)
    ap.add_argument("--no-backup", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    rows = []
    with open(a.dataset, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    before = sum(1 for r in rows if r.get("cve_ids"))
    all_before = set()
    for r in rows:
        all_before |= set(r.get("cve_ids") or [])

    newly = 0
    new_cves = set()
    for r in rows:
        found = set(CVE_RE.findall(" ".join(strings(r))))
        existing = set(r.get("cve_ids") or [])
        merged = sorted(existing | found)
        add = set(merged) - existing
        if add:
            newly += 1
            new_cves |= add
        r["cve_ids"] = merged

    all_after = set()
    for r in rows:
        all_after |= set(r.get("cve_ids") or [])

    print("records with cve_ids: %d -> %d (of %d)" % (before, before + newly, len(rows)))
    print("new records gaining cve_ids: %d" % newly)
    print("new CVE ids discovered: %d %s" % (len(new_cves), sorted(new_cves)))
    print("total unique CVEs: %d -> %d" % (len(all_before), len(all_after)))

    if a.dry_run:
        print("DRY RUN — nothing written")
        return 0

    if not a.no_backup:
        bak = a.dataset + ".bak-%s" % time.strftime("%Y%m%d%H%M%S")
        shutil.copy2(a.dataset, bak)
        print("backup: %s" % bak)

    tmp = a.dataset + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, a.dataset)
    print("written: %s" % a.dataset)
    return 0


if __name__ == "__main__":
    sys.exit(main())