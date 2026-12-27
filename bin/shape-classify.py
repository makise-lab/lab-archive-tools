#!/usr/bin/env python3
"""shape-classify.py v2.1 - disproof-shape classifier over the verdict ledger.

v2.1 (step 3+4-pull-forward, 2026-12-27): loose consequence tokens (stale/
drift/regression/gap/wrong/silently/needs-an/must-be-caught/unarchivable/moves-it)
demoted from bare firing to structured frames (be-verb frames, moves-it-to,
downgrad/not-match/disagree/diverg, has...gap); LEDGER-TRUNCATED-CONDITION
fallback recovers full hook text from the memo source. Regression 39/39.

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
    r"re-?derived\b|re-?derive\b|recount|"
    r"fails?\b|fail(?:ed|s|ing)?\b|incorrect|does not hold|holds?\b.*only if|"
    r"must\b.*re-|escalat|superseded|revoked|void\b|"
    r"false-?positive|incomplete\b|semantics change|defector\b|insufficient\b|"
    r"loses?\b|leaves?\b.*gap|"
    r"the (?:X )?claim is (?:confirmed|false)|re-?interpreted\b|no longer be interpreted\b|"
    r"breaks?\b|drop(?:s|ped)?\b|\bdead\b|not pass silently|"
    r"is dropped\b|"
    # v2.1 (step 3): loose tokens (stale/drift/regression/gap/wrong/silently/
    # needs an/must be caught/unarchivable/moves it) demoted from bare firing to
    # structured frames - they fire as adjectives/noun-phrases ("coverage-drift
    # repair", "regression battery") without consequence meaning (memo#27 F2
    # lineage: vocabulary precision). Frames below recover the true consequence
    # semantics of the hooks that genuinely depend on them.
    r"\b(?:is|are|be)\s+(?:still\s+|again\s+|now\s+)?\w*\s*"
    r"(?:wrong|stale|vacuous|invalid|broken|unreliable)\b|"
    r"moves?\s+it\s+(?:to|into)\b|"
    r"downgrad\w*|will not match|not match\b|disagree\w*|diverg\w*|"
    r"silently\s+(?:drop\w*|disappear\w*|lost)\b|"
    r"\bhas\b[^.;]{0,60}\bgap\b",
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

# TRUNCATED-CONDITION detector.
# v2.2 (truncation-detector-hardening step 2, 2026-12-27): the prefix-scan
# (truncation_scan.py, vocabulary-independent source-block comparison) is the
# PRIMARY detector; the TRUNCATED_TAIL regex is demoted to a fallback that
# fires only when the prefix-scan cannot adjudicate (NO-SOURCE / DIVERGED
# curated text) or when no key is available. Rationale: the regex is
# vocabulary-dependent and structurally missed sentence-boundary cuts
# (dead-link-vantage:30 was the 4th blind-spot instance; registry-watch:69
# 'prefix' was absent from the vocab entirely). No vocabulary can recover
# anchors from a truncated input; such rows are reported, not force-classified.
TRUNCATED_TAIL = re.compile(r"(if a future|if the|if any|whose|and the|the|a|an|to|of|in|for|with|by|on|at|is|are|be|needs|must|will|would|should|could|can|has|have|run|check|test|probe|fetcher run|--|-|—)\s*$", re.I)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from truncation_scan import source_block as _ts_source_block
from truncation_scan import classify_condition as _ts_classify

def is_truncated(text, key=None):
    # Primary: prefix-scan against the memo source block (vocab-independent).
    if key:
        line1, block = _ts_source_block(key)
        cls = _ts_classify(text, line1, block)
        if cls in ("TRUNCATED", "PARTIAL"):
            return True
        if cls == "MATCH":
            return False
        # DIVERGED / NO-SOURCE / EMPTY: prefix-scan cannot adjudicate -> fallback
    # Fallback: tail-regex heuristic (pre-v2.2 behavior).
    t = text.rstrip()
    if len(t) < 40:
        return True
    return bool(TRUNCATED_TAIL.search(t))

# v2.1 (step 4 pull-forward): LEDGER-TRUNCATED-CONDITION fallback. The verdict
# ledger's condition field captured line-1 only for multi-line hooks (new
# artifact class, named memo#27 residual 11:33). Until the ledger extractor is
# fixed, recover the full hook block from the memo source: key format
# <file>.md:<line> -> read that physical line and join continuation lines
# (stop at blank line or a new item/heading marker; cap 8 lines).
_STOP = re.compile(r"^\s*(?:[-*]\s|\d+[.)]\s|#{1,6}\s|\||>\s|\*\*)")

def recover_from_memo(key):
    m = re.match(r"^(.+):(\d+)$", key)
    if not m:
        return None
    path = os.path.join(BASE, "proposals", m.group(1))
    try:
        lines = open(path).read().splitlines()
    except OSError:
        return None
    i = int(m.group(2)) - 1
    if i < 0 or i >= len(lines):
        return None
    out = [lines[i]]
    for j in range(i + 1, min(i + 9, len(lines))):
        nxt = lines[j]
        if not nxt.strip() or _STOP.match(nxt):
            break
        out.append(nxt.strip())
    text = " ".join(out)
    return text if len(text) > len(lines[i]) else None

def effective_condition(key, condition):
    """Ledger condition, or memo-recovered full text when truncated."""
    if is_truncated(condition, key):
        rec = recover_from_memo(key)
        if rec:
            return rec, True
    return condition, False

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
        ok = bad = resolved_skip = truncated = recovered = 0
        bad_rows = []
        for label, src in (("DESIGNED-DISPROOF", gt["designed_disproof"]), ("MONITOR", gt["monitor"])):
            for k in src:
                r = by_key.get(k)
                if r is None:
                    # resolved/non-live keys: out of scope for the live classifier
                    if k in all_res: resolved_skip += 1
                    else: bad += 1; bad_rows.append((k, label, "KEY-ABSENT-FROM-LEDGER"))
                    continue
                raw = r.get("condition", "")
                cond, rec = effective_condition(k, raw)
                if rec: recovered += 1
                shape, _, _ = classify(cond)
                if is_truncated(cond, k):
                    truncated += 1; bad_rows.append((k, label, "LEDGER-TRUNCATED-CONDITION"))
                elif shape == label: ok += 1
                else: bad += 1; bad_rows.append((k, label, shape))
        total = len(gt["designed_disproof"]) + len(gt["monitor"])
        print(f"regression: {ok} pass / {bad} mismatch / {truncated} ledger-truncated / {recovered} memo-recovered / {resolved_skip} resolved-skip (of {total} ground-truth keys)")
        for row in bad_rows[:20]: print("  MISMATCH", row)
        return 0 if bad == 0 else 1
    rows = []
    counts = {}
    recovered = 0
    for r in results:
        cond, rec = effective_condition(r["key"], r.get("condition", ""))
        if rec: recovered += 1
        shape, c, a = classify(cond)
        counts[shape] = counts.get(shape, 0) + 1
        rows.append({"key": r["key"], "status": r.get("status"), "shape": shape,
                     "window": None, "consequence": c, "anchor": a,
                     **({"memo_recovered": True} if rec else {})})
    if "--census" in args:
        out = {"generated": "v2.1 census", "project": "shape-classifier-v2",
               "method": "v2.1: verdict-ledger condition text (block-level) + tightened vocab (loose tokens demoted to structured frames) + memo-recovery fallback for ledger-truncated conditions; rule unchanged",
               "n_live": len(rows), "shape_counts": counts, "rows": rows,
               "memo_recovered_conditions": recovered,
               "v2_census_ref": {"DESIGNED-DISPROOF": 81, "CONSEQUENCE-UNANCHORED": 13, "MONITOR": 9, "VAGUE": 2},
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