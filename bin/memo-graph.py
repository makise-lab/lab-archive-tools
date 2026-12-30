#!/usr/bin/env python3
"""memo-graph.py — citation graph over the lab-archive memo series.

Parses every *.md in the proposals directory, extracts its own memo number
(from the title line), and its outgoing references (both 'memo #N' mentions
and '<stem>-2026-<date>.md' filename mentions), builds a directed citation
graph, and reports hubs, orphans and number collisions.

memo#N resolution sources, in priority order:
  1. memo file title lines ('Memo #N' / 'Theme memo #N')
  2. series-index addendum headings ('### Memo #N — slug') resolved by
     slug prefix against live filenames
  3. series-index addendum lines co-locating a filename and 'memo #N'

--validate checks known derivation chains from the notebook history.

Exit codes: 0 ok, 1 validation failure, 2 usage/IO error.
Stdlib only. Append-only tool (never writes into the corpus).
"""
import os
import re
import sys
import glob

DEFAULT_DIR = os.path.expanduser("~/lab-archive/proposals")

MEMNO_RE = re.compile(r"[Mm]emo\s*#(\d+)")
FILE_REF_RE = re.compile(r"\b([a-z0-9]+(?:-[a-z0-9]+)+)-2026-(\d{2}-\d{2})\.md\b")
TITLE_RE = re.compile(r"[Mm]emo\s*#(\d+)")
IDX_HEAD_RE = re.compile(r"^###\s+[Mm]emo\s*#(\d+)\s*[—–-]+\s*([A-Za-z0-9-]+)", re.M)
IDX_FILE_FIRST_RE = re.compile(
    r"([a-z0-9]+(?:-[a-z0-9]+)+-2026-\d{2}-\d{2}\.md)[^\n]*?[Mm]emo\s*#(\d+)")
IDX_MEMO_FIRST_RE = re.compile(
    r"[Mm]emo\s*#(\d+)[^\n]*?([a-z0-9]+(?:-[a-z0-9]+)+-2026-\d{2}-\d{2}\.md)")


def load(dirpath):
    files = sorted(glob.glob(os.path.join(dirpath, "*.md")))
    if not files:
        print(f"memo-graph: no .md files in {dirpath}", file=sys.stderr)
        sys.exit(2)
    nodes = {}
    for f in files:
        base = os.path.basename(f)
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print(f"memo-graph: read error {f}: {e}", file=sys.stderr)
            sys.exit(2)
        head = "\n".join(text.splitlines()[:5])
        m = TITLE_RE.search(head)
        nodes[base] = {"memo_no": int(m.group(1)) if m else None,
                       "text": text, "is_index": "series-index" in base}
    num2files = {}
    for base, n in nodes.items():
        if n["memo_no"] is not None:
            num2files.setdefault(n["memo_no"], []).append(base)

    # index-derived mappings (addenda)
    idx = os.path.join(dirpath, "synthesis-series-index-2026-12-18.md")
    idx_mappings = []
    if os.path.exists(idx):
        itext = open(idx, encoding="utf-8", errors="replace").read()
        for m in IDX_HEAD_RE.finditer(itext):
            no, slug = int(m.group(1)), m.group(2).lower()
            cands = [b for b in nodes
                     if b.startswith(slug + "-2026-") or b == slug + ".md"]
            if len(cands) == 1:
                idx_mappings.append((no, cands[0], "idx-head"))
        for m in IDX_FILE_FIRST_RE.finditer(itext):
            idx_mappings.append((int(m.group(2)), m.group(1), "idx-line"))
        for m in IDX_MEMO_FIRST_RE.finditer(itext):
            idx_mappings.append((int(m.group(1)), m.group(2), "idx-line"))
    # idx-line filenames may carry a date that no longer matches the live
    # file (renames); fall back to unique stem-prefix match, else skip.
    for no, cand, kind in idx_mappings:
        if cand not in nodes:
            stem = re.sub(r"-2026-\d{2}-\d{2}\.md$", "", cand)
            cands = [b for b in nodes if b.startswith(stem + "-2026-")]
            if len(cands) == 1:
                cand = cands[0]
            else:
                continue
        if cand not in num2files.setdefault(no, []):
            num2files[no].append(cand)
    return nodes, num2files


def build_edges(nodes, num2files):
    edges = []  # (src, dst, kind, ref)
    unresolved = []
    for base, n in nodes.items():
        body = n["text"]
        for m in MEMNO_RE.finditer(body):
            no = int(m.group(1))
            if no == n["memo_no"]:
                continue  # self-reference
            targets = [t for t in num2files.get(no, []) if t != base]
            if len(targets) == 1:
                edges.append((base, targets[0], "memo#", f"#{no}"))
            elif len(targets) > 1:
                for t in targets:
                    edges.append((base, t, "memo#-ambig", f"#{no}"))
            else:
                unresolved.append((base, f"memo#{no}"))
        for m in FILE_REF_RE.finditer(body):
            stem, date = m.group(1), m.group(2)
            cand = f"{stem}-2026-{date}.md"
            if cand in nodes and cand != base:
                edges.append((base, cand, "filename", cand))
    seen = {}
    for e in edges:
        key = (e[0], e[1])
        if key not in seen:
            seen[key] = e
    return list(seen.values()), unresolved


def adjudicate_orphans(nodes, orphans):
    """Classify each orphan: memo-class (memo #N in title head),
    ambiguous (memo #N in body only - title-line extraction missed it),
    or record-class (no memo number anywhere). Step-2 of memo-citation-graph."""
    memo_class, ambiguous, record_class = [], [], []
    for b in sorted(orphans):
        text = nodes[b]["text"]
        head = "\n".join(text.splitlines()[:5])
        m = TITLE_RE.search(head)
        if m:
            memo_class.append({"file": b, "memo_no": int(m.group(1))})
            continue
        bm = TITLE_RE.search(text)
        if bm:
            ambiguous.append({"file": b, "memo_no_body": int(bm.group(1))})
        else:
            record_class.append(b)
    return {"memo_class": memo_class, "ambiguous_body_only": ambiguous,
            "record_class": record_class}


