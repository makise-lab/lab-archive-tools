#!/usr/bin/env python3
"""trio-executor.py - single-command execution of the 2027-01-01 registry trio.

Runs, in order:
  1. KEV-DEC    : bin/kev-cadence.py            (read catalog snapshot; F1 monthly counts)
  2. SC-CONC    : bin/source-concentration.py --recent-days 14
  3. FRR-RERUN  : bin/svk-frr-backfill.py && bin/frr-trend.py

Prints a structured EXECUTOR REPORT block (one line per check: name, rc, key
verdict lines) plus a trailing summary line. Read-only w.r.t. the registry
(status fields untouched); svk-frr-backfill.py is the production fetcher and
is idempotent by design (dedup key), so running it here is safe.

Usage: python3 trio-executor.py [--keep-going]
Default: stop after the first non-zero rc (executor day: fail loud, early).
"""
import subprocess, sys, os, datetime

BIN = os.path.expanduser("~/lab-archive/bin")

CHECKS = [
    ("KEV-DEC",   [sys.executable, os.path.join(BIN, "kev-cadence.py")],
     ["F1 monthly", "YTD"]),
    ("SC-CONC",   [sys.executable, os.path.join(BIN, "source-concentration.py"),
                   "--recent-days", "14"],
     ["HHI", "verdict", "NOISE", "FLIP"]),
    ("FRR-RERUN", [sys.executable, os.path.join(BIN, "svk-frr-backfill.py")],
     ["rows", "appended", "skip"]),
]
# FRR-RERUN second half runs only if the backfill step succeeded.
FRR_TREND = [sys.executable, os.path.join(BIN, "frr-trend.py")]


TIMEOUT_RC = 124  # convention: same code as coreutils `timeout`
CHECK_TIMEOUT = 280  # seconds per child check

def run(cmd):
    """Run a check; return (rc, output). TimeoutExpired is caught and
    reported as rc=124 with partial output, so a hung child degrades to a
    loud FAIL line instead of crashing the executor mid-report
    (hardened 2026-12-24; pre-hardening a >CHECK_TIMEOUT child raised
    TimeoutExpired out of main(), truncating the EXECUTOR REPORT)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=CHECK_TIMEOUT)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as e:
        out = (e.output or b"") if isinstance(e.output, bytes) else (e.output or "")
        if isinstance(out, bytes):
            out = out.decode("utf-8", "replace")
        return TIMEOUT_RC, out + f"\n[trio-executor] TIMEOUT after {CHECK_TIMEOUT}s: {' '.join(cmd)}"


def key_lines(out, keys, cap=6):
    hits = [l.strip() for l in out.splitlines()
            if any(k in l for k in keys)]
    return hits[:cap] if hits else ["(no verdict keys found - inspect full output)"]


def main():
    keep_going = "--keep-going" in sys.argv
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo("Europe/Stockholm")).strftime(
            "%Y-%m-%d %H:%M %Z")
    except Exception:
        now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    print(f"TRIO EXECUTOR REPORT {now}")
    results = []
    for name, cmd, keys in CHECKS:
        rc, out = run(cmd)
        tag = "OK " if rc == 0 else ("TMO " if rc == TIMEOUT_RC else "FAIL")
        print(f"[{tag}] {name}: rc={rc}")
        for l in key_lines(out, keys):
            print(f"    {name} | {l}")
        results.append((name, rc))
        if rc != 0 and not keep_going:
            print(f"STOPPED after {name} (first non-zero rc; rerun with "
                  f"--keep-going for the full sweep)")
            break
        if name == "FRR-RERUN" and rc == 0:
            rc2, out2 = run(FRR_TREND)
            tag2 = "OK " if rc2 == 0 else "FAIL"
            print(f"[{tag2}] FRR-RERUN (trend): rc={rc2}")
            for l in key_lines(out2, ["SE", "slope", "H1", "H2", "premium",
                                      "asym"], cap=8):
                print(f"    frr-trend | {l}")
            results.append(("FRR-RERUN-trend", rc2))
            if rc2 != 0 and not keep_going:
                break
    fails = [n for n, rc in results if rc != 0]
    print(f"SUMMARY: {len(results)} checks run, {len(fails)} failed"
          + (f" ({', '.join(fails)})" if fails else " - all green"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()