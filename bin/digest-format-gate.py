#!/usr/bin/env python3
"""digest-format-gate.py — build-time enforcement of the PINNED digest Sources format.

The 2026-12-21 prompt pin (digest job f4e3df0aaee7) fixed the canonical Sources
block as the exact default-markdown output of sources.py render_sources():

    ## Sources
    <blank line>
    [n] URL — Title        (URL FIRST, n = ledger id, sequential, no reordering)

This gate measures conformance mechanically (interfaces-without-enforcement
theme: the pin alone is an unenforced interface; this tool is the enforcement).

Checks per transcript:
  H  header spelling: '## Sources' (exact) vs variants ('Sources:', '**Sources**',
     '# Sources', missing entirely)
  B  blank line immediately after header
  O  line order: '[n] URL — Title' (URL-first) vs title-first vs 'N.' numbering
  S  ledger ids sequential from 1, no gaps/duplicates (reordering signal)

Usage:
  digest-format-gate.py [--dir DIR] [--file FILE] [--date YYYY-MM-DD] [--all] [--json]

Defaults: --dir ~/.hermes/cron/output/f4e3df0aaee7/ and checks the LATEST
transcript. --all checks every transcript (history census).

Exit codes: 0 = fully conforming, 3 = drift found (details on stdout),
2 = bad input (no transcript / no parseable sources block).
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_DIR = Path.home() / ".hermes" / "cron" / "output" / "f4e3df0aaee7"

HEADER_VARIANTS = [
    ("canonical", re.compile(r"^##\s+Sources\s*$")),
    ("colon", re.compile(r"^Sources:\s*$", re.I)),
    ("bold", re.compile(r"^\*\*Sources\*\*\s*$", re.I)),
    ("h1", re.compile(r"^#\s+Sources\s*$")),
    ("bare", re.compile(r"^\s*Sources\s*$")),
]

# A source line under the canonical format: [n] then URL first.
LINE_CANON = re.compile(r"^\[(\d+)\]\s+(https?://\S+)")
LINE_NUMDOT = re.compile(r"^(\d+)[.)]\s+\S+")          # 'N.' / 'N)' numbering
LINE_URLANY = re.compile(r"https?://")
LINE_TITLEFIRST = re.compile(r"^\[(\d+)\]\s+(?!\d)(?![\s]*https?://)\S")  # [n] non-URL start

NEXT_HEADING = re.compile(r"^#{1,6}\s")


def find_header(lines):
    """Return (index, variant) of the first Sources-header line, or (None, None)."""
    for i, ln in enumerate(lines):
        # skip the prompt-boilerplate mentions inside the job echo ('Sources:' in
        # instructions appears early, before the digest body; the real block is
        # the LAST header-like occurrence in the file).
        pass
    hits = []
    for i, ln in enumerate(lines):
        for name, rx in HEADER_VARIANTS:
            if rx.match(ln):
                hits.append((i, name))
                break
    if not hits:
        return None, None
    return hits[-1]  # last occurrence = the delivered block, not the prompt echo


def extract_block(lines, hidx):
    """Return (block_lines, blank_after_header) starting at header line hidx."""
    if hidx is None:
        return [], False
    blank_after = (hidx + 1 < len(lines) and lines[hidx + 1].strip() == "")
    block = []
    for ln in lines[hidx + 1:]:
        if NEXT_HEADING.match(ln) and not LINE_CANON.match(ln):
            break
        if ln.strip() == "":
            if block:            # blank line after block content ends the block
                break
            continue             # leading blank(s) skipped
        block.append(ln)
    return block, blank_after


def classify(block):
    """Return (order_verdict, ids_ok, findings)."""
    findings = []
    ids = []
    order = "canonical"
    for ln in block:
        m = LINE_CANON.match(ln)
        if m:
            ids.append(int(m.group(1)))
            continue
        if LINE_NUMDOT.match(ln):
            order = "N-dot numbering"
            findings.append("numbered '%s...'" % ln[:12])
            continue
        if LINE_URLANY.search(ln):
            order = "title-first"
            findings.append("URL not first: %s" % ln[:60])
            continue
        findings.append("unparseable source line: %s" % ln[:60])
    if order == "canonical" and ids:
        expect = list(range(1, len(ids) + 1))
        if ids != expect:
            findings.append("ledger ids not sequential 1..%d: %s" % (len(ids), ids))
    return order, (ids == list(range(1, len(ids) + 1)) if ids else None), findings


def check_file(path):
    lines = path.read_text(errors="replace").splitlines()
    hidx, variant = find_header(lines)
    res = {"file": path.name, "header": variant, "blank_after_header": None,
           "order": None, "n_sources": 0, "ids_sequential": None,
           "findings": [], "verdict": None}
    if hidx is None:
        res["verdict"] = "NO-SOURCES-BLOCK"
        # distinguish a failed run (traceback in transcript) from a silent omission
        if any("Traceback (most recent call last)" in l for l in lines):
            res["findings"].append("run failed (traceback present); no delivered block")
        else:
            res["findings"].append("no Sources header anywhere in transcript")
        return res
    block, blank_after = extract_block(lines, hidx)
    res["blank_after_header"] = blank_after
    res["n_sources"] = len(block)
    order, ids_ok, findings = classify(block)
    res["order"] = order
    res["ids_sequential"] = ids_ok
    res["findings"] = findings
    if not block:
        res["verdict"] = "EMPTY-BLOCK"
        res["findings"].append("header present but zero source lines")
        return res
    ok = (variant == "canonical" and blank_after and order == "canonical"
          and ids_ok and not findings)
    res["verdict"] = "CONFORMING" if ok else "DRIFT"
    if variant != "canonical":
        res["findings"].insert(0, "header %r != '## Sources'" % variant)
    if not blank_after:
        res["findings"].insert(0, "no blank line after header")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(DEFAULT_DIR))
    ap.add_argument("--file")
    ap.add_argument("--date")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    d = Path(a.dir)
    if a.file:
        files = [Path(a.file)]
    elif a.date:
        files = sorted(d.glob(a.date + "_*.md"))
        if not files:
            print("no transcript for %s in %s" % (a.date, d), file=sys.stderr)
            return 2
    else:
        files = sorted(f for f in d.glob("*.md")
                       if re.match(r"\d{4}-\d{2}-\d{2}_", f.name))
        if a.all:
            pass
        elif files:
            files = files[-1:]
    if not files or not files[0].exists():
        print("no transcript found in %s" % d, file=sys.stderr)
        return 2

    results = [check_file(f) for f in files]
    drift = [r for r in results if r["verdict"] not in ("CONFORMING",)]
    missing = [r for r in results if r["verdict"].startswith(("NO-", "EMPTY"))]
    if a.json:
        print(json.dumps({"results": results,
                          "drift": len(drift), "total": len(results),
                          "missing": len(missing)}, indent=1))
    else:
        for r in results:
            mark = {"CONFORMING": "PASS", "DRIFT": "DRIFT",
                    "NO-SOURCES-BLOCK": "MISS", "EMPTY-BLOCK": "MISS"}[r["verdict"]]
            print("[%s] %s  header=%s order=%s n=%d" %
                  (mark, r["file"], r["header"], r["order"], r["n_sources"]))
            for fnd in r["findings"]:
                print("       - %s" % fnd)
        if drift:
            print("VERDICT: %d/%d drift (conforming=%d, missing/empty=%d)" %
                  (len(drift), len(results), len(results) - len(drift), len(missing)))
        else:
            print("VERDICT: all %d conforming" % len(results))
    if drift:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())