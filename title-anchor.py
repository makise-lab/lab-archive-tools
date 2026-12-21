#!/usr/bin/env python3
"""title-anchor.py — citation layers that survive record reordering.

incidents.jsonl records have no id field; rec-NN references are positional
and shift on append/reorder (backlog #13: stable ids, needs user decision).
citation-index.py (15:01 tick) quantified positional citations: 38/49 orphans.
This tool adds the SECOND anchor layer: exact title fragments. A corpus
mention containing a >=20-char normalized window of a record's title is a
title-anchored citation — it survives reordering and numbering changes.

Per record, classification:
  positional  >=1 'rec-NN' citation in corpus (from citation-index logic)
  title       >=1 exact title-fragment (>=FRAG) citation in corpus
  ambiguous   title fragment shared with ANOTHER record (dup pairs!) —
              a title anchor cannot disambiguate; feeds dup-pair-merge thread
  orphan      neither layer present (true un-consolidated trace)

Corpus scanned (read-only): ~/lab-notebook.md, ~/lab-archive/proposals/*.md,
~/lab-archive/site/decisions.html  (same corpus as citation-index.py)

Usage: title-anchor.py [--json]
Exit: 0 ok, 2 corpus missing/empty.
"""
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / "lab-notebook.md"
PROPOSALS = HOME / "lab-archive" / "proposals"
DECISIONS = HOME / "lab-archive" / "site" / "decisions.html"
DATASET = HOME / ".hermes" / "cache" / "threat-dataset" / "incidents.jsonl"

REC_RE = re.compile(r"\brec-(\d+)\b")
CVE_RE = re.compile(r"CVE-\d{4}-\d+", re.I)
FRAG = 20          # minimum title-fragment length (normalized chars)
STEP = 5           # slide step when scanning title windows


def corpus_files():
    files = []
    if NOTEBOOK.exists():
        files.append(NOTEBOOK)
    if PROPOSALS.is_dir():
        files.extend(sorted(PROPOSALS.glob("*.md")))
    if DECISIONS.exists():
        files.append(DECISIONS)
    return files


def norm(s):
    return re.sub(r"\s+", " ", s).lower()


def title_windows(title):
    """Normalized 20+ char windows of a title, step STEP."""
    n = norm(title)
    if len(n) < FRAG:
        return []
    return {n[j:j + FRAG] for j in range(0, len(n) - FRAG + 1, STEP)}


def main():
    as_json = "--json" in sys.argv
    files = corpus_files()
    if not files or not DATASET.exists():
        print("title-anchor: ERROR corpus/dataset missing", file=sys.stderr)
        return 2

    texts = {str(f): norm(f.read_text(errors="replace")) for f in files}
    recs = []
    with DATASET.open() as fh:
        for line in fh:
            if line.strip():
                recs.append(json.loads(line))

    # Layer 1: positional citations (same semantics as citation-index.py)
    pos = {}
    for pos_i in range(1, len(recs) + 1):
        pat = re.compile(r"\brec-%d\b" % pos_i)
        hits = [fn for fn, t in texts.items() if pat.search(t)]
        if hits:
            pos[pos_i] = hits

    # Layer 2: title-fragment citations
    # win -> set of record positions whose title contains it (ambiguity map)
    win_owners = {}
    rec_windows = {}
    for i, rec in enumerate(recs, 1):
        wins = title_windows(rec.get("title", ""))
        rec_windows[i] = wins
        for w in wins:
            win_owners.setdefault(w, set()).add(i)

    title_hits = {}
    for i, rec in enumerate(recs, 1):
        hits = {}
        for w in rec_windows[i]:
            owners = win_owners[w]
            if len(owners) > 1:
                continue  # ambiguous across records -> not an anchor
            for fn, t in texts.items():
                if w in t:
                    hits[fn] = hits.get(fn, 0) + 1
        if hits:
            title_hits[i] = hits

    # Ambiguity: records whose title windows are shared with another record
    ambiguous = {}
    for i in rec_windows:
        shared_with = set()
        for w in rec_windows[i]:
            for j in win_owners.get(w, ()):
                if j != i:
                    shared_with.add(j)
        if shared_with:
            ambiguous[i] = sorted(shared_with)

    # Classification
    classes = {}
    for i in range(1, len(recs) + 1):
        p, t = i in pos, i in title_hits
        if p and t:
            c = "both"
        elif p:
            c = "positional"
        elif t:
            c = "title"
        else:
            c = "orphan"
        classes[i] = c

    counts = {}
    for c in classes.values():
        counts[c] = counts.get(c, 0) + 1
    n = len(recs)
    orphan_after_anchor = counts.get("orphan", 0)

    # Ambiguity pairs: substantive (dup candidate) vs template (shared
    # boilerplate prefix, e.g. 'CISA KEV adds CVE-...' records with
    # DIFFERENT CVEs are not dups).
    pairs = sorted({(min(i, j), max(i, j))
                    for i, v in ambiguous.items() for j in v})

    def pair_kind(a, b):
        ca = set(CVE_RE.findall(recs[a - 1].get("title", "")))
        cb = set(CVE_RE.findall(recs[b - 1].get("title", "")))
        if ca and cb and ca != cb:
            return "template"
        return "substantive"

    substantive = [p for p in pairs if pair_kind(*p) == "substantive"]
    template = [p for p in pairs if pair_kind(*p) == "template"]

    if as_json:
        out = {
            "records": n,
            "classification_counts": counts,
            "ambiguous_pairs": {
                "substantive": ["rec-%d~rec-%d" % p for p in substantive],
                "template": ["rec-%d~rec-%d" % p for p in template],
            },
            "orphan_after_title_anchor": orphan_after_anchor,
            "orphans": ["rec-%d" % i for i, c in sorted(classes.items())
                        if c == "orphan"],
        }
        print(json.dumps(out, indent=1))
        return 0

    print("title-anchor: %d records | title-frag>=%dch | corpus %d files"
          % (n, FRAG, len(files)))
    print("  classification: %s" % ", ".join(
        "%s=%d" % (k, counts.get(k, 0))
        for k in ("both", "positional", "title", "orphan")))
    pos_orphans = counts.get("orphan", 0) + counts.get("title", 0)
    print("  orphan rate: positional lens %d/%d; after title anchor %d/%d"
          % (pos_orphans, n, orphan_after_anchor, n))
    if substantive:
        print("  substantive title ambiguity (dup candidates): %s"
              % ", ".join("rec-%d~rec-%d" % p for p in substantive))
    if template:
        print("  template-prefix ambiguity (boilerplate, not dups): %s"
              % ", ".join("rec-%d~rec-%d" % p for p in template))
    orphans = ["rec-%d" % i for i, c in sorted(classes.items())
               if c == "orphan"]
    if orphans:
        print("  true orphans (both layers empty): %s" % ", ".join(orphans))
    return 0


if __name__ == "__main__":
    sys.exit(main())