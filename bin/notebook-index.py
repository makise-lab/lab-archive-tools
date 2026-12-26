#!/usr/bin/env python3
"""notebook-index.py — persistent search index for lab-notebook.md.

Origin: every tick's anti-thrash step re-derives lab history via tail/grep.
This tool parses the notebook's log-line format into a durable index
(state/notebook-index.json) and answers queries without re-scanning prose:

  --tag TAG        lines whose 'what' field mentions TAG (word-boundary)
  --category CAT   exact category field match (case-insensitive)
  --since DATE     YYYY-MM-DD inclusive lower bound
  --grep PAT       case-insensitive regex over the full line
  --stats          index summary (counts by category/date-range)
  --rebuild        force re-parse (default: incremental on mtime+size)

Parser is deliberately lenient: notebook-lint documents ~49% of lines
resisting canonical parse; unmatched lines are indexed as 'unparsed'
with line number + first 80 chars so full-text --grep still finds them.

Exit codes: 0 ok, 2 bad usage. Read-only on the notebook; writes only
state/notebook-index.json (atomic tmp+replace).
"""
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import date

LAB = os.path.expanduser("~/lab-archive")
NB = os.path.expanduser("~/lab-notebook.md")
IDX = os.path.join(LAB, "state", "notebook-index.json")

HEAD_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})\s+(?P<time>\d{2}:\d{2}(?::\d{2})?)\s+\S+\s*\|\s*"
    r"(?P<source>[^|]+?)\s*\|\s*(?P<category>[^|]+?)\s*\|\s*(?P<rest>.*)$"
)


def parse_line(lineno, line):
    """Return an index entry for one notebook line (lenient).

    Canonical format (STEP 3): '<date> <time> CET | <source> | <category>
    | <what> | <rationale>' — 4 pipes. 'what' itself may contain pipes
    (project tags, SHIPPED+CLOSED annotations), so rationale is the text
    after the LAST ' | ' only when the line has exactly the canonical
    field count; otherwise what=rest and rationale=''.
    """
    line = line.rstrip("\n")
    m = HEAD_RE.match(line)
    if m:
        rest = m.group("rest")
        parts = rest.split(" | ")
        if len(parts) >= 2:
            # conservative: what = all but last pipe-segment, rationale = last
            what = " | ".join(parts[:-1]).strip()
            rationale = parts[-1].strip()
        else:
            what, rationale = rest.strip(), ""
        return {
            "line": lineno,
            "date": m.group("date"),
            "time": m.group("time"),
            "source": m.group("source").strip().lower(),
            "category": m.group("category").strip().lower(),
            "what": what,
            "rationale": rationale,
            "parsed": True,
        }
    stripped = line.strip()
    if not stripped:
        return None
    return {
        "line": lineno,
        "date": None,
        "time": None,
        "category": "unparsed",
        "what": stripped[:80],
        "rationale": "",
        "parsed": False,
    }


def build(force=False):
    st = os.stat(NB)
    meta = {"nb_size": st.st_size, "nb_mtime": int(st.st_mtime)}
    if os.path.exists(IDX) and not force:
        try:
            with open(IDX, encoding="utf-8") as f:
                old = json.load(f)
            if old.get("source", {}) == meta:
                return old, False
        except Exception:
            pass
    entries = []
    with open(NB, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            e = parse_line(i, line)
            if e is not None:
                entries.append(e)
    idx = {
        "source": meta,
        "built_at": date.today().isoformat(),
        "entries": entries,
    }
    os.makedirs(os.path.dirname(IDX), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(IDX), prefix=".nbidx-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False)
    os.replace(tmp, IDX)
    return idx, True


def load():
    with open(IDX, encoding="utf-8") as f:
        return json.load(f)


def fmt(e):
    d = e["date"] or "????-??-??"
    t = e["time"] or "??:??"
    return "L%d %s %s [%s] %s" % (e["line"], d, t, e["category"], e["what"][:160])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag")
    ap.add_argument("--category")
    ap.add_argument("--since")
    ap.add_argument("--grep")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--summary", action="store_true",
                    help="single info line for build wiring (non-fatal pattern)")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--limit", type=int, default=20)
    a = ap.parse_args()

    idx, rebuilt = build(force=a.rebuild)
    entries = idx["entries"]

    if a.summary:
        # single line for build-archive.py info wiring (ledger-census pattern,
        # notebook-index STEP2 2026-12-26): makes index staleness hourly-visible
        parsed = sum(1 for e in entries if e["parsed"])
        dates = sorted(e["date"] for e in entries if e["date"])
        rng = "%s..%s" % (dates[0], dates[-1]) if dates else "n/a"
        print("notebook-index: %d entries (%d parsed, %d unparsed), %s, rebuilt=%s"
              % (len(entries), parsed, len(entries) - parsed, rng, rebuilt))
        return 0

    if a.stats:
        parsed = [e for e in entries if e["parsed"]]
        cats = {}
        for e in parsed:
            cats[e["category"]] = cats.get(e["category"], 0) + 1
        dates = sorted(e["date"] for e in parsed if e["date"])
        print("index: %d entries (%d parsed, %d unparsed), rebuilt=%s"
              % (len(entries), len(parsed), len(entries) - len(parsed), rebuilt))
        if dates:
            print("date range: %s .. %s" % (dates[0], dates[-1]))
        for c, n in sorted(cats.items(), key=lambda x: -x[1]):
            print("  %-28s %d" % (c, n))
        return 0

    if not (a.tag or a.category or a.since or a.grep):
        print("usage: --tag TAG | --category CAT | --since DATE | --grep PAT | --stats")
        return 2

    sel = entries
    if a.category:
        sel = [e for e in sel if e["category"] == a.category.lower()]
    if a.since:
        sel = [e for e in sel if (e["date"] or "") >= a.since]
    if a.tag:
        pat = re.compile(r"(?<![\w-])" + re.escape(a.tag) + r"(?![\w-])", re.I)
        sel = [e for e in sel if pat.search(e["what"]) or pat.search(e["rationale"])]
    if a.grep:
        pat = re.compile(a.grep, re.I)
        sel = [e for e in sel if pat.search(json.dumps(e, ensure_ascii=False))]

    sel = sorted(sel, key=lambda e: (e["date"] or "", e["time"] or "", e["line"]))
    print("match: %d (showing last %d)" % (len(sel), min(a.limit, len(sel))))
    for e in sel[-a.limit:]:
        print(fmt(e))
    return 0


if __name__ == "__main__":
    sys.exit(main())