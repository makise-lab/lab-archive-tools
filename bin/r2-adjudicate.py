#!/usr/bin/env python3
"""r2-adjudicate.py - step-4b executor for the FROZEN adjudication protocol
(state/r2-adjudication-protocol-step4-2027-01-02.json).

Implements decision rules D1-D6 verbatim against an instance ledger.
PRE-READ BUILD (2027-01-02): written before the first natural instance
(T1 R1C-RECHECK 2027-01-04) so the 01-04 read is mechanical, not improvised.
The rules are NOT amended here; any post-freeze change needs a dated
AMENDMENT notebook line per the freeze note.

Instance ledger: state/r2-instances.jsonl (append-only), one JSON object per
instance, written by hand or by a tick following the per-instance read
procedure (protocol steps 1-5). Schema:
  {"id": str, "arm": "T"|"C", "target": str, "ts": "YYYY-MM-DD HH:MM",
   "delta_ready": bool, "resolved": bool,
   "changes": int|null,        # derived-surface changes vs baseline (step 3)
   "baseline_rate": int}       # no-append baseline change rate (R4)

Decision logic (frozen):
  D4 UNDER-POWERED: n<10 RESOLVED instances at window close -> W2 extension
     note; if still n<10 at W2 close -> final UNDER-POWERED, never dropped.
  D1 SUPPORTED: every resolved T shows >=1 change beyond baseline AND every
     resolved C shows 0 changes beyond baseline.
  D2 FALSIFIED: T shows no change beyond baseline (T~=C), or C changes at the
     same rate as T.
  D3 INCONCLUSIVE: mixed profiles; recorded as-is.
  D5: verdict wording always carries explicit n per arm.
  D6: arms are never re-classified here; unknown arm -> error, not a guess.

Modes:
  --dogfood   run the synthetic self-test (no ledger read, no artifact write
              beyond the dogfood artifact).
  (default)   adjudicate the live ledger if present; rc0 = ran (0 instances
              is valid), rc2 = input error.

READ-ONLY except artifact writes (tmp + os.replace). Stdlib only.
"""
import json, os, sys, tempfile
from datetime import datetime
from pathlib import Path

HOME = Path.home()
STATE = HOME / "lab-archive" / "state"
LEDGER = STATE / "r2-instances.jsonl"
W1_CLOSE = "2027-01-30 04:45"
W2_CLOSE = "2027-02-15 04:45"


def decide(instances, at_close=False):
    """Pure decision function over a list of instance dicts. Returns
    (verdict, wording, notes). Implements D1-D6 without re-classifying arms."""
    notes = []
    resolved = [i for i in instances if i.get("resolved")]
    unresolved = [i for i in instances if not i.get("resolved")]
    if unresolved:
        notes.append("%d instance(s) not yet delta-ready/resolved; excluded"
                     % len(unresolved))
    t = [i for i in resolved if i["arm"] == "T"]
    c = [i for i in resolved if i["arm"] == "C"]
    if not resolved:
        return "NO-INSTANCES", "no resolved instances yet (n=0)", notes
    # D4 first: power gate at window close
    if at_close and len(resolved) < 10:
        return ("UNDER-POWERED",
                "UNDER-POWERED n=%d (<10) at window close; extend W2 to %s; "
                "if still n<10 at W2 close, final UNDER-POWERED - claim stays "
                "un-adjudicated, not dropped" % (len(resolved), W2_CLOSE),
                notes)
    # D6 integrity: arms must be T or C only
    for i in resolved:
        if i["arm"] not in ("T", "C"):
            raise ValueError("D6 violation: instance %r has arm %r"
                             % (i.get("id"), i.get("arm")))
    def changed_beyond(i):
        return (i.get("changes") or 0) > (i.get("baseline_rate") or 0)
    t_ch = [i for i in t if changed_beyond(i)]
    c_ch = [i for i in c if changed_beyond(i)]
    # D2 FALSIFIED: T~=C (no T change beyond baseline) or C changes at T's rate
    if t and not t_ch:
        return ("FALSIFIED",
                "FALSIFIED n=%d/%d T changed beyond baseline (T~=C)"
                % (len(t_ch), len(t)), notes)
    if c and t and len(c_ch) == len(c) and len(c_ch) >= len(t_ch) and len(t_ch) > 0 \
            and len(c) <= len(t):
        return ("FALSIFIED",
                "FALSIFIED n=C %d/%d changed at T rate %d/%d"
                % (len(c_ch), len(c), len(t_ch), len(t)), notes)
    # D1 SUPPORTED: all resolved T changed, all resolved C silent
    if t_ch and len(t_ch) == len(t) and not c_ch:
        return ("SUPPORTED",
                "SUPPORTED n=%d/%d T changed, C %d/%d silent"
                % (len(t_ch), len(t), len(c) - len(c_ch), len(c)), notes)
    # D3 INCONCLUSIVE: mixed
    return ("INCONCLUSIVE",
            "INCONCLUSIVE n=%d/%d T changed, n=%d/%d C changed (mixed)"
            % (len(t_ch), len(t), len(c_ch), len(c)), notes)


