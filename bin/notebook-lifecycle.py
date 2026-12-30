#!/usr/bin/env python3
"""notebook-lifecycle.py — durable relational sidecar over lab-notebook.md.

Extracts project lifecycle events (SEEDED / STEPN / CLOSED) from the
notebook, pairs seeded<->closed per project tag, and answers lifecycle
queries without re-scanning prose. Promoted from the v2 hardened
extractor (scratch/lifecycle_extract.py, 11:0x coverage 6/6 rc0).

Modes:
  --extract            extract events -> state/notebook-lifecycle.jsonl
                       (derived state, rebuildable; overwrite is safe)
  --open               projects with a seeded event and no later closed
                       event (seed-missing tolerated: only pairs w/ seed)
  --closed-since DATE  closed events with ts date >= DATE (YYYY-MM-DD)
  --duration-stats     for paired projects: first-seed -> last-closed
                       duration; prints median/min/max + per-project rows
  --json               with --open/--closed-since: emit JSON array

Conventions:
  - Timestamps 'HH:Mx' approximate-minute stamps parse as HH:M0.
  - A project is 'paired' when >=1 seeded AND >=1 closed event exist;
    duration uses FIRST seeded -> LAST closed (same-tick projects emit
    closed-only and are excluded from duration stats, documented).
  - rc0 ok, rc1 coverage/verification failure, rc2 bad input.
"""
import json, os, re, statistics, sys
from collections import defaultdict
from datetime import date

NOTEBOOK = "/home/makise/lab-notebook.md"
SIDECAR = "/home/makise/lab-archive/state/notebook-lifecycle.jsonl"

LINE_RE = re.compile(r"^-?\s*(\d{4}-\d{2}-\d{2}) (\d{2}:\d{1,2}[xX]?)\s+(?:CET|UTC) \| ([^|]+) \| (.*)$")
PROJ_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)+$")
# v3.4: menu tokens (menu-a..e, menu-c/a) added to NOISE - old-format notebook
# lines carry the menu letter in the category position; without this, project_tag
# returned 'menu-b'/'menu-c' as the project and swallowed the real project's
# close events (sidecar-open-audit finding, 2026-12-30 11:4x: 19/20 'open' entries
# were false opens; ci-core-aggregate-sources' PROJECT CLOSED line hid under menu-b).
NOISE = re.compile(r"^(step[- ]?\d.*|v\d.*|h\d.*|memo#?\d.*|rc\d+.*|f\d+.*|menu[-/][a-e](/[a-e])?)$", re.I)
CLOSED_RE = re.compile(r"\bclosed\b", re.I)
SEEDED_RE = re.compile(r"\bseeded\b", re.I)
STEP_RE = re.compile(r"\bstep[- ]?(\d)\b", re.I)


def project_tag(what):
    for tok in what.split():
        tok_clean = tok.strip(".,:;()[]'\"")
        if not tok_clean or NOISE.match(tok_clean):
            continue
        if PROJ_RE.match(tok_clean):
            return tok_clean
    return None


