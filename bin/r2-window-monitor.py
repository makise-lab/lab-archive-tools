#!/usr/bin/env python3
"""r2-window-monitor.py - step-3 observation instrument for r2-delayed-control-design.

W1 window: 2027-01-02 04:45 CET .. 2027-01-30 04:45 CET (pre-registered, step-2 artifact).
Scans lab-notebook.md for lines timestamped at/after W1_OPEN, classifies each per the
FROZEN r1 step-2 taxonomy (assignment rule R1):
  EXECUTION = explicit append/addendum event with target + content
  MENTION   = addendum/append word in other context
EXECUTION carrying new evidence -> T instance; MENTION-only -> C instance (per R1).
Target memo resolved via the frozen memo->file map (step-2 artifact).

Delta-readiness per instance (delta_rule): >=24h elapsed AND >=1 gated build
(build-history.jsonl entry) after the event timestamp before outcome read.

READ-ONLY except its own artifact write (state/r2-window-monitor-<date>.json, tmp+replace).
Exit: 0 = ran (events may be 0), 2 = input error.

Baseline (R4): C-pool derived surfaces snapshotted at state/r2-window-baseline-2027-01-02.json
(sha256 + mtime per file); C-pool files modified after W1_OPEN are flagged for adjudication.
"""
import json, os, re, sys, hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / "lab-notebook.md"
BUILD_HISTORY = HOME / "lab-archive" / "state" / "build-history.jsonl"
STATE = HOME / "lab-archive" / "state"
CEST = timezone(timedelta(hours=1))

W1_OPEN = datetime(2027, 1, 2, 4, 45, tzinfo=CEST)
W1_CLOSE = datetime(2027, 1, 30, 4, 45, tzinfo=CEST)

# Frozen memo->file map (step-2 artifact; index synthesis-series-index-2026-12-18.md)
MEMO_FILES = {
    29: "instrument-artifact-lineage-2026-12-27.md",
    31: "enforcement-chain-synthesis-2026-12-27.md",
    56: "consolidation-bridge-memo-2026-12-30.md",
    67: "synthesis-grandmother-cell-identity-2026-12-31.md",
    73: "ebbinghaus-savings-decay-2027-01-01.md",
    74: "spacing-effect-lit-2027-01-01.md",
    75: "split-brain-interpreter-2027-01-01.md",
}
T_POOL = {31: "T1", 73: "T2", 74: "T3"}
C_POOL = {56, 29, 67, 75}

TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) CET")
ADDENDUM_RE = re.compile(r"addendum|append|APPENDED|appended", re.I)
# EXECUTION marker: an explicit append event - an append/add verb must be present
# near the addendum/append mention (2027-01-02 dogfood fix: loose proximity regex
# misclassified "see memo#29 addendum convention" as EXECUTION)
EXEC_RE = re.compile(
    r"(addendum|append(?:ed|ing)?)[\s\w]{0,40}?(appended|added|applied)"
    r"|(appended|added)[\s\w]{0,40}?addendum"
    r"|(addendum|append)[\s\w]{0,30}?to\s+(memo#?\d+|proposals/[\w.-]+\.md)"
    r"|addendum\s+(appended|added)\b",
    re.I,
)


def parse_ts(line):
    m = TS_RE.match(line)
    if not m:
        return None
    try:
        return datetime.strptime(f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M").replace(tzinfo=CEST)
    except ValueError:
        return None


def resolve_memo(line):
    m = re.search(r"memo#?(\d+)", line)
    if m:
        return int(m.group(1))
    for n, f in MEMO_FILES.items():
        if f.replace(".md", "") in line:
            return n
    return None


def main():
    if not NOTEBOOK.exists():
        print("ERROR: notebook missing", file=sys.stderr); return 2
    lines = NOTEBOOK.read_text(errors="replace").splitlines()

    builds = []
    if BUILD_HISTORY.exists():
        for ln in BUILD_HISTORY.read_text(errors="replace").splitlines():
            try:
                ts = json.loads(ln).get("ts", "")
                # build-history ts is UTC 'YYYY-MM-DD HH:MM UTC'
                builds.append(datetime.strptime(ts, "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc))
            except (ValueError, json.JSONDecodeError):
                pass

    events = []
    for i, line in enumerate(lines, 1):
        ts = parse_ts(line)
        if ts is None or ts < W1_OPEN or ts > W1_CLOSE:
            continue
        if not ADDENDUM_RE.search(line):
            continue
        is_exec = bool(EXEC_RE.search(line))
        memo = resolve_memo(line)
        arm = None
        if is_exec:
            if memo in T_POOL:
                arm = "T"
            elif memo:
                arm = "EXEC-outside-T-pool"  # R1: adjudicate evidence-bearingness at read time
            else:
                arm = "EXEC-unresolved"      # step-2 rule: state-artifact targets, adjudicate
        else:
            arm = "C"
        # delta readiness
        elapsed = (datetime.now(CEST) - ts) >= timedelta(hours=24)
        n_builds_after = sum(1 for b in builds if b > ts.astimezone(timezone.utc))
        events.append({
            "line": i, "ts": ts.strftime("%Y-%m-%d %H:%M"),
            "class": "EXECUTION" if is_exec else "MENTION",
            "memo": memo, "arm": arm,
            "delta_ready": bool(elapsed and n_builds_after >= 1),
            "hours_elapsed": round((datetime.now(CEST) - ts).total_seconds() / 3600, 1),
            "builds_after": n_builds_after,
            "excerpt": line[:180],
        })

    t_n = sum(1 for e in events if e["arm"] == "T")
    c_n = sum(1 for e in events if e["arm"] == "C")
    # baseline flag: C-pool files modified after W1_OPEN?
    baseline_flags = []
    for n in sorted(C_POOL):
        p = HOME / "lab-archive" / "proposals" / MEMO_FILES[n]
        if p.exists():
            mt = datetime.fromtimestamp(p.stat().st_mtime, tz=CEST)
            if mt > W1_OPEN:
                baseline_flags.append({"memo": n, "file": MEMO_FILES[n],
                                        "mtime": mt.strftime("%Y-%m-%d %H:%M"),
                                        "note": "modified after W1_OPEN - adjudicate vs baseline"})

    out = {
        "project": "r2-delayed-control-design", "step": "step-3-window-monitor",
        "ts": datetime.now(CEST).strftime("%Y-%m-%d %H:%M CET"),
        "window": {"W1_open": str(W1_OPEN), "W1_close": str(W1_CLOSE)},
        "notebook_lines_scanned": len(lines),
        "events_in_window": len(events),
        "T_instances": t_n, "C_instances": c_n,
        "power_rule": "n<10 UNDER-POWERED per H76-1 pre-registration (frozen)",
        "delta_ready_instances": [e["line"] for e in events if e["delta_ready"]],
        "baseline_flags": baseline_flags,
        "events": events,
        "next": ("T1 = R1C-RECHECK dated 2027-01-04 (registry); re-run this monitor at/after "
                 "each scheduled natural event and at delta; verdict at W1 close per R5"),
    }
    dest = STATE / f"r2-window-monitor-{datetime.now(CEST).strftime('%Y-%m-%d')}.json"
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, indent=1))
    os.replace(tmp, dest)
    print(f"W1 window {W1_OPEN:%m-%d %H:%M}..{W1_CLOSE:%m-%d}: {len(events)} addendum-classified lines "
          f"(T={t_n}, C={c_n}), delta-ready={len(out['delta_ready_instances'])}, "
          f"baseline-flags={len(baseline_flags)}; artifact {dest.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())