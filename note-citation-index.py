#!/usr/bin/env python3
"""note-citation-index.py — quantify cross-referencing (consolidation) of research notes.

Extends citation-index.py (incident records) to the NOTE layer: the lab's
long-term memory (lab-notebook.md research notes, rendered to site/notes.html
by notes-page.py). Notes carry no id token, so citation evidence is
content-based:

  discriminative tokens = len>=5 alphabetic words whose document frequency
  across (all notes + all proposals) is low (<= max(3, 10% of docs)).
  A proposal 'cites' a note under EITHER branch (dual criterion,
  calibrated 2026-12-21; see
  proposals/note-matcher-shortnote-calibration-2026-12-21.md):
    standard: share >=6 discriminative tokens covering >=8% of the
              note's discriminative vocabulary;
    short-note: the note's discriminative vocabulary is short (<=10
              tokens) AND they share >=3 tokens covering >=50% AND at
              least one shared token is a rare anchor (df <=5).
  The short branch exists because the MIN_SHARED=6 absolute floor
  systematically under-cites notes with short disc-vocab (the 12-16
  00:17 place-cells false negative); the rare-anchor requirement is
  what separates true short-note citations from generic-vocabulary
  near-misses.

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

# Short-note branch constants (dual criterion, calibrated 2026-12-21; see
# proposals/note-matcher-shortnote-calibration-2026-12-21.md). Notes with a
# short discriminative vocabulary cannot reach the MIN_SHARED absolute floor
# even at high coverage; the short branch admits them on high coverage plus
# a rare-anchor requirement that filters generic-vocabulary near-misses.
SHORT_ND_MAX = 10        # note disc-vocab size eligible for the short branch
SHARED_SHORT_MIN = 3     # minimum shared tokens on the short branch
SHORT_COVER = 0.50       # minimum coverage on the short branch
RARE_ANCHOR_DF = 5       # >=1 shared token must have df <= this


def cites_rule(shared, nd_len, df):
    """Dual-criterion citation rule (see module docstring).

    Standard branch: len(shared) >= MIN_SHARED and coverage >= MIN_COVER.
    Short branch: nd_len <= SHORT_ND_MAX and len(shared) >= SHARED_SHORT_MIN
    and coverage >= SHORT_COVER and at least one shared token has
    df <= RARE_ANCHOR_DF (rare anchor). Rule is additive-only vs the
    original single criterion: every pair the old rule accepted still
    satisfies the standard branch here.
    """
    if not shared or not nd_len:
        return False
    cov = len(shared) / nd_len
    if len(shared) >= MIN_SHARED and cov >= MIN_COVER:
        return True
    if (nd_len <= SHORT_ND_MAX and len(shared) >= SHARED_SHORT_MIN
            and cov >= SHORT_COVER
            and any(df.get(t, 10 ** 9) <= RARE_ANCHOR_DF for t in shared)):
        return True
    return False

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
            if cites_rule(shared, len(nd), df):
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