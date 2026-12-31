#!/usr/bin/env python3
"""registry-recheck.py — one-command executor for the falsifiable-prediction registry.

problem: 8 PENDING predictions (registry 2026-12-21) cluster around the
2027-01-01 window, but their re-check procedures were scattered across four
project close-out notes (KEV-DEC -> kev-cadence.py, FRR-RERUN -> svk-frr-backfill
+ trend re-run, SC-CONC -> source-concentration.py --recent-days 14, P-GAP ->
inclusion-lag.py). This tool turns the cluster into ONE command.

Modes:
  (default)      list every PENDING/BLOCKED entry with due/overdue status vs today
                 and the exact re-check procedure for each.
  --run           additionally EXECUTE the automatable checks that are due
                 (deadline <= today, or event-driven with --run-events).
  --run-events    include event-driven entries (deadline None) in --run.
  --json          machine-readable output.

Exit codes: 0 = no failing check executed (or nothing due/executed);
            1 = at least one executed check returned non-zero;
            2 = usage/environment error.

Read-only w.r.t. data: the checks themselves are read-only tools; this script
never edits the registry (status updates stay hand-verified, per the
prediction-registry.py design). Stdlib only.
"""
import json
import os
import subprocess
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from prediction_registry import REGISTRY  # type: ignore
except ImportError:
    # Fallback: load the module by path (in case __name__ guard differs).
    import importlib.util
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "prediction-registry.py")
    _spec = importlib.util.spec_from_file_location("prediction_registry", _p)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    REGISTRY = _mod.REGISTRY

BIN = os.path.dirname(os.path.abspath(__file__))

# Automatable checks: prediction id -> (argv, verdict-grep or None).
# Verdict semantics live INSIDE each tool (they print PASS/FAIL); here we only
# propagate the exit code. FRR-RERUN and the WIND-* coupling re-runs are
# multi-step research procedures -> listed, not executed.
AUTOMATED = {
    "KEV-DEC":  [os.path.join(BIN, "kev-cadence.py")],
    "P-GAP":    [os.path.join(BIN, "inclusion-lag.py")],
    "SC-CONC":  [os.path.join(BIN, "source-concentration.py"), "--recent-days", "14"],
}

MANUAL_PROCEDURES = {
    "FRR-RERUN": "bin/svk-frr-backfill.py (picks up 2026-12 automatically), "
                 "then re-run the reserve-market trend analysis "
                 "(proposals/reserve-market-trend-test-2026-12-19.md method)",
    "WIND-P1":  "monthly-wind-coupling re-run: aggregates.jsonl wind-share "
                "vs SvK FRR spread after 2027-01 completes "
                "(proposals/wind-coupling-test-2026-12-21.md method)",
    "WIND-P2":  "same coupling analysis, extended window 2026-12..2027-05",
    "WIND-P3":  "same coupling analysis, extended window (SE4 sign)",
    "NORD-DK-AAR": "manual source check: Energinet/Energistyrelsen/Brs "
                   "published documents (web survey)",
    "BALT-NBCC-SE": "manual source check: RIA, CERT.LV, Swedish MCF/DigMCF, "
                    "NBCC channels (member-list/announcement survey)",
    "CONSOL-MERGE": "after dup-pair-merge execution: build line "
                    "'citation-index: consolidated=X orphan=Y' must rise/fall",
    # 2026-12-23 quintuple (added 2026-12-22 16:2x CET after sandbox dress
    # rehearsal showed '(no procedure recorded)' for all five under --run).
    # Full criteria + baselines: proposals/falsification-runbook-12-23-2026-12-22.md
    # Outcome recording: proposals/falsification-outcomes-12-23-2026-12-22.md
    "SECTOR-PIN": "runbook 12-23: bin/validate-dataset.py; count sector:str "
                  "findings on records appended AFTER 2026-12-23 07:30 CET "
                  "(baseline 16; rec 91 pre-pin excluded). PASS=0 new; "
                  "FALSIFIED=post-pin record carries sector:str",
    "CONTRACT-PIN": "runbook 12-23: same validate run - 0 missing-field and 0 "
                    "new type issues on post-pin records; baseline 16 stays "
                    "until user repairs. FALSIFIED=any new missing-field/type "
                    "issue on a post-pin record",
    "DEDUP-RECOV": "runbook 12-23: bin/dedup-probe.py --since 3; a known "
                   "re-coverage append post-pin must produce a "
                   "dedup-advisories.jsonl line within one build cycle; "
                   "{78,91} cluster is pre-pin - judge only NEW appends",
    "FALSI-WIRE": "runbook 12-23 meta-check: 12-23 notebook must record "
                  "registry execution + an outcome (resolved or "
                  "deferred-with-rationale) for SECTOR-PIN/CONTRACT-PIN/"
                  "DEDUP-RECOV. FALSIFIED=all three still PENDING at end of "
                  "12-23 with no execution record",
    "SUPPLIER-FANOUT": "runbook 12-23, Swedish records only: for any NEW dup "
                       "pair grep both member titles for 'leverantor'/"
                       "'supplier'/'via ' tokens + vendor-name check vs the "
                       "12-17..18 Swedish supplier set; FALSIFIED=pair with "
                       "no supplier token AND no shared-date re-report "
                       "pattern; {78,91} excluded (pre-pin, non-Swedish)",
}


