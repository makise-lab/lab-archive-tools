#!/usr/bin/env python3
"""dissolution-check.py - consumer-side integrity check for dissolved projects.

Origin: 2026-12-22 sweden-vuln-map dissolution (mirror 539a8b9) removed 6 tools;
one of them (build-dashboard.py) was the SOLE WRITER of state/build-history.jsonl,
but build-changelog.py kept rendering from that file for 3 days with no alarm -
the consumer-side of dissolutions was unchecked (silent-decay class).

This tool answers: for every file a removed tool wrote, does anything still
read it, and does anything still write it?

Modes:
  --commit <rev>   analyse the deletion set of a git revision (files deleted BY
                   that commit, --diff-filter=D). The pre-image of each deleted
                   file is read from <rev>^ to extract the data paths it wrote.
  --deleted f1,f2  manual list of removed tool paths (relative to root).
  --root PATH      tree to scan for surviving consumers/writers (default: the
                   directory containing this tool's parent, i.e. lab-archive).

Heuristics (documented, stdlib-only):
  - produced paths: string literals inside the removed tool matching
    (state|site|data)/<name> with a safe charset.
  - writer detection (live tree): a live file that mentions the path basename
    AND opens/writes it - a line containing the path plus open(...w...) or a
    .write/json.dump within the following 3 lines. Line-proximity heuristic;
    a flagged OK is weaker evidence than an alarm.
  - consumer detection: any other live file mentioning the path or basename.

Alarm classes:
  CONSUMER-ORPHAN  path referenced by >=1 live file but written by NO live file
                   (rc=1). This is the 12-22 failure shape.
  ORPHAN-DEAD      path referenced by nobody in the live tree (informational);
                   each row is disk-checked - [absent from disk] means the file
                   is already gone (path-level classification only).
  OK               writer present.

Exit codes: 0 = no alarms, 1 = >=1 CONSUMER-ORPHAN, 2 = usage/error.
"""
import argparse
import os
import re
import subprocess
import sys

PATH_LITERAL_RE = re.compile(r"(?:state|site|data)/[A-Za-z0-9_.\-/]+[A-Za-z0-9_.\-]")
SCAN_EXT = (".py", ".sh", ".json", ".md", ".html")
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def git(args, cwd):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write("git %s failed: %s\n" % (" ".join(args), r.stderr.strip()))
        sys.exit(2)
    return r.stdout


def deleted_files(commit, repo):
    out = git(["show", "--name-status", "--diff-filter=D",
               "--format=", commit], repo)
    files = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            files.append(parts[-1].strip())
    return files


def preimage(commit, path, repo):
    r = subprocess.run(["git", "show", "%s^:%s" % (commit, path)],
                       cwd=repo, capture_output=True, text=True)
    if r.returncode != 0:
        return ""
    return r.stdout


def produced_paths(text):
    found = set()
    for m in PATH_LITERAL_RE.finditer(text):
        found.add(m.group(0))
    return found


def scan_live(root):
    """Return {relpath: text} for every scannable live file."""
    live = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.endswith(SCAN_EXT):
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, root)
                try:
                    with open(p, "r", errors="replace") as fh:
                        live[rel] = fh.read()
                except OSError:
                    pass
    return live


def has_writer(live, path, self_rels, excluded_basenames=frozenset()):
    """Heuristic: any live file mentioning basename with a write nearby.
    Strict: basename line + open(...w)/write within 4 lines.
    Weak:   basename anywhere + json.dump/.write anywhere (constant-indirected
            writers, e.g. enrich-epss.py CACHE = ...; flagged '(weak)' - an
            OK resting on this is weaker evidence than a strict writer).
    Excluded: live files whose basename is in the removal set do not count as
            writers - a removed tool's writer role is gone even if a
            same-named copy (root vs bin mirror) survives elsewhere."""
    base = os.path.basename(path)
    weak = None
    for rel, text in live.items():
        if rel in self_rels or os.path.basename(rel) in excluded_basenames:
            continue
        if base not in text:
            continue
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if base not in line:
                continue
            window = "\n".join(lines[i:i + 4])
            if re.search(r"open\([^)]*['\"][wax]", window) or \
               re.search(r"\.write\(|json\.dump\(", window):
                return rel
        if re.search(r"\.write\(|json\.dump\(", text):
            weak = rel
    return (weak + " (weak)") if weak else None


