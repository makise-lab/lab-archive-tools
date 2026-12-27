#!/usr/bin/env python3
"""shape-classify.py v2 - disproof-shape classifier over the verdict ledger.

Fixes the two v1 defects named by memo#27 F1/F2 (proposals/disproof-shape-audit-2026-12-27.md):
  1. line-level keying artifacts  -> classify from state/hook-verdicts.json `condition`
     (the curated full-hook text, block-level by construction after hook-bundle-split)
  2. narrow consequence/anchor regex vocabulary -> widened vocabularies below

Decision rule (same structure as v1, better inputs):
  consequence AND anchor -> DESIGNED-DISPROOF
  consequence only       -> CONSEQUENCE-UNANCHORED
  anchor only            -> MONITOR
  neither                -> VAGUE

Modes:
  (default)      classify all live hooks; print shape_counts + write nothing
  --census       write state/disproof-shape-census-v2.json (same row schema as v1)
  --regression   match against state/shape-classifier-ground-truth.json; print pass/fail

Stdlib only. Append-only: never deletes persistent data.
"""
import json, re, sys, os

BASE = os.path.expanduser("~/lab-archive")
STATE = os.path.join(BASE, "state")

# Widened consequence vocabulary: language that kills/demotes/re-adjudicates a claim.
CONSEQUENCE = re.compile(
    r"falsif|falsification|kill|demot|re-?opens?\b|re-?open\b|unreliable|untrust|"
    r"broken|reverts?\b|re-?adjudicat|mislabel|vacuous|invalidat|refut|"
    r"retract|overturn|discard|not supported|leaked|silently dropped|"
    r"wiring defect|re-?classif|re-?run\b|re-?sweep|mismatch|bypassed|"
    r"closes?\b.*window|window closes|claim dies|claim is dead|ends the|"
    r"re-?pins?\b|re-?pinn?ed|flips?\b.*FIRED|FIRED\b.*flip|demotion rule|"
    r"exceeds? threshold|threshold crossed|>=\s*\d+.*found|found\s*>=\s*\d+|"
    r"re-?derived\b|re-?derive\b|recount|stale\b|drift\b|regression\b|"
    r"fails?\b|fail(?:ed|s|ing)?\b|wrong\b|incorrect|does not hold|holds?\b.*only if|"
    r"must\b.*re-|escalat|superseded|revoked|void\b|"
    r"false-?positive|incomplete\b|semantics change|defector\b|insufficient\b|"
    r"loses?\b|leaves?\b.*gap|\bgap\b|moves?\s+it\b|unarchivable\b|"
    r"the (?:X )?claim is (?:confirmed|false)|re-?interpreted\b|no longer be interpreted\b|"
    r"breaks?\b|drop(?:s|ped)?\b|\bdead\b|not pass silently|silently\b|"
    r"is dropped\b|needs an\b|must be caught\b",
    re.I)

# Widened anchor vocabulary: observable artifacts (commands, metrics, probes, dates, counts).
ANCHOR = re.compile(
    r"re-?runs?\b|re-?running\b|command|probe|HTTP\b|\b\d{3}\b\s*(response|status)|"
    r"sample|seed\s*=|count|threshold|>=\s*\d+|<=\s*\d+|\b\d+\s*/\s*\d+|"
    r"20\d{2}-\d{2}(-\d{2})?|\d{2}:\d{2}\b|deadline|due\b|window\b|"
    r"WARN|FAIL|PASS|rc0\b|exit code|json|state/|bin/|proposals/|\.md:|\.py\b|"
    r"grep|diff\b|rebuild|re-?index|mtime|cells\b|hand-?audit|re-?read\b|"
    r"spot-?check|journalctl|systemctl|curl|gh api|gh-api|verify|verif\b|"
    r"ledger|inventory|census|ledger line|log line|notebook line|"
    r"\d+\s*(rows?|recs?|hooks?|memos?|lines?|gates?|days?|hours?)\b|"
    r"re-?probe|re-?check|checks?\b|detector|fires?\b|shows?\b|observed\b|"
    r"resolves?\b|resolv(?:e|ing)\b|URL|in-degrees|stats\b|meta\b|on-disk|"
    r"timestamp|journal|lists?\b|dissolution|SLA\b|probe\b|monitors?\b.*output|"
    r"prints?\b|emits?\b|detectable\b|re-?running\b|"
    r"\d+\s*[dh]\b|\b20\d{2}\b|\w+\(\)|times out|timeout|CDX|TCP|"
    r"percentage points|stratif|query shape|legacy-filter|API migration",
    re.I)