def parse_ts(ts, line_no):
    """Return date object or None; approximate minutes ('14:5x') -> :M0."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{1,2})", ts.replace("x", "0").replace("X", "0"))
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    try:
        return date(y, mo, d)
    except ValueError:
        return None


def events_from_line(lineno, raw):
    m = LINE_RE.match(raw)
    if not m:
        return []
    d, hhmm, cat, what = m.groups()
    ts = f"{d} {hhmm}"
    evs = []
    proj = project_tag(what)
    if SEEDED_RE.search(what):
        evs.append(("seeded", what[:80]))
    for sm in STEP_RE.finditer(what):
        st = "shipped" if re.search(r"shipped", what[sm.start():sm.start() + 40], re.I) else \
             ("draft" if re.search(r"draft", what[sm.start():sm.start() + 40], re.I) else "ref")
        evs.append((f"step{sm.group(1)}", st))
    if CLOSED_RE.search(what):
        evs.append(("closed", what[:80]))
    return [{"ts": ts, "line": lineno, "category": cat.strip(),
             "project": proj, "event": e, "detail": dd} for e, dd in evs]


def extract(notebook=NOTEBOOK):
    out, nlines, unparsed = [], 0, 0
    with open(notebook, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            raw = raw.rstrip("\n")
            if not raw.strip():
                continue
            nlines += 1
            if not LINE_RE.match(raw):
                unparsed += 1
            out.extend(events_from_line(i, raw))
    return out, nlines, unparsed


def load_sidecar(path=SIDECAR):
    if not os.path.exists(path):
        return None
    ev = []
    with open(path, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev.append(json.loads(raw))
            except json.JSONDecodeError:
                raise ValueError(f"bad JSON line {i}: {raw[:60]}")
    return ev


def do_extract():
    ev, nlines, unparsed = extract()
    tmp = SIDECAR + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for e in ev:
            f.write(json.dumps(e) + "\n")
    os.replace(tmp, SIDECAR)
    kinds = defaultdict(int)
    for e in ev:
        kinds[e["event"] if e["event"] in ("seeded", "closed") else "stepN"] += 1
    print(f"lines={nlines} unparsed={unparsed} events={len(ev)} -> {SIDECAR}")
    print("by event:", dict(kinds))
    print("no-project events:", sum(1 for e in ev if e["project"] is None))
    return 0


def pair_projects(ev):
    """project -> {'seeded': [ts...], 'closed': [ts...]}"""
    by = defaultdict(lambda: {"seeded": [], "closed": []})
    for e in ev:
        if e["project"] and e["event"] in ("seeded", "closed"):
            by[e["project"]][e["event"]].append(e["ts"])
    return dict(by)


def do_open(as_json=False):
    ev = load_sidecar()
    if ev is None:
        print("no sidecar; run --extract first", file=sys.stderr)
        return 2
    by = pair_projects(ev)
    open_projects = sorted(p for p, d in by.items() if d["seeded"] and not d["closed"])
    if as_json:
        print(json.dumps(open_projects))
    else:
        print(f"open (seeded, no closed event): {len(open_projects)}")
        for p in open_projects:
            print(f"  {p} (seeded {by[p]['seeded'][0]})")
    return 0


def do_closed_since(d, as_json=False):
    ev = load_sidecar()
    if ev is None:
        print("no sidecar; run --extract first", file=sys.stderr)
        return 2
    ref = date.fromisoformat(d)
    hits = [e for e in ev if e["event"] == "closed" and (pd := parse_ts(e["ts"], e["line"])) and pd >= ref]
    hits.sort(key=lambda e: e["ts"])
    if as_json:
        print(json.dumps(hits, indent=1))
    else:
        print(f"closed since {d}: {len(hits)} events")
        for e in hits:
            print(f"  {e['ts']} L{e['line']} {e['project'] or '?'} :: {e['detail'][:70]}")
    return 0


def do_duration_stats():
    ev = load_sidecar()
    if ev is None:
        print("no sidecar; run --extract first", file=sys.stderr)
        return 2
    by = pair_projects(ev)
    durs = []
    rows = []
    for p, d in sorted(by.items()):
        if not (d["seeded"] and d["closed"]):
            continue
        t0, t1 = parse_ts(d["seeded"][0], None), parse_ts(d["closed"][-1], None)
        if t0 is None or t1 is None:
            continue
        n = (t1 - t0).days
        durs.append(n)
        rows.append((p, n, d["seeded"][0], d["closed"][-1]))
    if not durs:
        print("no paired projects with parseable timestamps")
        return 1
    med = statistics.median(durs)
    print(f"paired projects (seeded+closed): {len(durs)}")
    print(f"seed->close duration days: median={med} min={min(durs)} max={max(durs)}")
    for p, n, a, b in rows:
        print(f"  {p:40s} {n:4d}d  ({a} -> {b})")
    return 0


def do_coverage():
    """step-1 gate re-run: 6 known closed projects must appear as closed."""
    ev = load_sidecar()
    if ev is None:
        ev, _, _ = extract()
    closed = {e["project"] for e in ev if e["event"] == "closed"}
    known = ["ledger-2mb-prebuild", "title-axis-census", "tick-activity-archaeology",
             "readout-cessation-synthesis", "corpus-trend-instrument", "hook-anchor-check"]
    ok = 0
    for k in known:
        hit = k in closed
        ok += hit
        print(f"  coverage {k}: closed={hit}")
    print(f"COVERAGE {ok}/6 -> {'rc0' if ok == 6 else 'rc1'}")
    return 0 if ok == 6 else 1


def main():
    args = sys.argv[1:]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    try:
        if not args or args[0] == "--extract":
            return do_extract()
        if args[0] == "--open":
            return do_open(as_json)
        if args[0] == "--closed-since":
            if len(args) < 2:
                print("usage: --closed-since YYYY-MM-DD", file=sys.stderr)
                return 2
            return do_closed_since(args[1], as_json)
        if args[0] == "--duration-stats":
            return do_duration_stats()
        if args[0] == "--coverage":
            return do_coverage()
        print(f"unknown mode: {args[0]}", file=sys.stderr)
        return 2
    except (ValueError, FileNotFoundError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())