def due_status(entry, today):
    """Return (due: bool, label: str)."""
    dl = entry.get("deadline")
    if not dl:
        return False, "event-driven"
    try:
        d = date.fromisoformat(dl)
    except ValueError:
        return False, "deadline parse error: %r" % dl
    if d <= today:
        return True, ("OVERDUE by %d d" % (today - d).days if d < today
                      else "due today")
    return False, "in %d d" % (d - today).days


def main():
    argv = sys.argv[1:]
    as_json = "--json" in argv
    do_run = "--run" in argv
    run_events = "--run-events" in argv
    today = date.today()

    pending = [e for e in REGISTRY if e["status"] in ("PENDING", "BLOCKED-USER")]
    due, not_due = [], []
    for e in pending:
        is_due, label = due_status(e, today)
        (due if is_due else not_due).append((e, label))

    if as_json:
        out = {"today": today.isoformat(), "due": [], "not_due": [], "executed": []}
        for e, label in due + not_due:
            row = {"id": e["id"], "status": e["status"], "due": label,
                   "check": e["check"], "source": e["source"]}
            out["due" if (e, label) in due else "not_due"].append(row)
        if do_run:
            # --run-events pulls event-driven (deadline None) entries into execution.
            run_list = list(due)
            if run_events:
                run_list += [(e, lab) for e, lab in not_due
                             if e.get("deadline") is None]
            for pid, rc, tail in _run_due(run_list):
                out["executed"].append({"id": pid, "rc": rc, "tail": tail})
        print(json.dumps(out, indent=1))
        return 1 if any(x["rc"] not in (0, None) for x in out["executed"]) else 0

    print("registry-recheck: %s | %d pending/blocked entries, %d due" %
          (today.isoformat(), len(pending), len(due)))
    print()
    if due:
        print("== DUE ==")
        for e, label in due:
            print(" %-13s [%s] %s" % (e["id"], e["status"], label))
            print("   check: %s" % e["check"])
            proc = MANUAL_PROCEDURES.get(e["id"])
            if proc:
                print("   procedure: %s" % proc)
    else:
        print("== DUE == (none — next window opens 2027-01-01)")
    print()
    print("== NOT YET DUE ==")
    for e, label in sorted(not_due, key=lambda t: t[0].get("deadline") or "9999"):
        print(" %-13s due %s (%s)%s" % (
            e["id"], e.get("deadline") or "(event)", label,
            " [blocked: %s]" % e["blocked_on"] if e.get("blocked_on") else ""))
    print()

    if not do_run:
        print("run with --run to execute due automatable checks "
              "(add --run-events for event-driven entries)")
        return 0

    results = _run_due(
        list(due) + ([(e, lab) for e, lab in not_due
                      if e.get("deadline") is None] if run_events else []))
    if not results:
        print("== RUN == nothing automatable due.")
        return 0
    print("== RUN ==")
    bad = 0
    for pid, rc, tail in results:
        print(" %-13s rc=%s" % (pid, rc))
        for line in tail.splitlines()[-6:]:
            print("   | %s" % line)
        if rc not in (0, None):
            bad += 1
    return 1 if bad else 0


def _run_due(due):
    """Execute automatable checks. Returns [(id, rc, tail)]."""
    results = []
    for e, _label in due:
        pid = e["id"]
        if pid in AUTOMATED:
            cmd = [sys.executable] + AUTOMATED[pid]
            try:
                p = subprocess.run(cmd, capture_output=True, text=True,
                                   timeout=300)
                results.append((pid, p.returncode,
                                (p.stdout or "") + (p.stderr or "")))
            except subprocess.TimeoutExpired:
                results.append((pid, 124, "TIMEOUT after 300s"))
        else:
            proc = MANUAL_PROCEDURES.get(pid, "(no procedure recorded)")
            results.append((pid, None, "MANUAL: %s" % proc))
    return results


if __name__ == "__main__":
    sys.exit(main())