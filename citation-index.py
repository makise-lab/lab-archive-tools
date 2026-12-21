#!/usr/bin/env python3
"""citation-index.py — quantify cross-referencing (consolidation) of incident records.

incidents.jsonl records carry NO id field; every 'rec-NN' reference in the
notebook, proposals and site pages is positional (line number) and shifts on
append/reorder (backlog: stable record ids). This tool counts, per record
position, how many times it is cited across the lab's persistent artifacts:

  consolidated  >= 3 citations in distinct files  (durable trace)
  thin          1-2 citations                      (fragile trace)
  orphan        0 citations                        (un-consolidated trace)

Framing: memory-science consolidation (Milner 1965; McClelland/McNaughton/
O'Reilly 1995) — a trace's durability rises with re-referencing. Lab tie-in:
notebook 2026-12-18 12:01 (Ribot gradient = archive durability) and synthesis
memo #3 (names as unenforced identifiers).

Corpus scanned (read-only):
  ~/lab-notebook.md
  ~/lab-archive/proposals/*.md
  ~/lab-archive/site/decisions.html

Usage: citation-index.py [--json]
Exit: 0 ok, 2 corpus missing/empty.
"""
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / "lab-notebook.md"
PROPOSALS = HOME / "lab-archive" / "proposals"
DECISIONS = HOME / "lab-archive" / "site" / "decisions.html"
DATASET = HOME / ".hermes" / "cache" / "threat-dataset" / "incidents.jsonl"

REC_RE = re.compile(r"\brec-(\d+)\b")
CONSOLIDATED_MIN = 3


def corpus_files():
    files = []
    if NOTEBOOK.exists():
        files.append(NOTEBOOK)
    if PROPOSALS.is_dir():
        files.extend(sorted(PROPOSALS.glob("*.md")))
    if DECISIONS.exists():
        files.append(DECISIONS)
    return files


def main():
    as_json = "--json" in sys.argv
    files = corpus_files()
    if not files:
        print("citation-index: ERROR no corpus files found", file=sys.stderr)
        return 2

    # citations[pos] -> {file: count}
    citations = {}
    scanned = 0
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        scanned += 1
        for m in REC_RE.finditer(text):
            pos = int(m.group(1))
            citations.setdefault(pos, {})
            key = str(f)
            citations[pos][key] = citations[pos].get(key, 0) + 1

    total_recs = 0
    if DATASET.exists():
        total_recs = sum(1 for line in DATASET.open() if line.strip())

    consolidated, thin, orphan = [], [], []
    for pos in range(1, total_recs + 1):
        c = citations.get(pos, {})
        n_files = len(c)
        n_cites = sum(c.values())
        entry = {"pos": pos, "files": n_files, "cites": n_cites,
                 "where": sorted(Path(k).name for k in c)}
        if n_files >= CONSOLIDATED_MIN:
            consolidated.append(entry)
        elif n_files >= 1:
            thin.append(entry)
        else:
            orphan.append(entry)

    # references to positions beyond the dataset (stale/forward refs)
    ghost = sorted(p for p in citations if p > total_recs)

    if as_json:
        print(json.dumps({
            "scanned_files": scanned,
            "total_records": total_recs,
            "consolidated": len(consolidated),
            "thin": len(thin),
            "orphan": len(orphan),
            "orphan_positions": [e["pos"] for e in orphan],
            "consolidated_positions": [e["pos"] for e in consolidated],
            "ghost_positions": ghost,
        }, indent=1))
    else:
        print(f"citation-index: {scanned} files scanned, {total_recs} records")
        print(f"  consolidated (>={CONSOLIDATED_MIN} files): {len(consolidated)}")
        for e in consolidated:
            print(f"    rec-{e['pos']}: {e['files']} files / {e['cites']} cites")
        print(f"  thin (1-2 files): {len(thin)}")
        for e in thin:
            print(f"    rec-{e['pos']}: {e['where']}")
        print(f"  orphan (0 refs): {len(orphan)}")
        if ghost:
            print(f"  ghost refs (pos > {total_recs}): {ghost}")
    return 0


if __name__ == "__main__":
    sys.exit(main())