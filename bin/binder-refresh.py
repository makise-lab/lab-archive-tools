#!/usr/bin/env python3
"""binder-refresh.py - one-call re-derivation of volatile binder numbers.

Project: binder-numbers-derivation (step 2). The pending-decision-brief's
volatile numbers went stale 3x (corpus count 94->106->120 vs live 142+),
each staleness costing a manual addendum cycle. This tool re-derives them
from live sources so a refresh is one command, not notebook archaeology.

Classes (per state/binder-numbers-inventory.json):
  CHEAP  - direct file measurements, always derived (default mode):
           d4-corpus-count, ledger-row-count, ledger-size-bytes,
           ring-snapshot-count, notebook-line-count
  TOOL   - requires running another tool; derived under --full:
           frozen-row-count (alarm-ledger-census parse),
           registry-due-count (registry-recheck parse)
  POINTER-ONLY - not derived (d4-drop-arithmetic: dup-pair-merge-decision
           thread is authoritative; brief should point there).

Output:
  - state/binder-numbers-snapshot.json (atomic write: tmp + os.replace)
  - addendum-style draft lines printed (what changed vs previous snapshot)

Modes:
  default      CHEAP class, create-or-diff vs snapshot
  --full       CHEAP + TOOL classes
  --json       emit machine-readable JSON to stdout
  --quiet      no stdout except a one-line verdict
  --draft      print addendum-style draft block for the brief

rc: 0 = ran (snapshot created or diffed), 2 = derivation error on any row.
Never edits the brief body (append-only discipline).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.expanduser("~/lab-archive")
STATE = os.path.join(ROOT, "state")
SNAPSHOT = os.path.join(STATE, "binder-numbers-snapshot.json")
NOTEBOOK = os.path.expanduser("~/lab-notebook.md")
BIN = os.path.join(ROOT, "bin")


def _lines(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return sum(1 for _ in f)
    except OSError:
        return None


def _size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return None


def _ring_count():
    ring = os.path.join(STATE, "backups", "ring")
    try:
        return sum(1 for e in os.scandir(ring) if e.is_file())
    except OSError:
        return None


def derive_cheap():
    rows = {}
    rows["d4-corpus-count"] = _lines(os.path.join(ROOT, "site", "data", "incidents.jsonl"))
    rows["ledger-row-count"] = _lines(os.path.join(STATE, "alarm-ledger.jsonl"))
    rows["ledger-size-bytes"] = _size(os.path.join(STATE, "alarm-ledger.jsonl"))
    rows["ring-snapshot-count"] = _ring_count()
    rows["notebook-line-count"] = _lines(NOTEBOOK)
    return rows


def derive_tool():
    rows = {}
    # frozen-row-count: parse census output (FROZEN is a derived class, not stored)
    try:
        out = subprocess.run(
            [sys.executable, os.path.join(BIN, "alarm-ledger-census.py")],
            capture_output=True, text=True, timeout=120).stdout
        m = re.search(r"FROZEN\s+(\d+)", out)
        rows["frozen-row-count"] = int(m.group(1)) if m else None
    except Exception:
        rows["frozen-row-count"] = None
    # registry-due-count: parse registry-recheck summary line
    try:
        out = subprocess.run(
            [sys.executable, os.path.join(BIN, "registry-recheck.py")],
            capture_output=True, text=True, timeout=120).stdout
        m = re.search(r"(\d+) due", out)
        rows["registry-due-count"] = int(m.group(1)) if m else None
    except Exception:
        rows["registry-due-count"] = None
    return rows


def atomic_write(path, obj):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".binder-snap.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=1, sort_keys=True)
            f.write("\n")
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def load_prev():
    try:
        with open(SNAPSHOT, "r", encoding="utf-8") as f:
            return json.load(f).get("numbers", {})
    except (OSError, ValueError):
        return {}


def main():
    args = set(sys.argv[1:])
    full = "--full" in args
    as_json = "--json" in args
    quiet = "--quiet" in args
    draft = "--draft" in args

    numbers = derive_cheap()
    if full:
        numbers.update(derive_tool())

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    errors = sorted(k for k, v in numbers.items() if v is None)

    prev = load_prev()
    diff = {}
    for k, v in sorted(numbers.items()):
        if k in prev and prev[k] != v:
            diff[k] = {"was": prev[k], "now": v}

    snapshot = {"generated_at": now, "mode": "full" if full else "cheap",
                "numbers": numbers, "errors": errors}
    atomic_write(SNAPSHOT, snapshot)

    if as_json:
        print(json.dumps({"generated_at": now, "numbers": numbers,
                          "diff_vs_prev": diff, "errors": errors,
                          "first_run": not prev}, indent=1, sort_keys=True))
    else:
        if not prev:
            print("binder-refresh: snapshot CREATED (%s, %d rows, %d errors)"
                  % (snapshot["mode"], len(numbers), len(errors)))
        else:
            print("binder-refresh: %d numbers re-derived, %d changed vs previous snapshot (%s)"
                  % (len(numbers), len(diff), now))
            for k, d in diff.items():
                print("  CHANGED %s: %s -> %s" % (k, d["was"], d["now"]))
        if errors and not quiet:
            print("  ERROR rows (None): %s" % ", ".join(errors))

    if draft and diff:
        stock = subprocess.run("TZ=Europe/Stockholm date '+%Y-%m-%d %H:%M %Z'",
                               capture_output=True, text=True, shell=True).stdout.strip()
        print("\n--- DERIVED-NUMBERS addendum draft (%s) ---" % stock)
        print("Volatile numbers re-derived live by bin/binder-refresh.py; supersede prior recorded values:")
        for k, d in diff.items():
            print("- %s: %s (recorded earlier) -> %s (live)" % (k, d["was"], d["now"]))
        print("--- end draft (append-only: paste under a new addendum heading) ---")

    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())