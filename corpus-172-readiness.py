#!/usr/bin/env python3
"""corpus-172-readiness.py — pre-build gate for the >=172-record recheck cluster.

Four falsification hooks arm at corpus >= 172 records:
  A. H-vocab-saturation   (actor-vocab-drift memo, hook-verdicts.py :61)
     Re-run bin/actor-vocab-drift.py; if heaps_beta_full < 0.7 OR a clear
     plateau appears in the arrival-window table -> no-saturation reading
     FALSIFIED.
  B. H-arrival-fragility  (actor-vocab-drift memo, hook-verdicts.py :65)
     Distinct actor strings over the FIRST 142 records must reproduce the
     49 baseline; if the append-only corpus changed history under the
     instrument -> arrival-order axis fragile, memo numbers re-derived.
  C. H22-1 / H-ITS-1      (incident-temporal-structure, hook-verdicts.py :617)
     Future burst days at >=172 recs must classify as add-day (KEV/letter
     page present) or replay-day (recap markers / same-day dup pairs);
     neither -> reporting-clock thesis falsified for that burst.
     EXECUTOR: ad-hoc per state/incident-temporal-structure.json step2 method
     (source-domain classifier KEV_CLOCK/CERT_SE_LETTER/AGG_REPLAY/NEWS/OTHER
     + fuzzy-title dedup SequenceMatcher>=0.72 keep-first).
  D. H23-1                (supplier-clock-coupling, hook-verdicts.py :630)
     Supplier-mediated share on ADD days >15pp BELOW OTHER days -> clock-
     robustness verdict FALSIFIED.
     EXECUTOR: ad-hoc per state/supplier-clock-coupling.json step1 method
     (day-type re-derived from source domains: cisa.gov adds >=2 or cert.se
     >=2 => ADD; >=2 recap markers => REPLAY; else OTHER; idx-123
     reclassification applied).

Pre-threshold baselines (recorded 2026-12-28 09:2x CET at 166 records):
  A. heaps_beta_full = 1.0347; arrival_windows new_strings/20-rec window:
     6,4,5,16,7,4,6,23 (140-160 window elevated by 07:30 digest batch)
  B. distinct actor strings first 142 = 49 (baseline REPRODUCED at 166 recs)
  C. top-day coverage 4/5 (12-24 exception = replay day)
  D. row-level supplier share ADD 38% / REPLAY 40% / OTHER 33% (spread 7pp,
     n=47); gate: ADD more than 15pp BELOW OTHER falsifies.

Usage:
  python3 bin/corpus-172-readiness.py            # gate status + auto-checks
  python3 bin/corpus-172-readiness.py --dry-run  # run A+B now regardless of gate

Exit codes: 0 = normal (PENDING or checks ran), 2 = threshold MET (execute
C/D ad-hoc this tick and flip verdicts).
"""
import json
import os
import subprocess
import sys

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(LAB, "site", "data", "incidents.jsonl")
THRESHOLD = 172
BASELINE_FIRST142_DISTINCT = 49
BETA_FLOOR = 0.7


def load_corpus():
    recs = []
    with open(CORPUS) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


