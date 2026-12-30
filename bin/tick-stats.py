#!/usr/bin/env python3
"""tick-stats.py - operational archaeology on the lab's own notebook (menu-a).

Parses lab-notebook.md tick lines ('YYYY-MM-DD HH:MM CET | tick | <cat> | ...')
as a dataset and reports:
  - daily tick counts (throughput), with weekday labels and zero-day gaps
  - category distribution (top N; menu-* prefixes reported raw)
  - project lifecycle: SEEDED vs CLOSED token counts and per-project
    seed->close cycle time where both tokens name the same project
  - idle streaks: longest run of zero-tick days inside the active window

Usage: tick-stats.py [--json] [--notebook PATH] [--top N]
Exit codes: 0 = OK, 2 = input error. Stdlib only.
"""
import json, sys, os, re, argparse
from collections import Counter, defaultdict
from datetime import datetime, date

DEFAULT = os.path.expanduser("/home/hermes/lab-notebook.md")

LINE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2}) (?P<time>\d{2}:\d{2}) CET \| tick \| (?P<cat>[^|]+?) \| (?P<body>.*)$"
)
PROJ_RE = re.compile(r"(?:project|projects) ([a-z0-9][a-z0-9-]{2,})")
SEED_RE = re.compile(r"\bSEEDED\b")
CLOSE_RE = re.compile(r"\bCLOSED\b")


def load(path):
    try:
        fh = open(path, encoding="utf-8", errors="replace")
    except OSError as e:
        print(f"tick-stats: INPUT ERROR: {e}", file=sys.stderr)
        sys.exit(2)
    rows = []
    malformed = 0
    with fh as f:
        for i, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if " CET | tick | " not in line:
                continue
            m = LINE_RE.match(line)
            if not m:
                malformed += 1
                continue
            try:
                d = date.fromisoformat(m.group("date"))
            except ValueError:
                malformed += 1
                continue
            rows.append({
                "line": i,
                "date": d,
                "time": m.group("time"),
                "cat": m.group("cat").strip(),
                "body": m.group("body"),
            })
    if not rows:
        print("tick-stats: INPUT ERROR: no tick lines found", file=sys.stderr)
        sys.exit(2)
    return rows, malformed


def analyze(rows, malformed, top):
    per_day = Counter()
    cats = Counter()
    seeded = {}   # proj -> first seed date
    closed = {}   # proj -> first close date
    for r in rows:
        per_day[r["date"]] += 1
        cats[r["cat"]] += 1
        projs = set(PROJ_RE.findall(r["body"]))
        for p in projs:
            if SEED_RE.search(r["body"]) and p not in seeded:
                seeded[p] = r["date"]
            if CLOSE_RE.search(r["body"]) and p not in closed:
                closed[p] = r["date"]

    days = sorted(per_day)
    start, end = days[0], days[-1]
    # idle streaks: zero-tick days inside [start, end]
    streaks = []
    cur = []
    d = start
    from datetime import timedelta
    while d <= end:
        if d not in per_day:
            cur.append(d)
        elif cur:
            streaks.append(cur)
            cur = []
        d += timedelta(days=1)
    if cur:
        streaks.append(cur)
    longest = max(streaks, key=len) if streaks else []

    cycles = []
    for p in sorted(set(seeded) & set(closed)):
        if closed[p] >= seeded[p]:
            cycles.append({"project": p, "seed": str(seeded[p]),
                           "close": str(closed[p]),
                           "days": (closed[p] - seeded[p]).days})
    cycles.sort(key=lambda c: -c["days"])

    return {
        "n_tick_lines": len(rows),
        "malformed_tick_lines": malformed,
        "window": {"start": str(start), "end": str(end),
                   "span_days": (end - start).days + 1},
        "daily": [{"date": str(d), "weekday": d.strftime("%a"),
                   "count": per_day[d]} for d in days],
        "zero_days_in_window": [str(d) for d in
                                (start + timedelta(days=i)
                                 for i in range((end - start).days + 1))
                                if d not in per_day],
        "categories_top": [{"cat": c, "n": n} for c, n in cats.most_common(top)],
        "n_categories": len(cats),
        "project_lifecycle": {
            "seeded_projects": len(seeded),
            "closed_projects": len(closed),
            "seed_and_close_pairs": len(cycles),
            "longest_cycles": cycles[:5],
        },
        "idle_streaks": {
            "count": len(streaks),
            "longest_days": len(longest),
            "longest_window": [str(x) for x in (longest[:1] + longest[-1:])] if longest else [],
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--notebook", default=DEFAULT)
    ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()
    rows, malformed = load(a.notebook)
    out = analyze(rows, malformed, a.top)
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        w = out["window"]
        print(f"tick lines: {out['n_tick_lines']} (malformed skipped: {out['malformed_tick_lines']})")
        print(f"window: {w['start']} .. {w['end']} ({w['span_days']} days)")
        print("daily counts:")
        for d in out["daily"]:
            print(f"  {d['date']} {d['weekday']} {d['count']:3d} {'#' * min(d['count'], 60)}")
        print(f"zero-days in window ({len(out['zero_days_in_window'])}): "
              + ", ".join(out["zero_days_in_window"][:10]))
        print(f"categories ({out['n_categories']} distinct), top {a.top}:")
        for c in out["categories_top"]:
            print(f"  {c['n']:4d}  {c['cat']}")
        lc = out["project_lifecycle"]
        print(f"projects: seeded={lc['seeded_projects']} closed={lc['closed_projects']} "
              f"paired={lc['seed_and_close_pairs']}")
        for c in lc["longest_cycles"]:
            print(f"  longest cycle: {c['project']} {c['seed']} -> {c['close']} ({c['days']}d)")
        ist = out["idle_streaks"]
        print(f"idle streaks: {ist['count']} (longest {ist['longest_days']}d"
              + (f" {ist['longest_window'][0]}..{ist['longest_window'][-1]}" if ist['longest_window'] else "")
              + ")")
    sys.exit(0)


if __name__ == "__main__":
    main()