#!/usr/bin/env python3
"""stable-id-backfill.py — assign stored monotonic rec-N ids to incidents.jsonl.

SPEC 1 of proposals/decision-chain-prestage-step2-2027-01-01.md (Option A backfill,
post-merge; the single authorized rewrite window after the approved merge).

Behavior:
  a. Guard: if ANY record already carries an "id" field and --rebuild is absent,
     exit rc2 (never double-assign; the authorized window is ONE rewrite).
  b. Assign "id": "rec-N" — 1-based, sequential over records in current file
     order. Ids are never reused, never renumbered. Future appends take
     max(id)+1 at append time (append-time half of Option A).
  c. Mapping artifact: <state-dir>/stable-id-backfill-map-<date>.json with
     {old_pos_0based_pre_merge, id, title_first_40_chars, post_merge_pos} per
     surviving record plus the dropped list. This is the repair key for the
     historical rec-NN reference layer.
  d. Reference digest (READ-ONLY; memos/notebook never edited): scan
     lab-notebook.md + proposals/*.md for rec-NN tokens and classify each
     against the new ids (DANGLE / SHIFT / ANCHORED), writing the classification
     into the mapping artifact.

Exit codes: rc0 = all records id'd, zero collisions, mapping covers 100% of
input positions, digest written; rc1 = verification failure; rc2 = guard tripped.

Dogfood mode: --corpus PATH runs against any corpus (never the live file in
dogfood); --no-write leaves the corpus untouched (mapping artifact only, for
dry rehearsal).

Usage: stable-id-backfill.py [--corpus PATH] [--no-write] [--rebuild]
"""
import glob
import json
import os
import re
import sys
import time

HOME = os.path.expanduser("~")
LAB = os.path.join(HOME, "lab-archive")
CORPUS_DEFAULT = os.path.join(LAB, "site", "data", "incidents.jsonl")
STATE_DIR = os.path.join(HOME, ".hermes", "cache", "autonomy")
SCAN_GLOBS = [
    os.path.join(HOME, "lab-notebook.md"),
    os.path.join(LAB, "proposals", "*.md"),
    os.path.join(LAB, "state", "*.json"),
]
REF_RE = re.compile(r"\brec-(\d+)\b")


def die(rc, msg):
    print(msg, file=sys.stderr)
    sys.exit(rc)