def check_a():
    """H-vocab-saturation: heaps_beta_full >= 0.7 and no window plateau."""
    r = subprocess.run(
        [sys.executable, os.path.join(LAB, "bin", "actor-vocab-drift.py"),
         "--corpus", CORPUS],
        capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        return {"check": "A", "hook": "H-vocab-saturation", "status": "ERROR",
                "rc": r.returncode, "stderr": r.stderr[-200:]}
    d = json.loads(r.stdout)
    beta = d.get("heaps_beta_full")
    verdict = "SURVIVES"
    reasons = []
    if beta is not None and beta < BETA_FLOOR:
        verdict = "FALSIFIED"
        reasons.append("heaps_beta_full %.4f < %.1f" % (beta, BETA_FLOOR))
    wins = d.get("arrival_windows", [])

    def wsize(lbl):
        # window labels are inclusive 'a-b'; derive record count from the label
        try:
            a, b = str(lbl).split("-")
            return max(1, int(b) - int(a) + 1)
        except Exception:
            return 20

    full = [(w["new_strings"], wsize(w.get("recs", ""))) for w in wins
            if "-" in str(w.get("recs", "")) and not str(w.get("recs", "")).endswith(("165", "166", "171"))]
    # plateau: last window's PER-RECORD new-string rate < 50% of prior windows'
    # mean rate. Rate-normalized 2027-01-01 after the n=209 PLATEAU-SIGNAL proved
    # to be a corpus-edge truncation artifact (actor-vocab-drift.py emits a
    # short final window min(start+w, n-1); the raw-count test punished window
    # size, not vocabulary behaviour).
    if len(full) >= 3:
        rates = [c / s for c, s in full]
        prior_mean = sum(rates[:-1]) / len(rates[:-1])
        if prior_mean > 0 and rates[-1] < 0.5 * prior_mean:
            reasons.append("plateau: last window rate %.3f/rec < 50%% of prior mean %.3f/rec"
                           % (rates[-1], prior_mean))
            verdict = "PLATEAU-SIGNAL"
        else:
            # informational: raw counts may still look flat purely from truncation
            counts = [c for c, _ in full]
            pm_c = sum(counts[:-1]) / len(counts[:-1])
            if pm_c > 0 and counts[-1] < 0.5 * pm_c:
                reasons.append("count-based flatness suppressed as window-truncation artifact "
                               "(last window %d recs vs %d; rate-normalized test governs)"
                               % (full[-1][1], full[0][1]))
    return {"check": "A", "hook": "H-vocab-saturation", "status": verdict,
            "heaps_beta_full": beta, "distinct_strings": d.get("distinct_strings"),
            "reasons": reasons, "windows": wins}


def check_b(recs):
    """H-arrival-fragility: first-142 distinct actor strings == 49 baseline."""
    actors = set()
    for r in recs[:142]:
        a = r.get("actors") or []
        if isinstance(a, str):
            a = [a]
        for x in a:
            if str(x).strip():
                actors.add(str(x).strip())
    n = len(actors)
    if n == BASELINE_FIRST142_DISTINCT:
        status = "SURVIVES"
    else:
        status = "FALSIFIED"
    return {"check": "B", "hook": "H-arrival-fragility", "status": status,
            "first142_distinct": n, "baseline": BASELINE_FIRST142_DISTINCT}


def main():
    global CORPUS
    dry = "--dry-run" in sys.argv
    # --corpus PATH overrides the live corpus (dogfood/synthetic tests; 2027-01-01)
    for i, a in enumerate(sys.argv):
        if a == "--corpus" and i + 1 < len(sys.argv):
            CORPUS = sys.argv[i + 1]
    recs = load_corpus()
    n = len(recs)
    met = n >= THRESHOLD
    out = {
        "tool": "corpus-172-readiness",
        "corpus_records": n,
        "threshold": THRESHOLD,
        "gate": "MET" if met else ("PENDING (%d short)" % (THRESHOLD - n) if not dry else "DRY-RUN"),
    }
    if met or dry:
        out["check_A"] = check_a()
        out["check_B"] = check_b(recs)
        out["check_C"] = {
            "check": "C", "hook": "H22-1/H-ITS-1",
            "status": "AD-HOC-REQUIRED" if met else "gated",
            "executor": "source-domain classifier + fuzzy dedup per "
                        "state/incident-temporal-structure.json step2 method",
            "baseline": "top-day coverage 4/5; 12-24 = replay day",
        }
        out["check_D"] = {
            "check": "D", "hook": "H23-1",
            "status": "AD-HOC-REQUIRED" if met else "gated",
            "executor": "day-type re-derivation per "
                        "state/supplier-clock-coupling.json step1 method",
            "baseline": "ADD 38% / REPLAY 40% / OTHER 33% (spread 7pp, n=47)",
            "falsification": "ADD share >15pp BELOW OTHER",
        }
    print(json.dumps(out, indent=1))
    sys.exit(2 if met else 0)


if __name__ == "__main__":
    main()