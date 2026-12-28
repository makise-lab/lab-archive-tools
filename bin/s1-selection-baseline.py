#!/usr/bin/env python3
"""s1-selection-baseline.py - S1 selection-effect hypothesis baseline (backlog #63).

Hypothesis (state.json idea_backlog #63): hooks reaching resolution are
disproportionately designed-disproof (90% vs >=64% live floor). Testable once
>=15 hooks resolve; this tool pre-builds the comparison so the test at the 15th
resolution is one command.

Method:
  - resolved set  = hook-verdicts.json rows with status in
    {FIRED, FIRED-PARTIAL, FIRED-ADJACENT, NOT-FIRED}
  - live set      = rows with live=true (PENDING class)
  - shape per hook via shape-classify.py v2.1 (same classifier, same
    truncation-recovery; imported, not reimplemented)
  - writes state/s1-shape-baseline.json (atomic: tmp + os.replace)

Exit codes: 0 = baseline written; 2 = RESOLVED-SET AT/ABOVE 15 (S1 test now
executable - run with --test to print the comparison verdict).

Stdlib only. Append-only: never deletes persistent data.
"""
import importlib.util, json, os, sys

BASE = os.path.expanduser("~/lab-archive")
STATE = os.path.join(BASE, "state")
OUT = os.path.join(STATE, "s1-shape-baseline.json")
RESOLVED_STATUSES = {"FIRED", "FIRED-PARTIAL", "FIRED-ADJACENT", "NOT-FIRED"}
THRESHOLD = 15

def load_classifier():
    spec = importlib.util.spec_from_file_location(
        "shape_classify", os.path.join(BASE, "bin", "shape-classify.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def main():
    do_test = "--test" in sys.argv[1:]
    sc = load_classifier()
    d = json.load(open(os.path.join(STATE, "hook-verdicts.json")))
    rows = d["results"]
    resolved = [r for r in rows if r.get("status") in RESOLVED_STATUSES]
    live = [r for r in rows if r.get("live")]

    def dist(rs):
        c = {}
        for r in rs:
            text, _rec = sc.effective_condition(r["key"], r.get("condition", ""))
            shape = sc.classify(text)[0]
            c[shape] = c.get(shape, 0) + 1
        return c

    rc, lc = dist(resolved), dist(live)
    rd = rc.get("DESIGNED-DISPROOF", 0)
    ld = lc.get("DESIGNED-DISPROOF", 0)
    rp = (100.0 * rd / len(resolved)) if resolved else 0.0
    lp = (100.0 * ld / len(live)) if live else 0.0
    gap = rp - lp

    baseline = {
        "generated": __import__("datetime").datetime.now().astimezone().isoformat(timespec="seconds"),
        "tool": "s1-selection-baseline.py",
        "classifier": "shape-classify.py v2.1",
        "hypothesis": "S1: resolved hooks disproportionately designed-disproof (#63)",
        "n_resolved": len(resolved),
        "resolved_counts": rc,
        "resolved_designed_disproof_pct": round(rp, 1),
        "n_live": len(live),
        "live_counts": lc,
        "live_designed_disproof_pct": round(lp, 1),
        "gap_pp": round(gap, 1),
        "test_threshold_n": THRESHOLD,
        "testable": len(resolved) >= THRESHOLD,
    }
    tmp = OUT + ".tmp"
    json.dump(baseline, open(tmp, "w"), indent=1)
    os.replace(tmp, OUT)

    print(json.dumps(baseline, indent=1))
    if do_test:
        if len(resolved) >= THRESHOLD:
            verdict = ("S1 SUPPORTED" if gap > 15 else
                       "S1 NOT SUPPORTED (gap <=15pp)" if gap > 0 else
                       "S1 REVERSED (live set more disproof-skewed)")
            print(f"\nS1 TEST (n={len(resolved)} >= {THRESHOLD}): gap {gap:+.1f}pp -> {verdict}")
        else:
            print(f"\nS1 TEST: blocked - n_resolved {len(resolved)} < {THRESHOLD} "
                  f"({THRESHOLD - len(resolved)} more resolutions needed)")
            return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())