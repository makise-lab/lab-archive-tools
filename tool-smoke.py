#!/usr/bin/env python3
"""tool-smoke.py — execution-efficacy suite for the lab instrument fleet.

tool-inventory-audit (2026-12-24) maps WHICH tools are reachable; this asks
whether they still RUN. Manifest-driven: each entry names a tool, a safe
invocation, a class, and a timeout. Classes:
  LOCAL   - no network, no persistent mutation; safe every run
  NET     - source-dependent; skipped by default (--net to include)
  MUTATE  - writes persistent state; skipped by default (--mutate to include)
  HEAVY   - long-running (build/e2e); skipped by default (--heavy to include)

rc semantics: 0 = all ran-PASS, 1 = at least one FAIL/TIMEOUT/CRASH,
2 = manifest/IO problem. Exit 1 is the alarm; wire non-fatal (gate pattern).

Usage: tool-smoke.py [--json] [--net] [--mutate] [--heavy] [--only NAME[,NAME]]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

BIN = Path(__file__).resolve().parent

# name: (class, args, timeout_s). args=() means no-arg default invocation.
MANIFEST = {
    # LOCAL read-only fleet (fast, no network, no mutation)
    "state-lint":            ("LOCAL", (), 30),
    # state-backup-ring step 2 (2026-12-26): ring integrity in the smoke
    # suite, not only the build gate. --verify is read-only (parse newest
    # ring member + key-count diff vs live); H1 hook of the ring memo.
    "state-backup":          ("LOCAL", ("--verify",), 30),
    "notebook-lint":         ("LOCAL", (), 30),
    "schema-lint":           ("LOCAL", (), 30),
    "validate-dataset":      ("LOCAL", (), 30),
    "dataset-integrity":     ("LOCAL", (), 30),
    "vocab-drift":           ("LOCAL", ("--json",), 30),
    "dedup-probe":           ("LOCAL", (), 60),
    "citation-index":        ("LOCAL", (), 30),
    "field-coverage":        ("LOCAL", (), 30),
    "source-stats":          ("LOCAL", (), 30),
    "projects-staleness":    ("LOCAL", (), 30),
    "backlog-audit":         ("LOCAL", (), 30),
    "aggregate-summary":     ("LOCAL", (), 30),
    "title-anchor":          ("LOCAL", (), 30),
    "decisions-drift":       ("LOCAL", (), 30),
    "brief-numbers-check":   ("LOCAL", (), 30),
    "mirror-freshness":      ("LOCAL", (), 30),
    "dissolution-check":     ("LOCAL", ("--commit", "HEAD"), 30),
    "surface-drift-check":   ("LOCAL", (), 30),
    "contract-matrix-gate":  ("LOCAL", (), 30),
    "incident-profile":      ("LOCAL", (), 30),
    "registry-recheck":      ("LOCAL", (), 30),
    "cron-health":           ("LOCAL", (), 30),
    "check-feeds":           ("LOCAL", (), 30),
    "check-links":           ("LOCAL", (), 60),
    # NET class (skipped unless --net)
    "check-source-links":    ("NET", (), 300),
    "ci-aggregates-fetch":   ("NET", (), 120),
    "kev-cadence":           ("NET", (), 60),
    # MUTATE class (skipped unless --mutate)
    "notebook-append":       ("MUTATE", (), 30),
    "deploy-sync":           ("MUTATE", (), 60),
    # HEAVY class (skipped unless --heavy)
    "build-archive":         ("HEAVY", (), 300),
    "quintuple-preflight":   ("HEAVY", (), 300),
}


def run_one(name, cls, args, timeout):
    cmd = [sys.executable, str(BIN / (name + ".py"))] + list(args)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        rc = p.returncode
        err = (p.stderr or "").strip()
    except subprocess.TimeoutExpired:
        return {"name": name, "class": cls, "verdict": "TIMEOUT",
                "rc": None, "secs": round(time.time() - t0, 1),
                "detail": "exceeded %ds" % timeout}
    except Exception as e:  # missing file, exec failure
        return {"name": name, "class": cls, "verdict": "CRASH",
                "rc": None, "secs": round(time.time() - t0, 1),
                "detail": repr(e)[:200]}
    secs = round(time.time() - t0, 1)
    # Gates use rc 0=ok, 1=alarm(warn/rose), >=2=error. For smoke purposes
    # rc 0 and 1 both mean "the tool ran"; rc>=2 or a crash means broken.
    # A tool that is EXPECTED to alarm (rc1) still PASSes the smoke test;
    # its alarm content is the build gate's job, not this suite's.
    if rc == 0 or rc == 1:
        verdict = "PASS"
        detail = "rc=%d" % rc
        if rc == 1:
            detail += " (alarm-state, ran ok)"
    else:
        verdict = "FAIL"
        detail = "rc=%d %s" % (rc, err[:200])
    return {"name": name, "class": cls, "verdict": verdict, "rc": rc,
            "secs": secs, "detail": detail}


def main():
    argv = sys.argv[1:]
    as_json = "--json" in argv
    include = {"LOCAL"}
    if "--net" in argv:
        include.add("NET")
    if "--mutate" in argv:
        include.add("MUTATE")
    if "--heavy" in argv:
        include.add("HEAVY")
    only = None
    for i, a in enumerate(argv):
        if a == "--only" and i + 1 < len(argv):
            only = set(argv[i + 1].split(","))
        elif a.startswith("--only="):
            only = set(a.split("=", 1)[1].split(","))
    if only is not None:
        include = set()  # --only overrides class filter
    results = []
    skipped = 0
    for name, (cls, args, timeout) in sorted(MANIFEST.items()):
        if only is not None:
            if name not in only:
                continue
        elif cls not in include:
            skipped += 1
            continue
        if not (BIN / (name + ".py")).exists():
            results.append({"name": name, "class": cls, "verdict": "CRASH",
                            "rc": None, "secs": 0, "detail": "file missing"})
            continue
        results.append(run_one(name, cls, args, timeout))
    npass = sum(1 for r in results if r["verdict"] == "PASS")
    nfail = sum(1 for r in results if r["verdict"] in ("FAIL", "TIMEOUT", "CRASH"))
    if as_json:
        print(json.dumps({"ran": len(results), "pass": npass, "fail": nfail,
                          "skipped": skipped, "results": results}, indent=1))
    else:
        for r in results:
            mark = {"PASS": "ok  ", "FAIL": "FAIL", "TIMEOUT": "TMO ",
                    "CRASH": "CRSH"}[r["verdict"]]
            print("%s %-24s %-7s %5.1fs %s" % (mark, r["name"], r["class"],
                  r["secs"], r["detail"]))
        print("tool-smoke: ran=%d pass=%d fail=%d skipped=%d (use --net/--mutate/--heavy to widen)"
              % (len(results), npass, nfail, skipped))
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()