def report(nodes, edges, unresolved, num2files):
    indeg, outdeg = {}, {}
    for s, d, *_ in edges:
        outdeg[s] = outdeg.get(s, 0) + 1
        indeg[d] = indeg.get(d, 0) + 1
    hubs = sorted(nodes, key=lambda b: indeg.get(b, 0), reverse=True)[:10]
    orphans = [b for b in nodes
               if indeg.get(b, 0) == 0 and outdeg.get(b, 0) == 0
               and not nodes[b]["is_index"]]
    collisions = {k: v for k, v in num2files.items() if len(v) > 1}
    print(f"memo-graph: nodes={len(nodes)} edges={len(edges)} "
          f"unresolved_memo_refs={len(unresolved)} "
          f"number_collisions={len(collisions)}")
    print("\n== top hubs (in-degree) ==")
    for h in hubs:
        print(f"  {indeg.get(h,0):3d}  {h}")
    print(f"\n== orphans (in0/out0, non-index): {len(orphans)} ==")
    for o in sorted(orphans):
        print(f"  {o}")
    adj = adjudicate_orphans(nodes, orphans)
    print(f"\n== orphan adjudication: memo-class={len(adj['memo_class'])} "
          f"ambiguous={len(adj['ambiguous_body_only'])} "
          f"record-class={len(adj['record_class'])} ==")
    for m in adj["memo_class"]:
        print(f"  MEMO-CLASS #{m['memo_no']}: {m['file']}")
    for a in adj["ambiguous_body_only"]:
        print(f"  AMBIGUOUS (body-only #{a['memo_no_body']}): {a['file']}")
    if collisions:
        print("\n== memo-number collisions ==")
        for k, v in sorted(collisions.items()):
            print(f"  #{k}: {v}")
    if unresolved:
        print(f"\n== unresolved memo# refs (first 15 of {len(unresolved)}) ==")
        for u in unresolved[:15]:
            print(f"  {u[0]} -> {u[1]}")
    return {"nodes": len(nodes), "edges": len(edges),
            "orphans": sorted(orphans),
            "orphan_adjudication": adj,
            "hubs": [{"file": h, "indeg": indeg.get(h, 0)} for h in hubs],
            "collisions": {str(k): v for k, v in collisions.items()},
            "unresolved_count": len(unresolved)}


def validate(nodes, edges):
    """Check known derivation chains from notebook history."""
    fails = []
    out_by_src = {}
    for s, d, kind, ref in edges:
        out_by_src.setdefault(s, []).append((d, kind, ref))

    # V1: enforcement-chain FINAL (memo #54) cites memo #52
    #     (enforcement-layer-audit; named in its own Sources line)
    src = "enforcement-chain-synthesis-2026-12-29.md"
    cites = out_by_src.get(src, [])
    has52 = any(d == "enforcement-layer-audit-2026-12-29.md" for d, _, _ in cites)
    print(f"V1 {src} -> enforcement-layer-audit (memo#52): "
          f"{'PASS' if has52 else 'FAIL'} (out-degree {len(cites)})")
    if not has52:
        fails.append("V1")

    # V2: consolidation-bridge (memo #56) cites >=2 distinct memos
    src2 = "consolidation-bridge-memo-2026-12-30.md"
    c2 = out_by_src.get(src2, [])
    ok2 = len(c2) >= 2
    print(f"V2 {src2} out-degree>=2: {'PASS' if ok2 else 'FAIL'} "
          f"(out-degree {len(c2)})")
    if not ok2:
        fails.append("V2")

    # V3: replication-gap (memo #59) cites its same-day siblings memo#56/57
    #     (its Sources/Next-step lines reference both by number)
    src3 = "replication-gap-memo-2026-12-30.md"
    c3 = {d for d, _, _ in out_by_src.get(src3, [])}
    ok3 = bool(c3 & {"consolidation-bridge-memo-2026-12-30.md",
                     "readout-cessation-synthesis-2026-12-30.md"})
    print(f"V3 {src3} cites sibling memo#56/57: {'PASS' if ok3 else 'FAIL'} "
          f"(out-edges: {sorted(c3)[:6]})")
    if not ok3:
        fails.append("V3")

    print(f"\nvalidate: {'ALL PASS' if not fails else 'FAIL ' + ','.join(fails)}")
    return 1 if fails else 0


def main():
    args = sys.argv[1:]
    dirpath = DEFAULT_DIR
    if "--dir" in args:
        dirpath = args[args.index("--dir") + 1]
    do_validate = "--validate" in args
    as_json = "--json" in args
    if not os.path.isdir(dirpath):
        print(f"memo-graph: not a directory: {dirpath}", file=sys.stderr)
        sys.exit(2)
    nodes, num2files = load(dirpath)
    edges, unresolved = build_edges(nodes, num2files)
    if as_json:
        import json
        touched = {e[0] for e in edges} | {e[1] for e in edges}
        orph = sorted(b for b in nodes if b not in touched)
        print(json.dumps({"nodes": len(nodes), "edges": len(edges),
                          "orphans": orph,
                          "orphan_adjudication": adjudicate_orphans(nodes, orph),
                          "unresolved_count": len(unresolved)}, indent=1))
        sys.exit(0)
    report(nodes, edges, unresolved, num2files)
    if do_validate:
        sys.exit(validate(nodes, edges))


if __name__ == "__main__":
    main()