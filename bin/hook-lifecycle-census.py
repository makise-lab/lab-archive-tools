#!/usr/bin/env python3
"""hook-lifecycle-census.py — hook-lifecycle-behavior-audit step1.

Question: do hook shape classes (memo#27 taxonomy) predict lifecycle behavior?
Joins state/disproof-shape-census.json (shape labels, 105 live hooks) with
state/hook-verdicts.json (live status) and measures:
  A. join integrity: shape-census status vs verdict-ledger status agreement
  B. aging: per-shape age distribution of live hooks (memo filename date)
  C. expired-window drift: PENDING hooks whose condition carries an explicit
     date window already in the past (actionable: need adjudication)
  D. resolved-hook shapes: the 36 non-live verdicts (memo#27 did not shape-
     classify them; recorded here as a gap, not guessed)

Append-only outputs: state/hook-lifecycle-census.json. Stdlib only.
"""
import json, os, re, sys
from datetime import date

STATE = os.path.expanduser("~/lab-archive/state")
TODAY = date(2026, 12, 27)  # set by caller context; recompute below if --today given

def load(name):
    with open(os.path.join(STATE, name)) as f:
        return json.load(f)

DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")
# explicit due-date windows inside condition text
DUE_RE = re.compile(r"(?:due|arms?|at|by|until|through)\s+(\d{4}-\d{2}-\d{2})")

def memo_date(key):
    m = DATE_RE.search(key)
    if not m:
        return None
    try:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None

def main():
    global TODAY
    if "--today" in sys.argv:
        y, m, d = map(int, sys.argv[sys.argv.index("--today") + 1].split("-"))
        TODAY = date(y, m, d)

    sc = load("disproof-shape-census.json")
    hv = load("hook-verdicts.json")
    shape_rows = {r["key"]: r for r in sc["rows"]}
    live = {r["key"]: r for r in hv["live_hooks"]}
    results = {r["key"]: r for r in hv.get("results", [])}

    out = {"generated": TODAY.isoformat(), "project": "hook-lifecycle-behavior-audit",
           "question": "Do shape classes predict hook lifecycle behavior (aging, expiry, resolution)?",
           "n_shape_rows": len(shape_rows), "n_live_verdicts": len(live)}

    # A. join integrity
    only_shape = sorted(set(shape_rows) - set(live))
    only_live = sorted(set(live) - set(shape_rows))
    disagree = [(k, shape_rows[k]["status"], live[k]["status"])
                for k in sorted(set(shape_rows) & set(live))
                if shape_rows[k]["status"] != live[k]["status"]]
    out["A_join"] = {"only_in_shape_census": only_shape, "only_in_verdict_ledger": only_live,
                     "status_disagreements": [{"key": k, "census": a, "ledger": b} for k, a, b in disagree]}

    # B. aging per shape class (live hooks only)
    ages = {}
    no_date = []
    for k, r in live.items():
        d = memo_date(k)
        shape = shape_rows.get(k, {}).get("shape", "UNCLASSIFIED")
        if d is None:
            no_date.append(k)
            ages.setdefault(shape, []).append(None)
        else:
            ages.setdefault(shape, []).append((TODAY - d).days)
    def stats(vals):
        v = [x for x in vals if x is not None]
        if not v:
            return {"n": len(vals), "dated": 0}
        v.sort()
        return {"n": len(vals), "dated": len(v), "median_age_d": v[len(v) // 2],
                "max_age_d": v[-1], "min_age_d": v[0]}
    out["B_aging"] = {s: stats(v) for s, v in sorted(ages.items())}
    out["B_aging"]["NO-DATE-KEY"] = {"keys": no_date}

    # C. expired-window drift: PENDING + explicit past due-date in condition
    expired = []
    for k, r in live.items():
        if not r["status"].startswith("PENDING"):
            continue
        for m in DUE_RE.finditer(r.get("condition", "")):
            try:
                dd = date(*map(int, m.group(1).split("-")))
            except ValueError:
                continue
            if dd <= TODAY:
                expired.append({"key": k, "due_in_text": m.group(1),
                                "shape": shape_rows.get(k, {}).get("shape", "?"),
                                "status": r["status"]})
                break
    out["C_expired_window_pending"] = expired

    # D. resolved-hook gap (memo#27 classified only live hooks)
    resolved_keys = [k for k, r in results.items()
                     if r.get("status", "").startswith(("FIRED", "NOT-FIRED", "SUPERSEDED"))]
    out["D_resolved_gap"] = {"n_resolved_verdicts": len(resolved_keys),
                             "note": "resolved hooks carry NO shape label (memo#27 scoped to 105 live); "
                                     "shape-vs-outcome comparison needs hand-classification of this set"}

    dst = os.path.join(STATE, "hook-lifecycle-census.json")
    tmp = dst + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    os.replace(tmp, dst)

    print(json.dumps({k: out[k] for k in ("n_shape_rows", "n_live_verdicts")}))
    print("A_join disagreements:", len(disagree), "| only-shape:", len(only_shape), "| only-live:", len(only_live))
    print("B_aging:")
    for s, v in out["B_aging"].items():
        print("  ", s, v)
    print("C_expired_window_pending:", len(expired))
    for e in expired:
        print("  ", e)
    print("D_resolved_gap:", out["D_resolved_gap"]["n_resolved_verdicts"])
    print("wrote", dst)

if __name__ == "__main__":
    main()