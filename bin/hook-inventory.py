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

def _is_hook_heading(ln):
    """True for '## Falsification hooks', '**Falsification hooks (pinned):**',
    'Falsification hooks:' - phrase (+ optional parenthetical + optional colon)
    after stripping markdown decoration. Hardening 2026-12-25 (backlog #50):
    bold/plain heading forms were previously missed and collapsed to a single
    inline item."""
    s = ln.strip()
    s = re.sub(r"^#{1,6}\s*", "", s)
    s = s.replace("**", "")
    # numbered-section prefixes ('4. Falsification hooks') must not defeat the
    # match (H24 bundle root cause, 2026-12-27 hook-bundle-split step2)
    s = re.sub(r"^\d+[.)]\s+", "", s)
    return bool(re.match(r"^(Falsification hooks?)(?:\s*\([^)]*\))?\s*:?\s*$", s, re.I))


_LIST_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+\S")

# hook-ID-labeled paragraph form: 'H18-1: ...' or '**H20-1:** ...' at chunk start.
# Root cause of the 5 section-bundles (2026-12-27 hook-bundle-split step2):
# paragraph-separated hooks carry no list marker, so _split_list_items missed
# them and the whole body collapsed into ONE inventory item.
_HOOK_PARA_RE = re.compile(r"^\s*(?:\*\*)?H\d+(?:-\d+)?(?:\*\*)?\s*[:.]", re.I)


def _split_paragraph_hooks(body):
    """body: list of (lineno, text). Split on blank lines; return
    [(start_lineno, [lines])] for chunks that start with a hook-ID label.
    Returns [] unless EVERY non-empty chunk is hook-labeled (never partially
    split - a mixed body stays one section item)."""
    chunks = []
    cur = None
    for lineno, bln in body:
        if bln.strip() == "":
            if cur:
                chunks.append(cur)
                cur = None
        else:
            if cur is None:
                cur = [lineno, []]
            cur[1].append(bln)
    if cur:
        chunks.append(cur)
    if len(chunks) < 2:
        return []
    if not all(_HOOK_PARA_RE.match(c[1][0]) for c in chunks):
        return []
    return chunks


def _split_list_items(body):
    """body: list of (lineno, text). Return [(start_lineno, [lines])] for each
    top-level list item, joining indented continuation lines."""
    out = []
    cur = None
    k = 0
    while k < len(body):
        lineno, bln = body[k]
        if _LIST_ITEM_RE.match(bln) and not bln.lstrip().startswith("#"):
            if cur:
                out.append(cur)
            cur = [lineno, [bln]]
        elif cur is not None:
            if bln.startswith((" ", "\t")):
                cur[1].append(bln)
            elif bln.strip() == "" and k + 1 < len(body) and body[k + 1][1].startswith((" ", "\t")):
                cur[1].append(bln)
            else:
                out.append(cur)
                cur = None
        k += 1
    if cur:
        out.append(cur)
    return out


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
        n = len(lines)
        covered = set()
        i = 0
        while i < n:
            ln = lines[i]
            if _is_hook_heading(ln):
                # collect section body until next heading or bold-label line
                body = []
                j = i + 1
                while j < n:
                    l2 = lines[j]
                    if re.match(r"^\s*#{1,6}\s", l2):
                        break
                    if re.match(r"^\s*\*\*[^*]+\*\*", l2):
                        break
                    body.append((j + 1, l2))
                    j += 1
                list_items = _split_list_items(body)
                if list_items:
                    # hardening: emit each list item as its own hook
                    for start, buf in list_items:
                        items.append(mk(fn, start, "list-item", "\n".join(buf)))
                        covered.update(range(start, start + len(buf)))
                    covered.add(i + 1)  # heading line consumed
                elif body:
                    # hook-bundle-split step2 (2026-12-27): paragraph-form
                    # 'HNN-M:' hooks separated by blank lines split per chunk
                    para_items = _split_paragraph_hooks(body)
                    if para_items:
                        for start, buf in para_items:
                            items.append(mk(fn, start, "list-item", "\n".join(buf)))
                            covered.update(range(start, start + len(buf)))
                        covered.add(i + 1)  # heading line consumed
                    else:
                        items.append(mk(fn, i + 1, "section", "\n".join(b for _, b in body)))
                        covered.update(range(i + 1, i + 1 + len(body)))
                else:
                    items.append(mk(fn, i + 1, "section", ln))
                    covered.add(i + 1)
                i = j
                continue
            i += 1
        # inline-mode: lines mentioning the phrase, not covered above
        for idx, ln2 in enumerate(lines, 1):
            if re.search(r"falsification hook", ln2, re.I) and idx not in covered:
                items.append(mk(fn, idx, "inline", ln2.strip()))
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