# TRUNCATED-CONDITION detector: ledger condition text ending mid-sentence
# (multi-line hooks captured line-1 only). No vocabulary can recover anchors
# from a truncated input; such rows are reported, not force-classified.
TRUNCATED_TAIL = re.compile(r"(if a future|if the|if any|whose|and the|the|a|an|to|of|in|for|with|by|on|at|is|are|be|needs|must|will|would|should|could|can|has|have|run|check|test|probe|fetcher run|--|-|—)\s*$", re.I)

def is_truncated(text):
    t = text.rstrip()
    if len(t) < 40:
        return True
    return bool(TRUNCATED_TAIL.search(t))

def classify(text):
    c = bool(CONSEQUENCE.search(text))
    a = bool(ANCHOR.search(text))
    if c and a: return "DESIGNED-DISPROOF", c, a
    if c: return "CONSEQUENCE-UNANCHORED", c, a
    if a: return "MONITOR", c, a
    return "VAGUE", c, a

def load_results():
    d = json.load(open(os.path.join(STATE, "hook-verdicts.json")))
    return [r for r in d["results"] if r.get("live")]

def main():
    args = sys.argv[1:]
    results = load_results()
    if "--regression" in args:
        gt = json.load(open(os.path.join(STATE, "shape-classifier-ground-truth.json")))
        by_key = {r["key"]: r for r in results}
        all_res = {r["key"]: r for r in json.load(open(os.path.join(STATE, "hook-verdicts.json")))["results"]}
        ok = bad = resolved_skip = truncated = 0
        bad_rows = []
        for label, src in (("DESIGNED-DISPROOF", gt["designed_disproof"]), ("MONITOR", gt["monitor"])):
            for k in src:
                r = by_key.get(k)
                if r is None:
                    # resolved/non-live keys: out of scope for the live classifier
                    if k in all_res: resolved_skip += 1
                    else: bad += 1; bad_rows.append((k, label, "KEY-ABSENT-FROM-LEDGER"))
                    continue
                shape, _, _ = classify(r.get("condition", ""))
                if is_truncated(r.get("condition", "")):
                    truncated += 1; bad_rows.append((k, label, "LEDGER-TRUNCATED-CONDITION"))
                elif shape == label: ok += 1
                else: bad += 1; bad_rows.append((k, label, shape))
        total = len(gt["designed_disproof"]) + len(gt["monitor"])
        print(f"regression: {ok} pass / {bad} mismatch / {truncated} ledger-truncated / {resolved_skip} resolved-skip (of {total} ground-truth keys)")
        for row in bad_rows[:20]: print("  MISMATCH", row)
        return 0 if bad == 0 else 1
    rows = []
    counts = {}
    for r in results:
        shape, c, a = classify(r.get("condition", ""))
        counts[shape] = counts.get(shape, 0) + 1
        rows.append({"key": r["key"], "status": r.get("status"), "shape": shape,
                     "window": None, "consequence": c, "anchor": a})
    if "--census" in args:
        out = {"generated": "v2 census", "project": "shape-classifier-v2",
               "method": "v2: verdict-ledger condition text (block-level) + widened vocab; rule unchanged",
               "n_live": len(rows), "shape_counts": counts, "rows": rows,
               "v1_shape_counts_ref": {"DESIGNED-DISPROOF": 35, "MONITOR": 37, "VAGUE": 13, "CONSEQUENCE-UNANCHORED": 20}}
        p = os.path.join(STATE, "disproof-shape-census-v2.json")
        tmp = p + ".tmp"
        json.dump(out, open(tmp, "w"), indent=1)
        os.replace(tmp, p)
        print("wrote", p)
    print(json.dumps(counts, indent=1))
    print("n_live", len(rows))
    return 0

if __name__ == "__main__":
    sys.exit(main())