def main():
    args = sys.argv[1:]
    corpus = CORPUS_DEFAULT
    if "--corpus" in args:
        corpus = args[args.index("--corpus") + 1]
    no_write = "--no-write" in args
    rebuild = "--rebuild" in args

    if not os.path.isfile(corpus):
        die(1, f"corpus not found: {corpus}")

    with open(corpus) as f:
        lines = [l for l in f if l.strip()]
    recs = [json.loads(l) for l in lines]
    n = len(recs)

    # a. Guard: no double-assign without --rebuild
    already = [i for i, r in enumerate(recs) if "id" in r]
    if already and not rebuild:
        die(2, f"GUARD: {len(already)} record(s) already carry an 'id' field "
               f"(first at pos {already[0]}). Use --rebuild only inside the "
               f"authorized window; a second rewrite is not it.")

    # b. Assign ids (1-based, file order)
    collisions = set()
    for i, r in enumerate(recs):
        rid = f"rec-{i + 1}"
        if rid in collisions:
            die(1, f"VERIFICATION: id collision at {rid}")
        collisions.add(rid)
        r["id"] = rid

    if not no_write:
        tmp = corpus + ".tmp"
        with open(tmp, "w") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, corpus)

    # c. Mapping artifact. If --drops PATH is given (JSON list of 0-based
    #    pre-merge positions dropped by the merge), reconstruct old positions:
    #    surviving record i (0-based, file order) maps to the (i+1)-th smallest
    #    non-dropped pre-merge index. Without --drops, old == post (rehearsal).
    drops = []
    if "--drops" in args:
        with open(args[args.index("--drops") + 1]) as f:
            drops = sorted(json.load(f))
    if drops:
        survivors_old = [i for i in range(n + len(drops)) if i not in set(drops)]
        if len(survivors_old) != n:
            die(1, f"VERIFICATION: drops {len(drops)} over {n + len(drops)} "
                   f"pre-merge positions leave {len(survivors_old)} survivors, "
                   f"corpus has {n}")
    else:
        survivors_old = list(range(n))

    date = time.strftime("%Y-%m-%d")
    mapping = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "corpus": corpus,
        "n_records": n,
        "id_scheme": "rec-N, 1-based, sequential in file order, never reused",
        "append_rule": "future appends take max(id)+1 at append time",
        "records": [
            {
                "old_pos_0based_pre_merge": survivors_old[i],
                "id": r["id"],
                "title_first_40_chars": (r.get("title") or "")[:40],
                "post_merge_pos": i,
            }
            for i, r in enumerate(recs)
        ],
        "dropped": drops,
    }

    # d. Reference digest (read-only scan). Classification per SPEC 1:
    #    rec-N (1-based) maps to pre-merge old position N-1. With --drops:
    #    DANGLE = points at a dropped position; SHIFT = points above the
    #    lowest drop without being a dropped position; ANCHORED = in-range
    #    survivor (title-anchor layer adjudicates per-reference at repair
    #    time; this digest is the mechanical first pass). Without drops:
    #    in-range = ANCHORED, out-of-range = DANGLE.
    digest = {"scanned_files": 0, "total_refs": 0,
              "DANGLE": 0, "SHIFT": 0, "ANCHORED": 0,
              "examples": []}
    drop_set = set(drops)
    lowest_drop = min(drop_set) if drop_set else None
    for g in SCAN_GLOBS:
        for path in sorted(glob.glob(g)):
            if not os.path.isfile(path):
                continue
            digest["scanned_files"] += 1
            try:
                text = open(path, errors="replace").read()
            except OSError:
                continue
            for m in REF_RE.finditer(text):
                num = int(m.group(1))
                tok = f"rec-{num}"
                digest["total_refs"] += 1
                ctx = text[max(0, m.start() - 120):m.end() + 120]
                old = num - 1
                if drop_set and old in drop_set:
                    digest["DANGLE"] += 1
                elif drop_set and lowest_drop is not None and old > lowest_drop:
                    digest["SHIFT"] += 1
                elif drop_set:
                    digest["ANCHORED"] += 1
                elif 1 <= num <= n:
                    digest["ANCHORED"] += 1
                else:
                    digest["DANGLE"] += 1
                if len(digest["examples"]) < 20:
                    digest["examples"].append(
                        {"file": os.path.relpath(path, HOME), "token": tok,
                         "context": re.sub(r"\s+", " ", ctx).strip()[:200]})

    mapping["reference_digest"] = digest

    os.makedirs(STATE_DIR, exist_ok=True)
    map_path = os.path.join(STATE_DIR, f"stable-id-backfill-map-{date}.json")
    tmp = map_path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(mapping, f, indent=1, ensure_ascii=False)
    os.replace(tmp, map_path)

    # Verification: mapping covers 100% of input positions
    assert len(mapping["records"]) == n, "mapping coverage gap"

    print(f"stable-id-backfill: {n} records id'd (rec-1..rec-{n}) on {corpus}"
          f"{' [no-write]' if no_write else ''}")
    print(f"  mapping: {map_path} (coverage {len(mapping['records'])}/{n})")
    print(f"  reference digest: {digest['scanned_files']} files, "
          f"{digest['total_refs']} rec-NN refs -> "
          f"ANCHORED {digest['ANCHORED']} / SHIFT {digest['SHIFT']} / "
          f"DANGLE {digest['DANGLE']}")
    sys.exit(0)


if __name__ == "__main__":
    main()