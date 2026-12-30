#!/usr/bin/env python3
"""year-window-audit.py - re-runnable date-literal audit for the year boundary.

Project: year-boundary-window-audit (step-2), 2026-12-30.

Scans every *.py under ~/lab-archive/bin for date literals (YYYY-MM-DD and
YYYY-MM), classifies each hit, and alarms on UNADJUDICATED candidates so the
2027->2028 boundary (and every future one) is mechanical instead of a manual
sweep. The sister-gate-left-stale class (memo#1/#54: a gate frozen on a date
that silently goes stale) is exactly what a year turn breeds.

Classification classes:
  FROZEN      - literal on a line with frozen-context keywords
                (frozen / provenance / by design / replay / retro finding /
                 historical / baseline). Safe: meant not to move.
  PROVENANCE  - literal inside a comment or docstring line (safe unless it is
                load-bearing logic; candidates flagged for review only).
  FILENAME    - literal embedded in a filename token (foo-2026-12-24.md);
                frozen by design - the named file does not move.
  ROLLING     - literal on a line that also references dynamic time
                (today / yesterday / now / date.today / utcnow / strftime /
                 timedelta). Safe: recomputed each run.
  CANDIDATE   - everything else: a literal in live logic with no frozen
                context. These are checked against the adjudication table
                (state/year-window-adjudications.json, seeded from the
                step-1 triage of 2026-12-30). Unadjudicated candidates
                alarm (rc 1); adjudicated ones are reported with their verdict.

Adjudication table format (JSON):
  {"<tool basename>": {"<literal>": {"verdict": "...", "detail": "...",
   "adjudicated_at": "...", "by": "year-boundary-window-audit step-1"}}}

A tool+literal pair adjudicated with any verdict other than DEFECT is safe.
Verdict DEFECT means the tool was fixed (or must be fixed) - the tool still
alarms on DEFECT pairs until the fix lands and the literal is gone or
re-adjudicated.

Usage:
  python3 year-window-audit.py            # audit, rc 0 clean / rc 1 alarm
  python3 year-window-audit.py --json     # machine-readable output
  python3 year-window-audit.py --adjudicate TOOL LITERAL VERDICT [DETAIL]
                                          # add/update a table entry
Exit codes: 0 = no unadjudicated candidates; 1 = alarm; 2 = usage error.
"""
import json, os, re, sys, datetime

HOME = os.path.expanduser("~")
BIN_DIR = os.path.join(HOME, "lab-archive", "bin")
STATE = os.path.join(HOME, "lab-archive", "state", "year-window-adjudications.json")
SELF = os.path.basename(__file__)

DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})(?:-(\d{2}))?\b")
FROZEN_KW = re.compile(
    r"frozen|provenance|by design|replay|retro finding|historical|baseline|"
    r"first day|first_day|effective_start|stop set|stop-set", re.I)
DYNAMIC_KW = re.compile(
    r"today|yesterday|now\b|date\.today|utcnow|strftime|timedelta|"
    r"fromisoformat|date_from|sys\.argv", re.I)
COMMENT_LINE = re.compile(r"^\s*#")


def _is_filename_ref(line, m):
    """True if the matched date literal is part of a filename token
    (e.g. proposals/foo-2026-12-24.md, energy-2026-12.json). Frozen by
    design: the file it names does not move at a year boundary."""
    s, e = m.span()
    before = line[s - 1] if s > 0 else ""
    after = line[e] if e < len(line) else ""
    # date followed by a file extension: foo-2026-12-24.md
    if after == "." and re.match(r"\.\w{1,6}(?:\b|$)", line[e:]):
        return True
    # date embedded mid-token with separator on both sides: 2026-12-24_foo
    if before in "-_./" and after.isalnum():
        return True
    if before in "-_./" and after in "-_./":
        return True
    return False


