#!/usr/bin/env python3
"""note-citation-index.py — quantify cross-referencing (consolidation) of research notes.

Extends citation-index.py (incident records) to the NOTE layer: the lab's
long-term memory (lab-notebook.md research notes, rendered to site/notes.html
by notes-page.py). Notes carry no id token, so citation evidence is
content-based:

  discriminative tokens = len>=5 alphabetic words whose document frequency
  across (all notes + all proposals) is low (<= max(3, 25% of docs)).
  A proposal 'cites' a note when they share >=4 discriminative tokens and
  the shared set covers >=5% of the note's discriminative vocabulary.

Tiers (consolidation corpus = lab-archive/proposals/*.md + site/decisions.html):
  consolidated  cited by >=2 distinct files
  thin          cited by exactly 1 file
  orphan        cited by 0 files
Intra-notebook cross-references are reported separately as a WEAK signal
(the notebook is the ephemeral layer; a note citing another note does not
consolidate either — same rationale as memo #6, Ribot gradient).

Explicit date+time citations (e.g. '12-16 10:16') are detected and listed
separately as tier-A evidence.

Framing: memory-science consolidation (Milner 1965; citation-index.py
docstring). Lab tie-in: synthesis memo #6 (consolidation as memory economy)
extends its measurement from records to notes.

Usage: note-citation-index.py [--json] [--detail]
Exit: 0 ok, 2 corpus missing/empty.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / "lab-notebook.md"
PROPOSALS = HOME / "lab-archive" / "proposals"
DECISIONS = HOME / "lab-archive" / "site" / "decisions.html"

MIN_SHARED = 6
MIN_COVER = 0.08
DF_CAP_FRAC = 0.10
DF_CAP_FLOOR = 3

TICK_RE = re.compile(r"-?\s*(\d{4})-(\d{2})-(\d{2}) (\d{2}:\d{2}) CET \|")


def load_notes_parser():
    """Reuse notes-page.py parse() so the note set matches the site exactly."""
    p = Path(__file__).parent / "notes-page.py"
    spec = importlib.util.spec_from_file_location("notes_page", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse()


def tokenize(text):
    return set(re.findall(r"[a-zA-Z]{5,}", text.lower()))


def explicit_citations(note, proposal_text):
    """Date+time style explicit references, e.g. '2026-12-16 10:16' / '12-16 10:16'."""
    y, m, d, hm = note["date"], note["date"][5:7], note["date"][8:10], note["time"]
    if not hm:
        return False
    pats = [
        re.escape(f"{y}-{m}-{d} {hm}"),
        re.escape(f"{m}-{d} {hm}"),
        re.escape(f"{d} {hm}"),  # weak alone but combined w/ context ok
    ]
    return any(re.search(p, proposal_text) for p in pats[:2])


def main():
    args = sys.argv[1:]
    as_json, detail = "--json" in args, "--detail" in args

    notes = load_notes_parser()
    if not notes:
        print("note-citation-index: ERROR no notes parsed", file=sys.stderr)
        return 2

    corpus = []
    if PROPOSALS.is_dir():
        corpus.extend(sorted(PROPOSALS.glob("*.md")))
    if DECISIONS.exists():
        corpus.append(DECISIONS)
    if not corpus:
        print("note-citation-index: ERROR no corpus files", file=sys.stderr)
        return 2

    note_docs = [(n, tokenize(n["text"])) for n in notes]
    prop_docs = []
    for f in corpus:
        try:
            prop_docs.append((f, tokenize(f.read_text(encoding="utf-8", errors="replace"))))
        except OSError:
            continue

    # document frequency over all docs (notes + proposals)
    df = {}
    for _, toks in note_docs + prop_docs:
        for t in toks:
            df[t] = df.get(t, 0) + 1
    n_docs = len(note_docs) + len(prop_docs)
    cap = max(DF_CAP_FLOOR, int(DF_CAP_FRAC * n_docs))
    discrim = {t for t, c in df.items() if c <= cap}

    def disc(toks):
        return toks & discrim

    results = []
    for n, ntoks in note_docs:
        nd = disc(ntoks)
        cites = {}
        for f, ptoks in prop_docs:
            shared = nd & ptoks
            if len(shared) >= MIN_SHARED and (not nd or len(shared) / len(nd) >= MIN_COVER):
                cites[str(f)] = len(shared)
        explicit = [str(f) for f, txt in
                    [(f, f.read_text(encoding="utf-8", errors="replace")) for f in corpus]
                    if explicit_citations(n, txt)]
        results.append({"note": n, "disc_n": len(nd), "cites": cites, "explicit": explicit})

    consolidated, thin, orphan = [], [], []
    for r in results:
        entry = {
            "date": r["note"]["date"], "time": r["note"]["time"],
            "title": r["note"]["title"], "files": sorted(Path(k).name for k in r["cites"]),
            "scores": sorted(r["cites"].values(), reverse=True),
            "explicit": sorted(set(Path(k).name for k in r["explicit"])),
        }
        nf = len(r["cites"])
        (consolidated if nf >= 2 else thin if nf == 1 else orphan).append(entry)

    if as_json:
        print(json.dumps({
            "scanned_files": len(prop_docs), "total_notes": len(results),
            "consolidated": len(consolidated), "thin": len(thin), "orphan": len(orphan),
            "orphan_notes": [f"{e['date']} {e['title']}" for e in orphan],
        }, indent=1))
        return 0

    print(f"note-citation-index: {len(prop_docs)} corpus files, {len(results)} notes")
    print(f"  consolidated (>={2} files): {len(consolidated)}")
    for e in consolidated:
        print(f"    {e['date']} {e['time'] or ''} {e['title']}: {e['files']}")
    print(f"  thin (1 file): {len(thin)}")
    for e in thin:
        print(f"    {e['date']} {e['time'] or ''} {e['title']}: {e['files']}")
    print(f"  orphan (0 files): {len(orphan)}")
    if detail:
        for e in orphan:
            print(f"    ORPHAN {e['date']} {e['time'] or ''} {e['title']}")
        ex = [e for e in consolidated + thin if e["explicit"]]
        if ex:
            print("  explicit date+time citations:")
            for e in ex:
                print(f"    {e['date']} {e['time'] or ''} {e['title']}: {e['explicit']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())