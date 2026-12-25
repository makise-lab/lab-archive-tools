#!/usr/bin/env python3
"""hook-inventory.py - central inventory of falsification hooks pinned in proposals.

The lab pins falsification hooks in ~20 memo files (36 mentions as of 2026-12-25)
but has no central record of which hooks exist, which have FIRED, and which are
still pending. This tool extracts every hook-bearing section/line from
proposals/*.md and emits a JSON inventory (state/hook-inventory.json).

Scope of step 1 (this version): EXTRACTION + CLASSIFICATION ONLY.
  - class "section": hook text under a '## Falsification hook(s)' heading
  - class "inline":  a line containing 'falsification hook' elsewhere
  - fired: heuristically true if the memo text itself records a firing
    (e.g. 'hook ... fires', 'partially fires', 'RESOLVED', 'CLOSED') - the
    notebook-cross-reference pass is step 2.

Stdlib only. Read-only over proposals; writes state/hook-inventory.json atomically.
"""
import json, os, re, sys, datetime

LAB = os.path.expanduser("~/lab-archive")
PROPOSALS = os.path.join(LAB, "proposals")
OUT = os.path.join(LAB, "state", "hook-inventory.json")

FIRED_PAT = re.compile(
    r"(partially fires|hook [A-C]?(?: partially)? fires|fired|FIRED|RESOLVED|CLOSED|stands:)",
    re.I,
)

def extract():
    items = []
    for fn in sorted(os.listdir(PROPOSALS)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(PROPOSALS, fn)
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        lines = text.split("\n")
        # section-mode: capture lines under a falsification-hook heading
        in_sec = False
        sec_buf = []
        sec_start = None
        for i, ln in enumerate(lines, 1):
            heading = re.match(r"^#{2,3}\s*(Falsification hooks?)\b", ln, re.I)
            if heading:
                # flush previous section
                if in_sec and sec_buf:
                    items.append(mk(fn, sec_start, "section", "\n".join(sec_buf)))
                in_sec, sec_buf, sec_start = True, [], i
                continue
            if in_sec:
                if re.match(r"^#{1,3}\s", ln) and not re.match(r"^#{2,3}\s*Falsification", ln, re.I):
                    items.append(mk(fn, sec_start, "section", "\n".join(sec_buf)))
                    in_sec = False
                    continue
                sec_buf.append(ln)
        if in_sec and sec_buf:
            items.append(mk(fn, sec_start, "section", "\n".join(sec_buf)))
        # inline-mode: lines mentioning the phrase, not inside a captured section
        covered = set()
        for it in items:
            if it["file"] == fn:
                covered.update(range(it["line"], it["line"] + it["text"].count("\n") + 1))
        for i, ln in enumerate(lines, 1):
            if re.search(r"falsification hook", ln, re.I) and i not in covered:
                items.append(mk(fn, i, "inline", ln.strip()))
    return items

def mk(fn, line, klass, text):
    fired = bool(FIRED_PAT.search(text))
    return {
        "file": fn,
        "line": line,
        "class": klass,
        "fired_heuristic": fired,
        "text": text.strip()[:2000],
    }

def main():
    items = extract()
    inv = {
        "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": "hook-inventory.py step1 (extraction only)",
        "total": len(items),
        "sections": sum(1 for i in items if i["class"] == "section"),
        "inline": sum(1 for i in items if i["class"] == "inline"),
        "fired_heuristic": sum(1 for i in items if i["fired_heuristic"]),
        "items": items,
    }
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(inv, f, indent=1, ensure_ascii=False)
    os.replace(tmp, OUT)
    print(f"hook-inventory: {inv['total']} hooks ({inv['sections']} sections, {inv['inline']} inline), "
          f"fired-heuristic {inv['fired_heuristic']} -> {OUT}")
    # brief per-file summary
    from collections import Counter
    c = Counter(i["file"] for i in items)
    for fn, n in c.most_common():
        print(f"  {n:2d}  {fn}")

if __name__ == "__main__":
    main()