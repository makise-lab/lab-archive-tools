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
  - v3.6 close detection: \\bclosed\\b OR (FINAL + DoD MET co-occur,
    case-insensitive); tokens split on whitespace AND semicolons
    (punctuation-join class, sidecar-open-audit residuals L1358/L1365).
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
# v3.8: memo-NOISE alternative refined (working-memory-tick-capacity step-2,
# 2027-01-02 10:2x CET): old 'memo#?\d.*' swallowed ENTIRE memoNN-slug project
# tokens (memo78-replay-scheduling, memo77-reductionism, memo29-hook-recensus,
# memo54-literature-addendum), losing their lifecycle events and misattributing
# them to 'multi-tick'. New rule keeps bare memo refs (memo#78, memo29) as
# noise but lets memoNN-<slug> tokens through to the PROJ_RE check.
# Scope-bounded: artifact-path tokens (state/memo78-step2-...json) carry '/'
# and never match PROJ_RE anyway; corpus scan shows all memoNN-slug tokens
# are genuine project tags (4 distinct, all in active_projects history).
NOISE = re.compile(r"^(step[- ]?\d.*|v\d.*|h\d.*|memo#?\d+(?![a-z0-9-]*-[a-z])|rc\d+.*|f\d+.*|menu[-/][a-e](/[a-e])?)$", re.I)
CLOSED_RE = re.compile(r"\bclosed\b", re.I)
# v3.6 close-phrasing-variant class (sidecar-open-audit residual L1365):
# 'drift-trajectory-archaeology FINAL / DoD MET' carried no 'closed' token.
# Rule requires FINAL and DoD MET to CO-OCCUR on the same line; corpus-wide
# scan 2026-12-30 13:0x: lines matching (FINAL & DoD MET, no 'closed') =
# exactly 1 (L1365) -> zero-collateral by construction. 'DoD MET' alone is
# NOT sufficient (L1182 energy-data-fallback mentions it mid-step-3).
CLOSED_VARIANT_RE = re.compile(r"\bFINAL\b.*\bDoD MET\b|\bDoD MET\b.*\bFINAL\b", re.I)
CLOSED_VARIANT2_RE = re.compile(r"\bclosure of (?:the )?DoD\b", re.I)  # v3.7: dup-rescan-120 L1116 'one-tick closure of DoD'; corpus scan: exactly 1 line
CLOSED_VARIANT3_RE = re.compile(r"\bLATE-RECORD\b.*\bFINAL\b|\bFINAL\b.*\bLATE-RECORD\b", re.I)  # v3.7: sector-country-matrix L1412 late record; corpus scan: exactly 1 line
SEEDED_RE = re.compile(r"\bseeded\b(?!\s*/)", re.I)
STEP_RE = re.compile(r"\bstep[- ]?(\d)\b", re.I)


def project_tags(what):
    """v3.5: ALL non-noise project tags on a line, in order, deduped.
    Old project_tag() returned only the FIRST tag - the Class A false-open
    mechanism (sidecar-open-audit 2026-12-30): a close line mentioning the
    real project after another tag lost its close event.
    v3.6: tokens are split on semicolons as well as whitespace - the
    punctuation-join class (sidecar-open-audit residual L1358):
    'project;national-exercise-cadence' is one whitespace token whose
    internal semicolon defeated PROJ_RE, losing the close event.
    Corpus-wide scan 2026-12-30 13:0x: exactly 1 line carries a
    semicolon-joined lowercase token, so the split is scope-bounded."""
    out = []
    for tok in re.split(r"[\s;]+", what):
        tok_clean = tok.strip(".,:;()[]'\"")
        if not tok_clean or NOISE.match(tok_clean):
            continue
        if PROJ_RE.match(tok_clean) and tok_clean not in out:
            out.append(tok_clean)
    return out


def project_tag(what):
    t = project_tags(what)
    return t[0] if t else None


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
    if cat.strip() == "policy":  # v3.7: standing-directive lines are
        return []                # meta-instructions, not lifecycle events
    evs = []
    tags = project_tags(what)  # v3.5: primary tag on events; ALL tags in 'mentions'
    # v3.7 category-column strip (class-b-reaudit false_seed_column class): on
    # 5-field lines the category column bleeds into what as its first segment;
    # when that segment is itself the first tag and stripping still leaves >=1
    # tag, the category was mistaken for the project (L835, L1285, L794/L808).
    # Conservative: never empties the tag list; never touches prose-first.
    if " | " in what:
        _first, _rest = what.split(" | ", 1)
        _f = _first.strip()
        if _f and " " not in _f and tags and tags[0] == _f:
            _rt = project_tags(_rest)
            if _rt:
                tags = _rt
    prim = tags[0] if tags else None
    others = tags[1:]
    if SEEDED_RE.search(what):
        evs.append(("seeded", what[:80]))
    for sm in STEP_RE.finditer(what):
        st = "shipped" if re.search(r"shipped", what[sm.start():sm.start() + 40], re.I) else \
             ("draft" if re.search(r"draft", what[sm.start():sm.start() + 40], re.I) else "ref")
        evs.append((f"step{sm.group(1)}", st))
    if (CLOSED_RE.search(what) or CLOSED_VARIANT_RE.search(what)
            or CLOSED_VARIANT2_RE.search(what) or CLOSED_VARIANT3_RE.search(what)):  # v3.6 variant; v3.7 variants
        evs.append(("closed", what[:80]))
    return [{"ts": ts, "line": lineno, "category": cat.strip(),
             "project": prim, "event": e, "detail": dd,
             **({"mentions": others} if others else {})} for e, dd in evs]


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
    """project -> {'seeded': [ts...], 'closed': [ts...]}
    v3.5 Class A fix: CLOSED events are credited to the primary tag AND to
    every tag in the line's 'mentions' (a close line names the real project
    after another tag -> the old first-tag-only rule lost the close).
    SEEDED stays primary-only: the word 'seeded' also occurs in meta-lines
    ('seed from menu', 'seeded<->closed pairing') which would otherwise
    credit every token on the line and flood the open list (tested: 452)."""
    by = defaultdict(lambda: {"seeded": [], "closed": []})
    for e in ev:
        if e["event"] not in ("seeded", "closed"):
            continue
        targets = {e["project"]} if e["project"] else set()
        if e["event"] == "closed":
            targets.update(e.get("mentions", []))
        for t in targets:
            by[t][e["event"]].append(e["ts"])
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