DOGFOOD_CASES = [
    # (name, instances, at_close, expected_verdict)
    ("D1 supported 3T/2C clean",
     [{"id": "s1", "arm": "T", "resolved": True, "changes": 2, "baseline_rate": 0},
      {"id": "s2", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "s3", "arm": "T", "resolved": True, "changes": 3, "baseline_rate": 1},
      {"id": "s4", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0},
      {"id": "s5", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0}],
     False, "SUPPORTED"),
    ("D2 falsified T silent",
     [{"id": "f1", "arm": "T", "resolved": True, "changes": 0, "baseline_rate": 0},
      {"id": "f2", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0}],
     False, "FALSIFIED"),
    ("D2 falsified C matches T rate",
     [{"id": "g1", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "g2", "arm": "C", "resolved": True, "changes": 1, "baseline_rate": 0}],
     False, "FALSIFIED"),
    ("D3 mixed profile",
     [{"id": "m1", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "m2", "arm": "T", "resolved": True, "changes": 0, "baseline_rate": 0},
      {"id": "m3", "arm": "C", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "m4", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0}],
     False, "INCONCLUSIVE"),
    ("D4 under-powered at W1 close",
     [{"id": "u1", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "u2", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0}],
     True, "UNDER-POWERED"),
    ("D4 not applied mid-window (n<10 ok)",
     [{"id": "v1", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "v2", "arm": "C", "resolved": True, "changes": 0, "baseline_rate": 0}],
     False, "SUPPORTED"),
    ("D6 unknown arm raises",
     [{"id": "w1", "arm": "X", "resolved": True, "changes": 1, "baseline_rate": 0}],
     False, "ERROR"),
    ("empty ledger",
     [], False, "NO-INSTANCES"),
    ("unresolved excluded, D5 n in wording",
     [{"id": "x1", "arm": "T", "resolved": True, "changes": 1, "baseline_rate": 0},
      {"id": "x2", "arm": "T", "resolved": False, "changes": None, "baseline_rate": 0}],
     False, "SUPPORTED"),
]


def dogfood():
    results = []
    ok = True
    for name, insts, at_close, expect in DOGFOOD_CASES:
        try:
            verdict, wording, notes = decide(insts, at_close)
        except ValueError:
            verdict, wording, notes = "ERROR", "", []
        passed = verdict == expect
        ok = ok and passed
        # D5 check: every non-trivial verdict wording must carry explicit n
        d5 = ("n=" in wording) or verdict in ("NO-INSTANCES", "ERROR")
        results.append({"case": name, "expected": expect, "got": verdict,
                        "pass": passed, "d5_n_present": d5, "wording": wording})
        print("%-42s %s (%s)" % (name, "PASS" if passed and d5 else "FAIL", verdict))
    art = STATE / ("r2-adjudicate-dogfood-%s.json"
                   % datetime.now().strftime("%Y-%m-%d"))
    payload = {"tool": "r2-adjudicate.py", "step": "step-4b pre-read executor",
               "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
               "cases": results, "all_pass": ok and all(r["d5_n_present"] for r in results)}
    tmp = art.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1))
    os.replace(tmp, art)
    print("artifact:", art)
    return 0 if payload["all_pass"] else 1


def live():
    if not LEDGER.exists():
        print("r2-adjudicate: no ledger yet (%s) - observation mode, rc0" % LEDGER.name)
        return 0
    instances = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()]
    verdict, wording, notes = decide(instances, at_close=False)
    print("r2-adjudicate: n=%d -> %s: %s" % (len(instances), verdict, wording))
    for n in notes:
        print("  note:", n)
    return 0


if __name__ == "__main__":
    if "--dogfood" in sys.argv:
        sys.exit(dogfood())
    sys.exit(live())