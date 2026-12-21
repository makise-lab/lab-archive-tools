#!/usr/bin/env python3
"""schema-lint.py - schema conformance report for incidents.jsonl (stdlib only).

Checks every record against the digest Step 2b schema field set
(date, category, title, actors, sector, countries, cve_ids, sources, summary):
  - presence + non-emptiness of required fields
  - type distribution per field (flags unexpected shapes, e.g. str vs list)
  - date format sanity (YYYY-MM-DD)
Read-only; informational; always exit 0.

Usage: python3 schema-lint.py [--json]
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "site" / "data" / "incidents.jsonl"
SCHEMA = ["date", "category", "title", "actors", "sector",
          "countries", "cve_ids", "sources", "summary"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def main() -> int:
    if not DATA.exists():
        print(f"MISSING {DATA}")
        return 0
    recs = [json.loads(l) for l in DATA.read_text().splitlines() if l.strip()]
    issues = []
    types = defaultdict(Counter)
    missing = Counter()
    for i, r in enumerate(recs):
        for f in SCHEMA:
            v = r.get(f, None)
            types[f][type(v).__name__] += 1
            empty = v is None or v == "" or v == [] or v == {}
            if empty:
                missing[f] += 1
                issues.append((i, f, "missing/empty"))
        d = r.get("date")
        if isinstance(d, str) and d and not DATE_RE.match(d):
            issues.append((i, "date", f"bad format {d!r}"))

    out = {"records": len(recs), "issues": len(issues)}
    if "--json" in sys.argv:
        print(json.dumps({"summary": out,
                          "missing": dict(missing),
                          "types": {k: dict(v) for k, v in types.items()},
                          "issues": [{"rec": i, "field": f, "why": w}
                                     for i, f, w in issues]}, indent=1))
        return 0
    print(f"records={len(recs)} issues={len(issues)}")
    for f in SCHEMA:
        if f in types:
            print(f"  {f:10s} types={dict(types[f])} missing={missing.get(f, 0)}")
    for i, f, w in issues[:40]:
        print(f"  rec[{i}] {f}: {w}")
    if len(issues) > 40:
        print(f"  ... and {len(issues) - 40} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())