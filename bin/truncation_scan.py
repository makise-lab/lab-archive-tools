#!/usr/bin/env python3
"""prefix-scan truncation detector — v1 (step 1 of truncation-detector-hardening).

Vocabulary-independent instrument replacing/augmenting the TRUNCATED_TAIL
regex blind spot (registry-watch:69 ended in 'prefix', a word absent from
the regex vocab, so the regex missed it; the prefix-scan caught it).

Method (proven in ledger-truncation-repair, 2026-12-27 12:17 CET):
  A ledger condition is LINE-1-TRUNCATED iff, after normalization, it equals
  ONLY the first physical line of its memo source block while the full block
  (line + continuation lines, whitespace-joined) is longer. Normalization:
  lowercase, collapse whitespace, strip leading list/bold markers from the
  source ("- ", "**X:** ", "1. ", "> ", "* ").

Classification of a live condition against its source block:
  MATCH      - normalized condition == normalized full block
  TRUNCATED  - normalized condition == normalized line 1, block longer
  PARTIAL    - normalized condition is a strict prefix of the block
               (captured >0 but <all of line 1, or line1+partial line2)
  DIVERGED   - neither; curated/edited text, prefix-scan cannot adjudicate

Usage:
  python3 truncation_scan.py --census           # all live conditions
  python3 truncation_scan.py --key FILE.md:LINE # one condition (verbose)
  python3 truncation_scan.py --selftest         # 3 known historical cases

Stdlib only. Exit codes: census/selftest 0 = no TRUNCATED/PARTIAL found,
1 = at least one flagged row.
"""
import json
import os
import re
import sys

BASE = os.path.expanduser("~/lab-archive")
STATE = os.path.join(BASE, "state")
PROPOSALS = os.path.join(BASE, "proposals")

# continuation-line stop marker (same semantics as shape-classify.recover_from_memo)
_STOP = re.compile(r"^\s*(?:[-*]\s|\d+[.)]\s|#{1,6}\s|\||>\s|\*\*)")
# leading list/bold/quote markers to strip for normalization
_MARKER = re.compile(r"^\s*(?:[-*]\s+|\d+[.)]\s+|>\s+|\*\*[^*]*:\*\*\s*|\*\*)")
_MAX_CONT = 8


def norm(text):
    """Normalize for prefix comparison: strip markers (iteratively, for
    '- **H-name:** text' double markers), lowercase, collapse ws."""
    t = text.strip()
    prev = None
    while prev != t:  # strip nested markers until stable
        prev = t
        t = _MARKER.sub("", t)
    t = " ".join(t.split())
    return t.lower()


def source_block(key):
    """Return (line1, full_block_text) for a '<file>.md:<line>' key, or (None, None)."""
    m = re.match(r"^(.+):(\d+)$", key)
    if not m:
        return None, None
    path = os.path.join(PROPOSALS, m.group(1))
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except OSError:
        return None, None
    i = int(m.group(2)) - 1
    if i < 0 or i >= len(lines):
        return None, None
    out = [lines[i]]
    for j in range(i + 1, min(i + 1 + _MAX_CONT, len(lines))):
        nxt = lines[j]
        if not nxt.strip() or _STOP.match(nxt):
            break
        out.append(nxt.strip())
    return lines[i], " ".join(out)


def classify_condition(condition, line1, block):
    """Classify a ledger condition against its source block."""
    if line1 is None:
        return "NO-SOURCE"
    c = norm(condition)
    l1 = norm(line1)
    blk = norm(block)
    if not c:
        return "EMPTY"
    if c == blk:
        return "MATCH"
    if c == l1 and len(blk) > len(l1):
        return "TRUNCATED"
    if blk.startswith(c) and len(c) < len(blk):
        return "PARTIAL"
    return "DIVERGED"


def load_live():
    d = json.load(open(os.path.join(STATE, "hook-verdicts.json"), encoding="utf-8"))
    return [r for r in d["results"] if r.get("live")]


