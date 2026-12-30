#!/usr/bin/env python3
"""series-roster-audit.py — mechanize H-layer-roster-drift (synthesis-series index currency).

The index (proposals/synthesis-series-index-2026-12-18.md) is the star hub of the
synthesis memo series. H-layer-roster-drift (hook-verdicts.py) falsifies hub currency
when any synthesis-* stem on disk is absent from the index roster. The hook's rerun
procedure was manual ("compare ls stems against the addendum list"); this tool makes
it mechanical and re-runnable.

Checks:
  MISSING  - a synthesis-*.md file on disk whose filename (or stem token) is never
             mentioned anywhere in the index (table row OR addendum prose).
  PHANTOM  - a synthesis-* filename mentioned in the index that does not exist on disk.

The index file itself is excluded from the disk side (it is the hub, not a member).

Usage:  python3 series-roster-audit.py [--proposals DIR]
Exit:   0 = roster current, 1 = drift found (lists per stem), 2 = bad inputs.
Stdlib only. Append-only philosophy: the tool never writes; the index is edited
by hand (addendum lines) after a drift report.
"""
import sys, os, re, glob

def main():
    proposals = os.path.expanduser("~/lab-archive/proposals")
    args = sys.argv[1:]
    if "--proposals" in args:
        proposals = args[args.index("--proposals") + 1]
    index_path = os.path.join(proposals, "synthesis-series-index-2026-12-18.md")
    if not os.path.isfile(index_path):
        print(f"rc2: index not found: {index_path}")
        return 2
    disk = sorted(glob.glob(os.path.join(proposals, "synthesis-*.md")))
    if not disk:
        print(f"rc2: no synthesis-*.md files in {proposals}")
        return 2
    index_text = open(index_path, encoding="utf-8", errors="replace").read()
    # normalize: strip hyphens/spaces so filename vs stem-token matching is tolerant
    norm_index = re.sub(r"[\s\-]", "", index_text).lower()

    hub_stem = "synthesisseriesindex20261218md"
    missing, present, phantom_check = [], [], set()
    for path in disk:
        fname = os.path.basename(path)
        if fname == "synthesis-series-index-2026-12-18.md":
            continue  # the hub itself
        stem = fname[:-3]  # drop .md
        key = re.sub(r"[\s\-]", "", stem).lower()
        # mentioned if full filename or stem token appears in the index
        if key in norm_index:
            present.append(fname)
        else:
            missing.append(fname)

    # PHANTOM: synthesis-*.md filenames named in the index but absent on disk.
    # Lookbehind excludes suffix matches inside longer names
    # (e.g. 'physical-layer-synthesis-2026-12-26.md' must not yield a
    # phantom 'synthesis-2026-12-26.md').
    disk_names = {os.path.basename(p) for p in disk}
    for m in set(re.findall(r"(?<![a-z0-9-])synthesis-[a-z0-9-]+\.md", index_text)):
        if m not in disk_names:
            phantom_check.add(m)

    print(f"series-roster-audit @ {proposals}")
    print(f"index: {os.path.basename(index_path)} ({len(index_text)} chars)")
    print(f"disk members (excl. hub): {len(present) + len(missing)}")
    print(f"PRESENT in index: {len(present)}")
    print(f"MISSING from index: {len(missing)}")
    for f in missing:
        print(f"  MISSING: {f}")
    print(f"PHANTOM (named in index, absent on disk): {len(phantom_check)}")
    for f in sorted(phantom_check):
        print(f"  PHANTOM: {f}")
    if missing or phantom_check:
        print("VERDICT: DRIFT - H-layer-roster-drift FIRES; add addendum lines to the index (append-only) then rerun")
        return 1
    print("VERDICT: CLEAN - H-layer-roster-drift holds; roster current")
    return 0

if __name__ == "__main__":
    sys.exit(main())