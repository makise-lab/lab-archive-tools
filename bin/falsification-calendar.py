#!/usr/bin/env python3
"""falsification-calendar.py — step 1 of project falsification-calendar.

Joins the lab's TWO falsification surfaces into ONE timeline:
  1. prediction-registry.py REGISTRY  (PENDING/BLOCKED-USER entries, deadlines)
  2. state/hook-verdicts.json         (LIVE hooks from the hook registry)

Answers "what falsifies when, and who is watching?":
  - dated registry deadlines, soonest first (event-driven entries separate)
  - for each registry entry: which LIVE hooks sit in its source memo
    (watch coverage) vs which entries are watched only by the registry itself
  - live hooks grouped by source memo, flagged registry-linked vs memo-only

Writes state/falsification-calendar.json (atomic: tmp + os.replace).
Exit 0 = ok; 2 = a source file missing.

Convention note: hook-verdicts.py VERDICTS table is authoritative for hook
status; prediction-registry.py REGISTRY is authoritative for predictions.
This tool only joins — it never re-adjudicates.
"""
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone

BIN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BIN)
STATE_DIR = os.path.join(ROOT, "state")
HV_PATH = os.path.join(STATE_DIR, "hook-verdicts.json")
OUT_PATH = os.path.join(STATE_DIR, "falsification-calendar.json")


def load_registry():
    spec = importlib.util.spec_from_file_location(
        "prediction_registry", os.path.join(BIN, "prediction-registry.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.REGISTRY


def main():
    if not os.path.exists(HV_PATH):
        print("missing %s - run hook-verdicts.py first" % HV_PATH)
        return 2
    with open(HV_PATH, encoding="utf-8") as f:
        hv = json.load(f)
    registry = load_registry()

    live = hv.get("live_hooks", [])
    # Map source memo -> live hooks
    hooks_by_memo = {}
    for h in live:
        memo = h["key"].rsplit(":", 1)[0]
        hooks_by_memo.setdefault(memo, []).append(h)

    pending = [e for e in registry if e["status"] in ("PENDING", "BLOCKED-USER")]
    dated = sorted([e for e in pending if e.get("deadline")],
                   key=lambda e: e["deadline"])
    undated = [e for e in pending if not e.get("deadline")]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {
        "generated": now,
        "tool": "falsification-calendar.py step1 (registry x hook-registry join)",
        "timeline": [],
        "event_driven": [],
        "live_hook_count": len(live),
        "hooks_by_memo": {k: len(v) for k, v in sorted(hooks_by_memo.items())},
    }

    print("falsification-calendar: %d dated + %d event-driven registry entries; %d live hooks"
          % (len(dated), len(undated), len(live)))
    print()
    print("== TIMELINE (soonest first) ==")
    for e in dated:
        src = e["source"]
        watchers = hooks_by_memo.get(src, [])
        wnote = ("%d live hook(s) in source memo: %s"
                 % (len(watchers), ", ".join(w["key"].split(":", 1)[1] for w in watchers))
                 if watchers else "NO live hook in source memo (registry-self-watched)")
        blocked = (" [blocked: %s]" % e["blocked_on"]) if e.get("blocked_on") else ""
        print(" %s  %-13s%s" % (e["deadline"], e["id"], blocked))
        print("     watch: %s" % wnote)
        out["timeline"].append({
            "deadline": e["deadline"], "id": e["id"],
            "status": e["status"], "blocked_on": e.get("blocked_on"),
            "source": src, "check": e["check"],
            "watching_hooks": [w["key"] for w in watchers],
            "watch_coverage": "hook" if watchers else "registry-only",
        })
    print()
    print("== EVENT-DRIVEN (no date) ==")
    for e in undated:
        src = e["source"]
        watchers = hooks_by_memo.get(src, [])
        print(" %-13s src %s | live hooks in source: %d" % (e["id"], src, len(watchers)))
        out["event_driven"].append({
            "id": e["id"], "status": e["status"], "source": src,
            "check": e["check"], "watching_hooks": [w["key"] for w in watchers],
        })

    # Live hooks not linked to any registry source
    reg_sources = {e["source"] for e in pending}
    orphan_memo_hooks = {m: ks for m, ks in hooks_by_memo.items() if m not in reg_sources}
    print()
    print("== LIVE HOOKS BY MEMO (registry-linked marked *) ==")
    for memo in sorted(hooks_by_memo):
        mark = "*" if memo in reg_sources else " "
        print(" %s %-55s %d" % (mark, memo, len(hooks_by_memo[memo])))
    n_orphan = sum(len(v) for v in orphan_memo_hooks.values())
    print(" (%d live hooks live in memos with NO registry entry - memo-only watch)" % n_orphan)

    tmp = OUT_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, OUT_PATH)
    print()
    print("wrote %s" % OUT_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main())