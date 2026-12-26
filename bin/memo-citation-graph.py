#!/usr/bin/env python3
"""memo-citation-graph.py — map the INTERNAL citation surface of the memo corpus.

citation-index.py maps rec-NN references; note-citation-index.py maps
content-based note citations. Neither maps memo -> memo FILENAME edges,
although proposals/*.md carry ~196 such tokens (verified 2026-12-26).

This tool answers: which memos are LOAD-BEARING (cited by many), which are
ORPHANS (cite nothing, cited by nothing), which citations DANGL (cite a
memo filename that does not exist), and whether any citation CYCLES exist.

Corpora scanned (read-only):
  ~/lab-archive/proposals/*.md   (memo -> memo edges, source 'memo')
  ~/lab-notebook.md              (notebook -> memo edges, source 'notebook')

Node set = every proposals/*.md stem. A citation token resolves to a node
by (1) exact stem match after stripping .md, or (2) stem-prefix match for
short-form references like 'trio-preflight:64' (line refs used by
hook-verdicts). Ambiguous prefixes (>1 candidate) are recorded as
AMBIGUOUS, not guessed.

Output: state/memo-citation-graph.json (atomic) + stdout summary.
Usage: memo-citation-graph.py [--json]
Exit: 0 ok, 2 corpus missing.
"""
import json
import re
import sys
import os
from collections import defaultdict
from pathlib import Path

HOME = Path.home()
PROPOSALS = HOME / "lab-archive" / "proposals"
NOTEBOOK = HOME / "lab-notebook.md"
OUT = HOME / "lab-archive" / "state" / "memo-citation-graph.json"

# explicit filename citations: something.md (word-boundaried, may be preceded by path)
FILE_RE = re.compile(r"\b([A-Za-z0-9][A-Za-z0-9._-]*\.md)\b")
# bare short-form refs: name:LINE where name is all-lowercase-hyphenated (hook-verdicts style)
BARE_RE = re.compile(r"\b([a-z0-9]+(?:-[a-z0-9]+)+):(\d{1,4})\b")

STOPNAME = {"readme.md", "index.md", "state.md", "claude.md", "soul.md"}
# proposal-style token: <name>-2026-<mm>-<dd>(-<mm>-<dd>)?.md -> a TRUE dangling
# candidate if it resolves to no node (a memo that was cited but never existed,
# or was renamed/dissolved). Other tokens (lab-notebook.md, FINDINGS.md, dated
# daily notes) are EXTERNAL references, not rot.
PROPOSALISH_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-20\d{2}-\d{2}-\d{2}(?:-\d{2})?\.md$")
# dirs checked for citations that name files outside the proposals corpus
EXTERNAL_DIRS = [HOME, HOME / ".hermes" / "cache" / "autonomy" / "work",
                 HOME / "lab-archive"]


def stems():
    nodes = {}
    for p in sorted(PROPOSALS.glob("*.md")):
        nodes[p.stem] = p.name
    return nodes


def resolve(tok, node_stems):
    """Resolve a citation token to node stems. Returns list of matched stems
    (may be empty = dangling, or >1 = ambiguous)."""
    if tok.endswith(".md"):
        base = tok[:-3]
    else:
        base = tok
    if base in node_stems:
        return [base]
    # prefix match on stems (short-form 'trio-preflight:64' or truncated cites)
    cands = [s for s in node_stems if s.startswith(base)]
    return cands


def scan(text, nodes, source, edges, dangling, ambiguous):
    seen_here = set()
    for m in FILE_RE.finditer(text):
        tok = m.group(1)
        if tok.lower() in STOPNAME:
            continue
        base = tok[:-3]
        if base not in nodes and not any(s.startswith(base) for s in nodes):
            # also try the basename-only form (path-qualified cites)
            bb = tok.split("/")[-1]
            if bb not in nodes and not any(s.startswith(bb[:-3]) for s in nodes):
                # middle/tail fragment of a wrapped citation?
                suf = [s for s in nodes if s.endswith(base)]
                if len(suf) == 1:
                    edges.append({"src": source, "dst": suf[0], "tok": tok})
                    continue
                # exists outside the proposals corpus (home, work cache, lab-archive)?
                if any((d / tok).exists() for d in EXTERNAL_DIRS):
                    dangling.append((source, tok, "external-exists"))
                    continue
                cls = "true-dangling-cand" if PROPOSALISH_RE.match(tok) else "external-ref"
                dangling.append((source, tok, cls))
                continue
        hits = resolve(tok, nodes)
        for h in hits:
            key = (source, h, tok)
            if key not in seen_here:
                seen_here.add(key)
                edges.append({"src": source, "dst": h, "tok": tok})
    for m in BARE_RE.finditer(text):
        name, line = m.group(1), m.group(2)
        if name in nodes:
            edges.append({"src": source, "dst": name, "tok": f"{name}:{line}"})
        else:
            hits = [s for s in nodes if s.startswith(name)]
            if len(hits) == 1:
                edges.append({"src": source, "dst": hits[0], "tok": f"{name}:{line}"})
            elif len(hits) > 1:
                ambiguous.append((source, name, hits))
    return seen_here


