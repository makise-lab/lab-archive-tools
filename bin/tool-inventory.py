#!/usr/bin/env python3
"""tool-inventory.py — classify every bin tool by how it is reached (stdlib, read-only).

Classes (a tool may carry several tags; ORPHAN means none matched):
  BUILD    - invoked by build-archive.py as a subprocess path literal
  CRON     - referenced in a cron job prompt (jobs.json)
  REGISTRY - referenced by a prediction-registry entry check:/runbook
  MEMO     - cited in proposals/*.md or lab-notebook.md
  DOC      - self-documented only (docstring) and cited nowhere else

Usage: python3 tool-inventory.py [--json]
Exit 0 always (informational). No writes.
"""
import json, os, re, sys

BIN = os.path.expanduser("~/lab-archive/bin")
BASE = os.path.expanduser("~/lab-archive")
JOBS = os.path.expanduser("~/.hermes/cron/jobs.json")
NOTEBOOK = os.path.expanduser("~/lab-notebook.md")

def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""

def main():
    tools = sorted(f for f in os.listdir(BIN) if f.endswith(".py"))
    build_src = read(os.path.join(BIN, "build-archive.py"))
    jobs_src = read(JOBS)
    reg_src = read(os.path.join(BIN, "prediction-registry.py"))
    memo_src = ""
    prop = os.path.join(BASE, "proposals")
    if os.path.isdir(prop):
        for f in os.listdir(prop):
            if f.endswith(".md"):
                memo_src += read(os.path.join(prop, f))
    nb_src = read(NOTEBOOK)

    # BUILD: tool name appears as a quoted path literal in build-archive.py
    # (subprocess invocations use 'name.py' inside a string; bare comment mentions
    #  are rare — accept quoted occurrence only)
    build_quoted = set(re.findall(r"['\"]([a-z0-9-]+\.py)['\"]", build_src))

    rows = []
    orphans = []
    for t in tools:
        tags = []
        if t in build_quoted:
            tags.append("BUILD")
        if t in jobs_src:
            tags.append("CRON")
        if t != "prediction-registry.py" and t in reg_src:
            tags.append("REGISTRY")
        if t in memo_src or t in nb_src:
            tags.append("MEMO")
        rows.append((t, tags))
        if not tags:
            orphans.append(t)

    counts = {}
    for _, tags in rows:
        key = "+".join(tags) if tags else "ORPHAN"
        counts[key] = counts.get(key, 0) + 1

    if "--json" in sys.argv:
        print(json.dumps({"total": len(tools), "classes": counts,
                          "orphans": orphans,
                          "rows": {t: tags for t, tags in rows}}, indent=1))
        return 0

    print(f"tool-inventory: {len(tools)} tools in {BIN}")
    for k in sorted(counts, key=lambda x: (-counts[x], x)):
        print(f"  {k:24s} {counts[k]}")
    if orphans:
        print("ORPHANS (no build/cron/memo reference):")
        for t in orphans:
            print(f"  - {t}")
    else:
        print("ORPHANS: none")
    return 0

if __name__ == "__main__":
    sys.exit(main())