def consumers(live, path, self_rels, writer_rel, excluded_basenames=frozenset()):
    """Code-file consumers only (.py/.sh): memos and generated pages mention
    paths as historical record, they do not consume data at runtime."""
    base = os.path.basename(path)
    hits = []
    for rel, text in live.items():
        if rel in self_rels or rel == writer_rel:
            continue
        if os.path.basename(rel) in excluded_basenames:
            continue
        if not (rel.endswith(".py") or rel.endswith(".sh")):
            continue
        if base in text or path in text:
            hits.append(rel)
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--commit", help="git revision whose DELETIONS are analysed")
    g.add_argument("--deleted", help="comma-separated removed tool paths")
    ap.add_argument("--repo", default=os.path.expanduser(
        "~/github-staging/lab-archive-tools"), help="git repo for pre-images")
    ap.add_argument("--root", default=os.path.expanduser("~/lab-archive"),
                    help="live tree scanned for consumers/writers")
    args = ap.parse_args()

    if args.commit:
        dels = deleted_files(args.commit, args.repo)
        pre = {}
        for d in dels:
            if d.endswith(".py"):
                pre[d] = preimage(args.commit, d, args.repo)
    else:
        dels = [d.strip() for d in args.deleted.split(",") if d.strip()]
        pre = {}
        for d in dels:  # manual mode: read pre-image from repo if possible
            p = os.path.join(args.repo, d)
            if os.path.exists(p):
                with open(p, errors="replace") as fh:
                    pre[d] = fh.read()

    if not dels:
        print("dissolution-check: deletion set EMPTY - nothing to check")
        sys.exit(0)

    # Collect produced paths across all removed tools.
    produced = {}  # path -> [removed tools mentioning it]
    for d, text in pre.items():
        for p in produced_paths(text):
            produced.setdefault(p, []).append(d)

    if not produced:
        print("dissolution-check: removed tools produced NO state/site/data "
              "paths - clean dissolution (or heuristic blind spot)")
        sys.exit(0)

    live = scan_live(args.root)
    self_rels = set()  # removed tools are gone from live tree by definition
    excluded = frozenset(os.path.basename(d) for d in dels)
    alarms, oks, deads = [], [], []
    for path, tools in sorted(produced.items()):
        writer = has_writer(live, path, self_rels, excluded)
        cons = consumers(live, path, self_rels,
                         (writer or "").replace(" (weak)", ""), excluded)
        if writer:
            oks.append((path, writer, cons))
        elif cons:
            alarms.append((path, tools, cons))
        else:
            deads.append((path, tools))

    print("dissolution-check: %d removed tools, %d produced paths" %
          (len(pre), len(produced)))
    for path, writer, cons in oks:
        print("  OK               %-40s writer=%s consumers=%d" %
              (path, writer, len(cons)))
    for path, tools, cons in alarms:
        print("  CONSUMER-ORPHAN  %-40s writer-gone (removed: %s) "
              "consumers=%s" % (path, ",".join(tools), ",".join(cons[:5])))
    on_disk, off_disk = [], []
    for path, tools in deads:
        exists = os.path.exists(os.path.join(args.root, path))
        (on_disk if exists else off_disk).append(path)
        print("  ORPHAN-DEAD      %-40s no live writer, no live consumer%s"
              % (path, "" if exists else "  [absent from disk]"))

    print("VERDICT: %d OK, %d CONSUMER-ORPHAN, %d ORPHAN-DEAD "
          "(on-disk %d, absent %d)" %
          (len(oks), len(alarms), len(deads), len(on_disk), len(off_disk)))
    sys.exit(1 if alarms else 0)


if __name__ == "__main__":
    main()