def scan():
    hits = []
    for name in sorted(os.listdir(BIN_DIR)):
        if not name.endswith(".py"):
            continue
        path = os.path.join(BIN_DIR, name)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.readlines()
        except OSError:
            continue
        # pre-pass: mark every line inside a triple-quoted block (docstring).
        # Toggle is evaluated per line BEFORE classification; a line that
        # opens or closes a block counts as inside.
        in_block = [False] * len(lines)
        open_block = False
        for idx, line in enumerate(lines):
            n = line.count('"""')
            if open_block:
                in_block[idx] = True
                if n % 2 == 1:
                    open_block = False
            else:
                if n % 2 == 1:
                    open_block = True
                    in_block[idx] = True
                elif n >= 1:
                    # single-line docstring """x""" - inside, stays closed
                    in_block[idx] = True
        for i, line in enumerate(lines, 1):
            for m in DATE_RE.finditer(line):
                lit = m.group(0)
                if in_block[i - 1] or COMMENT_LINE.match(line):
                    cls = "PROVENANCE"
                elif _is_filename_ref(line, m):
                    cls = "FILENAME"
                elif FROZEN_KW.search(line):
                    cls = "FROZEN"
                elif DYNAMIC_KW.search(line):
                    cls = "ROLLING"
                else:
                    cls = "CANDIDATE"
                hits.append({"tool": name, "line": i, "literal": lit,
                             "class": cls, "text": line.strip()[:160]})
    return hits


def load_table():
    if os.path.exists(STATE):
        try:
            with open(STATE, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def save_table(table):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(table, f, ensure_ascii=False, indent=1, sort_keys=True)
    os.replace(tmp, STATE)


def main():
    args = sys.argv[1:]
    table = load_table()
    as_json = "--json" in args

    if args and args[0] == "--adjudicate":
        if len(args) < 4:
            print("usage: --adjudicate TOOL LITERAL VERDICT [DETAIL]")
            return 2
        tool, lit, verdict = args[1], args[2], args[3]
        detail = args[4] if len(args) > 4 else ""
        table.setdefault(tool, {})[lit] = {
            "verdict": verdict, "detail": detail,
            "adjudicated_at": datetime.datetime.now(
                datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "by": "year-window-audit --adjudicate",
        }
        save_table(table)
        print(f"adjudicated {tool} {lit} -> {verdict}")
        return 0

    hits = scan()
    by_class = {}
    candidates = []
    for h in hits:
        by_class[h["class"]] = by_class.get(h["class"], 0) + 1
        if h["class"] == "CANDIDATE":
            adj = table.get(h["tool"], {}).get(h["literal"])
            h["adjudication"] = adj
            if adj is None:
                candidates.append(h)
            elif adj.get("verdict") == "DEFECT":
                candidates.append(h)

    if as_json:
        print(json.dumps({"hits_total": len(hits), "by_class": by_class,
                          "unadjudicated": candidates,
                          "table_size": sum(len(v) for v in table.values())},
                         ensure_ascii=False, indent=1))
    else:
        print(f"year-window-audit: {len(hits)} date-literal hits across "
              f"{BIN_DIR}")
        for cls in ("FROZEN", "PROVENANCE", "FILENAME", "ROLLING", "CANDIDATE"):
            print(f"  {cls}: {by_class.get(cls, 0)}")
        if candidates:
            print(f"\n== UNADJUDICATED / DEFECT CANDIDATES ({len(candidates)}) ==")
            for h in candidates:
                adj = h.get("adjudication")
                tag = f" [adjudicated {adj['verdict']}]" if adj else ""
                print(f"  {h['tool']}:{h['line']} {h['literal']}{tag} | "
                      f"{h['text'][:100]}")
            print("\nAdjudicate each with: year-window-audit.py --adjudicate "
                  "TOOL LITERAL VERDICT [DETAIL]")
            print("VERDICT: ALARM - review candidates before the boundary")
            return 1
        print("\nVERDICT: OK - every live-logic literal is frozen/rolling or "
              "adjudicated safe")
    return 0


if __name__ == "__main__":
    sys.exit(main())