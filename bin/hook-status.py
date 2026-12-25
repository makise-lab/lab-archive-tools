#!/usr/bin/env python3
"""hook-status.py — step 2 of hook-registry-census: cross-reference every
extracted falsification hook (state/hook-inventory.json) against the lab
notebook for firing evidence.

Read-only. Writes a NEW state file state/hook-status.json (step-1 inventory
is never mutated). For each hook item:
  - parses the memo date from the filename
  - extracts signal tokens (memo stem terms + hyphenated technical terms +
    gate names appearing in the hook text)
  - scans notebook lines dated >= memo date for token hits, ranks them
  - emits candidate evidence lines (line no + excerpt) and a provisional
    status: CANDIDATE (>=1 evidence line w/ >=2 distinct tokens),
    WEAK (1 token hit only), or NO-EVIDENCE

Usage:
  python3 hook-status.py            # full cross-ref, writes state/hook-status.json
  python3 hook-status.py --show N   # print top-N ranked candidates only
  python3 hook-status.py --memo <stem-substring> --line <int>  # one hook's evidence
"""
import json, os, re, sys, argparse
from datetime import date

LAB = os.path.expanduser("~/lab-archive")
INV = os.path.join(LAB, "state", "hook-inventory.json")
NOTEBOOK = os.path.expanduser("~/lab-notebook.md")
OUT = os.path.join(LAB, "state", "hook-status.json")

LINE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})\s+(\S+)")
STOP = {
    "falsification", "falsification-hook", "falsification-hooks", "hook",
    "hooks", "step", "note", "the", "and", "for", "with", "any", "all",
    "one", "two", "three", "tick", "memo", "future", "next", "same",
    "2026-12-25", "2026-12-24", "2026-12-23",
}
TECH_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b")
DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2}|\d{2}-\d{2}\b)")


def memo_date(fname):
    m = re.search(r"(\d{4}-\d{2}-\d{2})", fname)
    if m:
        try:
            return date.fromisoformat(m.group(1))
        except ValueError:
            pass
    return date(2026, 12, 1)


def tokens_for(item):
    stem = item["file"].rsplit("-20", 1)[0]  # drop date suffix
    toks = set()
    for part in stem.split("-"):
        if len(part) >= 4 and part.lower() not in STOP:
            toks.add(part.lower())
    text = item["text"]
    for m in TECH_RE.finditer(text):
        t = m.group(0).lower()
        if len(t) >= 5 and t not in STOP:
            toks.add(t)
    # gate/tool names explicitly named in the hook text
    for g in ("state-lint", "notebook-lint", "tool-smoke", "build-archive",
              "alarm-ledger", "dedup-probe", "sc-conc", "kev-dec", "frr-rerun",
              "surface-drift", "decisions-drift", "lint-gate", "vocab-drift"):
        if g in text.lower():
            toks.add(g)
    toks.discard(stem)  # stem itself is covered by parts
    return sorted(toks)


def load_notebook():
    rows = []
    with open(NOTEBOOK, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            m = LINE_RE.match(line)
            if m:
                try:
                    d = date.fromisoformat(m.group(1))
                except ValueError:
                    continue
                rows.append((i, d, line.rstrip()))
    return rows


def cross_ref(items, nb_rows):
    results = []
    for it in items:
        md = memo_date(it["file"])
        toks = tokens_for(it)
        lower_toks = set(toks)
        hits = []
        for lineno, d, text in nb_rows:
            if d < md:
                continue
            low = text.lower()
            matched = [t for t in lower_toks if t in low]
            if len(matched) >= 2:
                hits.append({"line": lineno, "date": str(d),
                             "tokens": sorted(matched)[:6],
                             "excerpt": text[:180]})
        hits.sort(key=lambda h: (-len(h["tokens"]), h["line"]))
        status = "CANDIDATE" if hits else "NO-EVIDENCE"
        results.append({
            "file": it["file"], "line": it["line"],
            "memo_date": str(md), "tokens": toks,
            "fired_heuristic_step1": it["fired_heuristic"],
            "status": status, "evidence_top3": hits[:3],
            "hook_excerpt": it["text"][:200],
        })
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", type=int, default=0)
    ap.add_argument("--memo", default=None)
    ap.add_argument("--line", type=int, default=None)
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    inv = json.load(open(INV))
    items = inv["items"]
    if args.memo:
        items = [i for i in items if args.memo in i["file"]]
        if args.line is not None:
            items = [i for i in items if i["line"] == args.line]
    nb = load_notebook()
    results = cross_ref(items, nb)

    cand = [r for r in results if r["status"] == "CANDIDATE"]
    print(f"hook-status: {len(results)} hooks cross-referenced vs {len(nb)} dated notebook lines")
    print(f"  CANDIDATE: {len(cand)}   NO-EVIDENCE: {len(results) - len(cand)}")
    if args.memo or args.line:
        for r in results:
            print(f"\n== {r['file']}:{r['line']} [{r['status']}] ==")
            print("   tokens:", ", ".join(r["tokens"]))
            for h in r["evidence_top3"]:
                print(f"   L{h['line']} ({h['date']}) toks={h['tokens']}: {h['excerpt']}")
    elif args.show:
        for r in cand[:args.show]:
            print(f"\n== {r['file']}:{r['line']} ==")
            print("   tokens:", ", ".join(r["tokens"][:10]))
            for h in r["evidence_top3"]:
                print(f"   L{h['line']} ({h['date']}) toks={h['tokens']}: {h['excerpt']}")
    else:
        if not args.no_write:
            out = {"generated": __import__("datetime").datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "tool": "hook-status.py step2 (notebook cross-ref)",
                   "total": len(results), "candidates": len(cand),
                   "results": results}
            tmp = OUT + ".tmp"
            with open(tmp, "w") as f:
                json.dump(out, f, ensure_ascii=False, indent=1)
            os.replace(tmp, OUT)
            print(f"wrote {OUT}")
        # summary table
        for r in sorted(cand, key=lambda x: x["file"]):
            print(f"  CAND {r['file']}:{r['line']} ev={len(r['evidence_top3'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())