def census(verbose=False):
    live = load_live()
    counts = {}
    flagged = []
    for r in live:
        line1, block = source_block(r["key"])
        cls = classify_condition(r.get("condition", ""), line1, block)
        counts[cls] = counts.get(cls, 0) + 1
        if cls in ("TRUNCATED", "PARTIAL"):
            flagged.append((r["key"], cls, r.get("condition", "")[:100]))
        elif verbose and cls == "DIVERGED":
            flagged.append((r["key"], "DIVERGED", r.get("condition", "")[:100]))
    print(f"census: {len(live)} live conditions")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
    for key, cls, cond in flagged:
        print(f"  FLAG {cls} {key} | {cond}")
    return counts, flagged


def selftest():
    """Regression on the 3 known historical line-1 truncations (ledger-truncation-repair).

    Fixture = the physical line 1 of each source block (what the broken
    extractor captured). Expect TRUNCATED; the live (repaired) condition
    must classify MATCH or DIVERGED-but-not-truncated.
    """
    keys = [
        "energy-data-fallback-2026-12-26.md:104",
        "notebook-index-2026-12-26.md:75",
        "registry-watch-completion-2026-12-26.md:69",
    ]
    ok = bad = 0
    by_key = {r["key"]: r for r in load_live()}
    for key in keys:
        line1, block = source_block(key)
        if line1 is None:
            print(f"  SELFTTEST SKIP {key}: source unreadable")
            bad += 1
            continue
        # fixture: truncated capture == line 1 only
        cls_fix = classify_condition(line1, line1, block)
        r = by_key.get(key)
        cls_live = classify_condition(r["condition"], line1, block) if r else "ABSENT"
        good_fix = cls_fix == "TRUNCATED"
        good_live = cls_live in ("MATCH", "DIVERGED", "PARTIAL") and cls_live != "TRUNCATED"
        print(f"  selftest {key}: line1-fixture -> {cls_fix} ({'OK' if good_fix else 'BAD'});"
              f" live condition -> {cls_live} ({'OK' if good_live else 'BAD'})")
        ok += good_fix + good_live
        bad += (not good_fix) + (not good_live)
    print(f"selftest: {ok} ok / {bad} bad")
    return bad == 0


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return 0 if selftest() else 1
    # --truncated-only (added 2027-01-01 13:0x CET tick, gateable-now-wiring
    # step 3): alarm mode for build wiring. PARTIAL conditions are a
    # persistent benign class (ledger conditions capture the operational
    # claim = a faithful prefix of the source block; the block carries
    # trailing commentary). The tool's namesake failure class is
    # TRUNCATED (condition == line 1 only, continuation lost). In this
    # mode only TRUNCATED sets rc1; PARTIAL rows print as INFO.
    trunc_only = "--truncated-only" in args
    quiet = "--quiet" in args
    if "--key" in args:
        key = args[args.index("--key") + 1]
        r = next((x for x in load_live() if x["key"] == key), None)
        if r is None:
            print(f"key not live: {key}")
            return 1
        line1, block = source_block(key)
        cls = classify_condition(r.get("condition", ""), line1, block)
        print(f"{key}: {cls}")
        print(f"  line1: {line1}")
        print(f"  block: {block}")
        return 0 if cls not in ("TRUNCATED", "PARTIAL") else 1
    counts, flagged = census()
    if trunc_only:
        hard = [f for f in flagged if f[1] == "TRUNCATED"]
        info = [f for f in flagged if f[1] == "PARTIAL"]
    else:
        hard = [f for f in flagged if f[1] in ("TRUNCATED", "PARTIAL")]
    if quiet:
        mode = "truncated-only" if trunc_only else "full"
        print("truncation-scan: %s | conditions=%d %s | TRUNCATED=%d "
              "PARTIAL=%d(INFO in truncated-only)"
              % (mode, sum(counts.values()),
                 " ".join("%s=%d" % kv for kv in sorted(counts.items())),
                 counts.get("TRUNCATED", 0), counts.get("PARTIAL", 0)))
        if trunc_only:
            for f in info:
                print("truncation-scan: INFO PARTIAL %s" % f[0])
    return 0 if not hard else 1


if __name__ == "__main__":
    sys.exit(main())