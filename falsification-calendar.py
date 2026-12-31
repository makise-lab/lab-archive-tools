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
import re
import sys
from datetime import datetime, timezone

# --- step 2: extended watch-join (project falsification-calendar) ---
# Step 1 joined on EXACT source-memo match only and found the two
# falsification surfaces nearly disjoint (10/11 registry entries with no
# live hook in source). Step 1 memo pinned that adjacent watch exists but
# sits elsewhere; this extends the join with two more edge classes so
# coverage is measured, not assumed:
#   referenced-memo: memos cited in the entry's deadline_note/check
#                    (e.g. KEV-DEC cites trio-check-rehearsal memo)
#   condition-match: a LIVE hook whose condition text names the entry id
#                    at a word boundary (e.g. trio-preflight:58 names
#                    KEV-DEC) - the hook watches the registry entry even
#                    though it lives in a different memo.
# Class priority when reporting: source-memo > referenced-memo >
# condition-match. A curated WATCH_MAP is the fallback for edges no
# automation can see (kept explicit so it is auditable, not magic).
MEMO_REF_RE = re.compile(r"proposals/([\w.-]+\.md)")

# Curated adjacent-watch edges: entry id -> [(hook key, rationale)].
# Empty by default; add only edges justified by memo text, never guesses.
WATCH_MAP = {}


def watch_edges(entry, hooks_by_memo, live):
    """Return (edges, coverage) for one registry entry.

    edges: list of (class, hook_key) sorted by class priority, deduped.
    coverage: 'hook' if any edge, else 'registry-only'.
    """
    src = entry["source"]
    raw = []
    for w in hooks_by_memo.get(src, []):
        raw.append(("source-memo", w["key"]))
    blob = (entry.get("deadline_note") or "") + " " + (entry.get("check") or "")
    for memo in sorted(set(MEMO_REF_RE.findall(blob))):
        for w in hooks_by_memo.get(memo, []):
            raw.append(("referenced-memo:" + memo, w["key"]))
    eid = re.escape(entry["id"])
    for h in live:
        if re.search(r"\b" + eid + r"\b", h.get("condition", "")):
            raw.append(("condition-match", h["key"]))
    for hkey, why in WATCH_MAP.get(entry["id"], []):
        raw.append(("curated:" + why, hkey))
    # Specificity priority: curated > condition-match > referenced-memo > source-memo.
    # When the same hook key arrives via multiple classes, the most specific wins
    # (2026-12-26 registry-watch refinement: WIND hooks live in the entry's source
    # memo AND name the entry id; labelling them source-memo hid the per-entry edge).
    order = {"curated": -3, "condition-match": -2, "referenced-memo": -1, "source-memo": 0}
    seen, edges = set(), []
    for cls, key in sorted(raw, key=lambda t: (order.get(cls_of(t[0]), 1), t[0], t[1])):
        if key not in seen:
            seen.add(key)
            edges.append((cls, key))
    return edges, ("hook" if edges else "registry-only")


def cls_of(c):
    return c.split(":", 1)[0]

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
        edges, coverage = watch_edges(e, hooks_by_memo, live)
        if edges:
            wnote = "; ".join("%s <- %s" % (k, c) for c, k in edges)
        else:
            wnote = "NO watch edge (registry-self-watched)"
        blocked = (" [blocked: %s]" % e["blocked_on"]) if e.get("blocked_on") else ""
        print(" %s  %-13s%s" % (e["deadline"], e["id"], blocked))
        print("     watch: %s" % wnote)
        out["timeline"].append({
            "deadline": e["deadline"], "id": e["id"],
            "status": e["status"], "blocked_on": e.get("blocked_on"),
            "source": src, "check": e["check"],
            "watching_hooks": [k for _, k in edges],
            "watch_edges": [{"class": c, "hook": k} for c, k in edges],
            "watch_coverage": coverage,
        })
    print()
    print("== EVENT-DRIVEN (no date) ==")
    for e in undated:
        src = e["source"]
        edges, coverage = watch_edges(e, hooks_by_memo, live)
        print(" %-13s src %s | watch edges: %d (%s)"
              % (e["id"], src, len(edges),
                 ", ".join(c for c, _ in edges) if edges else "registry-only"))
        out["event_driven"].append({
            "id": e["id"], "status": e["status"], "source": src,
            "check": e["check"],
            "watching_hooks": [k for _, k in edges],
            "watch_edges": [{"class": c, "hook": k} for c, k in edges],
            "watch_coverage": coverage,
        })

    # Coverage summary (step-2 deliverable: true coverage, measured)
    all_entries = dated + undated
    n_hook = sum(1 for x in all_entries
                 if watch_edges(x, hooks_by_memo, live)[1] == "hook")
    edge_class_counts = {}
    for x in all_entries:
        for c, _ in watch_edges(x, hooks_by_memo, live)[0]:
            base = c.split(":")[0]
            edge_class_counts[base] = edge_class_counts.get(base, 0) + 1
    print()
    print("== COVERAGE SUMMARY ==")
    print(" registry entries with a watch edge: %d/%d" % (n_hook, len(all_entries)))
    print(" edge classes: %s" % json.dumps(edge_class_counts, sort_keys=True))
    out["coverage_summary"] = {
        "entries_with_watch": n_hook,
        "entries_total": len(all_entries),
        "edge_class_counts": edge_class_counts,
    }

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