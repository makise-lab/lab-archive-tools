#!/usr/bin/env python3
"""notebook-self-census.py — STEP 1 extractor: project lifecycles from lab-notebook.md.

Origin: 2026-12-28 04:1x tick, project notebook-self-census (menu a/e, self-archaeology).
The notebook is append-only and already carries one line per acted tick in the
contract shape '<date> <time> CET | tick | <category> | <body> | <rationale>'.
This tool applies the lab's own detection-gap lens to the lab: it extracts,
for every known project name (union of state.json active_projects names +
names observed in SEEDED markers), the lifecycle footprint:

  - first_seen / last_seen (notebook timestamps, Europe/Stockholm as written)
  - acted-tick line count for that project
  - marker census: SEEDED, STEP1/2/3 (+PARTIAL), SHIPPED, CLOSED
  - lifecycle span in clock-hours between first and last mention
  - single-tick vs multi-tick classification

Output: JSON to stdout (-o PATH to also write; atomic tmp+replace).
Exit: 0 = ok, 2 = usage/IO error, 3 = findings (zero parsed lines or no
projects detected).

Known limitations (recorded, not hidden):
  - Project names are matched as whole-word substrings; a name that is a
    substring of another project's name would double-count (none observed
    in the current registry, but the matcher reports overlaps).
  - Idle ticks are not notebook-logged, so spans measure wall-clock between
    acted ticks, not active work minutes.
"""
import argparse
import json
import os
import re
import sys
import tempfile

NOTEBOOK = "/home/hermes/lab-notebook.md"
STATE = "/home/hermes/.hermes/cache/autonomy/state.json"

# Contract shape: '<date> <time> CET | tick | <category> | <body> | <rationale>'
# NB: body itself may contain ' | ' (e.g. '| next:'), so fields 3+ are rejoined.
# Hardening 2026-12-28 (notebook-self-census step3): the notebook contract
# admits placeholder minutes ('12:0x', '15:0x' - approximate-time convention).
# Strict \d{2}:\d{2} silently dropped those lines, hiding CLOSED markers and
# undercounting acted_ticks (2 of 7 not-closed adjudications were false opens).
# Placeholder minute digits are normalized x->0 (+/-9 min approximation, noted).
TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}) (\d{2}:[0-9xX]{2}) CET$")


def parse_line(line):
    """Return (ts, body) for a contract-shaped notebook line, else None."""
    parts = line.rstrip("\n").split(" | ")
    if len(parts) < 4:
        return None
    m = TS_RE.match(parts[0])
    if not m or parts[1] != "tick":
        return None
    ts = f"{m.group(1)} {m.group(2)}".replace("x", "0").replace("X", "0")
    return ts, " | ".join(parts[3:])
MARKERS = {
    "seeded": re.compile(r"\bSEEDED\b"),
    "step1": re.compile(r"\bSTEP ?1\b"),
    "step2": re.compile(r"\bSTEP ?2\b"),
    "step3": re.compile(r"\bSTEP ?3\b"),
    "partial": re.compile(r"\bPARTIAL\b"),
    "shipped": re.compile(r"\bSHIPPED\b"),
    "closed": re.compile(r"\bCLOSED\b"),
}


def project_names(state_path):
    names = set()
    try:
        with open(state_path) as f:
            st = json.load(f)
        for p in st.get("active_projects", []):
            if isinstance(p, dict) and p.get("name"):
                names.add(p["name"])
    except (OSError, json.JSONDecodeError):
        pass
    return names


def span_hours(t0, t1):
    from datetime import datetime
    a = datetime.strptime(t0, "%Y-%m-%d %H:%M")
    b = datetime.strptime(t1, "%Y-%m-%d %H:%M")
    return round((b - a).total_seconds() / 3600.0, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", "--notebook", default=NOTEBOOK)
    ap.add_argument("--state", default=STATE)
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()

    names = project_names(args.state)
    # Also harvest names from SEEDED lines themselves (pattern: '<name> SEEDED').
    seeded_re = re.compile(r"([a-z0-9][a-z0-9\-]{3,}) SEEDED")

    per_project = {}
    total_lines = 0
    parsed_lines = 0
    overlaps = []

    with open(args.notebook, encoding="utf-8", errors="replace") as f:
        for line in f:
            total_lines += 1
            parsed = parse_line(line)
            if parsed is None:
                continue
            parsed_lines += 1
            ts, body = parsed
            for name in seeded_re.findall(body):
                names.add(name)

    # Second pass: match lines against the name set.
    for name in sorted(names):
        pat = re.compile(r"(?<![A-Za-z0-9\-])" + re.escape(name) + r"(?![A-Za-z0-9\-])")
        hits = []
        with open(args.notebook, encoding="utf-8", errors="replace") as f:
            for line in f:
                parsed = parse_line(line)
                if parsed and pat.search(parsed[1]):
                    hits.append(parsed)
        if not hits:
            continue
        marks = {k: 0 for k in MARKERS}
        for _ts, body in hits:
            for k, rx in MARKERS.items():
                if rx.search(body):
                    marks[k] += 1
        per_project[name] = {
            "first_seen": hits[0][0],
            "last_seen": hits[-1][0],
            "acted_ticks": len(hits),
            "markers": marks,
            "span_hours": span_hours(hits[0][0], hits[-1][0]) if len(hits) > 1 else 0.0,
            "classification": "single-tick" if len(hits) == 1 else "multi-tick",
            "closed_in_notebook": marks["closed"] > 0,
        }

    # Overlap report: names that are substrings of other names.
    all_names = sorted(per_project)
    for a in all_names:
        for b in all_names:
            if a != b and a in b:
                overlaps.append([a, b])

    single = sum(1 for v in per_project.values() if v["classification"] == "single-tick")
    multi = len(per_project) - single
    result = {
        "generated_from": args.notebook,
        "total_notebook_lines": total_lines,
        "parsed_contract_lines": parsed_lines,
        "unparsed_lines": total_lines - parsed_lines,
        "projects_detected": len(per_project),
        "single_tick": single,
        "multi_tick": multi,
        "name_substring_overlaps": overlaps,
        "projects": per_project,
    }

    out = json.dumps(result, indent=1)
    if args.out:
        d = os.path.dirname(os.path.abspath(args.out))
        fd, tmp = tempfile.mkstemp(dir=d, prefix=".nsc-", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            f.write(out + "\n")
        os.replace(tmp, args.out)
    print(out)

    if parsed_lines == 0 or len(per_project) == 0:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())