def main():
    if not PROPOSALS.is_dir():
        print("FATAL: proposals dir missing", file=sys.stderr)
        return 2
    nodes = stems()
    edges, dangling, ambiguous = [], [], []

    for p in sorted(PROPOSALS.glob("*.md")):
        scan(p.read_text(errors="replace"), nodes, f"memo:{p.stem}", edges, dangling, ambiguous)
    if NOTEBOOK.exists():
        scan(NOTEBOOK.read_text(errors="replace"), nodes, "notebook", edges, dangling, ambiguous)

    # aggregate
    cited_by = defaultdict(list)   # dst -> list of (src, tok)
    cites = defaultdict(set)       # src-memo -> set of dst
    for e in edges:
        cited_by[e["dst"]].append((e["src"], e["tok"]))
        if e["src"].startswith("memo:"):
            cites[e["src"][5:]].add(e["dst"])

    all_stems = set(nodes)
    cited_set = set(cited_by)
    citing_set = set(cites)
    orphans = sorted(all_stems - cited_set - citing_set)
    hubs = sorted(((len(v), k) for k, v in cited_by.items()), reverse=True)[:10]

    # cycles among memo->memo edges (memo sources only)
    adj = defaultdict(set)
    for e in edges:
        if e["src"].startswith("memo:"):
            adj[e["src"][5:]].add(e["dst"])
    cycles = []
    color = {}
    def dfs(u, stack):
        color[u] = 1
        for v in adj.get(u, ()):
            if color.get(v) == 1:
                i = stack.index(v) if v in stack else -1
                cyc = stack[i:] + [v] if i >= 0 else [u, v]
                if cyc not in cycles:
                    cycles.append(cyc)
            elif color.get(v) is None:
                dfs(v, stack + [v])
        color[u] = 2
    for s in sorted(adj):
        if color.get(s) is None:
            dfs(s, [s])

    result = {
        "generated_from": str(PROPOSALS),
        "n_nodes": len(nodes),
        "n_edges": len(edges),
        "memo_edges": sum(1 for e in edges if e["src"].startswith("memo:")),
        "notebook_edges": sum(1 for e in edges if e["src"] == "notebook"),
        "hubs_top10": [{"dst": k, "cited_by": v} for v, k in hubs],
        "orphans": orphans,
        "n_orphans": len(orphans),
        "dangling": [{"src": s, "tok": t, "cls": c} for s, t, c in dangling],
        "n_true_dangling": sum(1 for _, _, c in dangling if c == "true-dangling-cand"),
        "n_external_refs": sum(1 for _, _, c in dangling if c == "external-ref"),
        "n_external_exists": sum(1 for _, _, c in dangling if c == "external-exists"),
        "ambiguous": [{"src": s, "tok": t, "candidates": c} for s, t, c in ambiguous],
        "cycles": cycles,
        "edges": edges,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(result, indent=1))
    os.replace(tmp, OUT)

    print(f"memo-citation-graph: nodes={len(nodes)} edges={len(edges)} "
          f"(memo={result['memo_edges']} notebook={result['notebook_edges']})")
    print(f"hubs: " + ", ".join(f"{k}({v})" for v, k in hubs[:5]))
    print(f"orphans: {len(orphans)} | dangling: {len(dangling)} "
          f"(true-cand={result['n_true_dangling']} external={result['n_external_refs']} "
          f"ext-exists={result['n_external_exists']}) | "
          f"ambiguous: {len(ambiguous)} | cycles: {len(cycles)}")
    if "--json" in sys.argv:
        print(json.dumps({k: result[k] for k in
                          ("n_nodes", "n_edges", "orphans", "n_true_dangling",
                           "n_external_refs", "dangling", "ambiguous", "cycles")},
                         indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())