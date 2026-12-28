#!/usr/bin/env python3
"""registry-reconcile.py — diff notebook lifecycles vs state.json active_projects.

Origin: 2026-12-28 05:0x tick, project registry-drift-reconciliation (menu e),
seeded from memo#34 H34-1: state.json active_projects is a lossy mirror of the
notebook corpus (census 2026-12-28 04:32 found 20 real notebook lifecycles
absent from state.json; the notebook is the MORE complete record).

Drift classes:
  NO_NOTEBOOK_LINES  - state.json project name with zero notebook contract lines
  NOTEBOOK_ONLY      - name SEEDED in the notebook but absent from state.json
  NAME_FORM_VARIANT  - fuzzy pair across the two name sets (e.g. sweep-dead-class-split
                       vs sweep-dead-split; memo#34 H34-1 class)
  CLOSURE_MISMATCH   - CLOSED marker in notebook vs state status fields disagreeing
                       (checked in both directions for names present in both sets)

Parsing is reused from notebook-self-census.py via importlib (dashed filename).
Acted-line categories accepted: 'tick' and 'deep-slot'.

Output: JSON report to stdout; -o PATH writes atomically (tmp+replace).
Exit: 0 = zero drift, 3 = drift findings, 2 = usage/IO error.
"""
import argparse
import difflib
import importlib.util
import json
import os
import re
import sys
import tempfile

NOTEBOOK = "/home/hermes/lab-notebook.md"
STATE = "/home/hermes/.hermes/cache/autonomy/state.json"
CENSUS_BIN = "/home/hermes/lab-archive/bin/notebook-self-census.py"

CLOSED_RE = re.compile(r"\bCLOSED\b")
SEEDED_RE = re.compile(r"([a-z0-9][a-z0-9\-]{3,}) SEEDED")
# Corpus convention: lifecycle lines lead with the project tag followed by a
# lifecycle keyword ('<tag> STEP2 SHIPPED', '<tag> SEEDED', '<tag> CLOSED').
# Bare leading hyphenated words are too noisy (memo#34 step1 lesson: 338 names
# harvested w/ 'actors'/'1946'/'shipped' as false projects); the keyword
# requirement is the discriminating signal.
LEAD_RE = re.compile(
    r"^([a-z0-9][a-z0-9\-]{3,}) (?:STEP ?\d|SEEDED|SHIPPED|CLOSED|PARTIAL|PREP)\b")
ACTED_CATEGORIES = {"tick", "deep-slot"}
FUZZY_THRESHOLD = 0.75


def load_census_module():
    spec = importlib.util.spec_from_file_location("nsc", CENSUS_BIN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_acted_line(line, nsc):
    """Contract-shaped acted line -> (ts, category, body) or None.

    Reuses the census TS_RE (placeholder-minute tolerant) but accepts both
    'tick' and 'deep-slot' categories (deep-slot lines exist in the corpus).
    """
    parts = line.rstrip("\n").split(" | ")
    if len(parts) < 4:
        return None
    m = nsc.TS_RE.match(parts[0])
    if not m or parts[1] not in ACTED_CATEGORIES:
        return None
    ts = f"{m.group(1)} {m.group(2)}".replace("x", "0").replace("X", "0")
    return ts, parts[1], " | ".join(parts[3:])


def state_projects(state_path):
    with open(state_path) as f:
        st = json.load(f)
    out = {}
    for p in st.get("active_projects", []):
        if isinstance(p, dict) and p.get("name"):
            out[p["name"]] = p
    return out


def state_says_closed(p):
    blob = " ".join(str(p.get(k, "")) for k in ("status", "next_step", "definition_of_done", "dod")).lower()
    return "closed" in blob or "dod met" in blob or "complete" in blob


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", "--notebook", default=NOTEBOOK)
    ap.add_argument("--state", default=STATE)
    ap.add_argument("-o", "--out", default=None)
    args = ap.parse_args()

    nsc = load_census_module()
    try:
        sp = state_projects(args.state)
    except (OSError, json.JSONDecodeError) as e:
        print(f"registry-reconcile: cannot read state: {e}", file=sys.stderr)
        return 2

    lines = []
    try:
        with open(args.notebook, encoding="utf-8", errors="replace") as f:
            for line in f:
                parsed = parse_acted_line(line, nsc)
                if parsed:
                    lines.append(parsed)
    except OSError as e:
        print(f"registry-reconcile: cannot read notebook: {e}", file=sys.stderr)
        return 2

    # Notebook-side harvested names: SEEDED markers + keyword-anchored leading
    # project tags (corpus convention '<tag> STEP2 SHIPPED ...').
    nb_names = {}
    for ts, _cat, body in lines:
        for name in SEEDED_RE.findall(body):
            nb_names.setdefault(name, []).append(ts)
        m = LEAD_RE.match(body.strip())
        if m:
            nb_names.setdefault(m.group(1), []).append(ts)

    def whole_word_hits(name):
        pat = re.compile(r"(?<![A-Za-z0-9\-])" + re.escape(name) + r"(?![A-Za-z0-9\-])")
        return [(ts, body) for ts, _c, body in lines if pat.search(body)]

    state_names = set(sp)
    nb_harvest = set(nb_names)

    no_notebook = []
    notebook_only = []
    closure_mismatch = []
    in_sync = []
    for name in sorted(state_names):
        hits = whole_word_hits(name)
        if not hits:
            no_notebook.append(name)
            continue
        in_sync.append(name)
        nb_closed = any(CLOSED_RE.search(b) for _ts, b in hits)
        st_closed = state_says_closed(sp[name])
        if nb_closed != st_closed:
            closure_mismatch.append({"name": name, "notebook_closed": nb_closed,
                                     "state_closed": st_closed})

    # Name-form variants across sets: fuzzy ratio on differing names only.
    variants = []
    for a in sorted(state_names):
        for b in sorted(nb_harvest):
            if a == b:
                continue
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if r >= FUZZY_THRESHOLD:
                variants.append({"state": a, "notebook": b, "ratio": round(r, 3)})

    # NOTEBOOK_ONLY: harvested names with real lifecycle lines, not in state,
    # not already explained as a fuzzy variant of a state name.
    variant_pairs = {(v["state"], v["notebook"]) for v in variants}
    variant_nb = {v["notebook"] for v in variants}
    for b in sorted(nb_harvest):
        if b in state_names or b in variant_nb:
            continue
        # Require at least 2 acted lines or a SEEDED marker to count as a lifecycle.
        hits = whole_word_hits(b)
        seeded = any("SEEDED" in body for _ts, body in hits)
        if len(hits) >= 2 or seeded:
            notebook_only.append(b)

    drift_total = len(no_notebook) + len(notebook_only) + len(variants) + len(closure_mismatch)
    result = {
        "generated_from": {"notebook": args.notebook, "state": args.state},
        "acted_lines": len(lines),
        "state_projects": len(state_names),
        "notebook_harvested_names": len(nb_harvest),
        "drift_total": drift_total,
        "no_notebook_lines": no_notebook,
        "notebook_only": notebook_only,
        "name_form_variants": variants,
        "closure_mismatch": closure_mismatch,
        "in_sync_count": len(in_sync),
    }

    out = json.dumps(result, indent=1)
    if args.out:
        d = os.path.dirname(os.path.abspath(args.out))
        fd, tmp = tempfile.mkstemp(dir=d, prefix=".rr-", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            f.write(out + "\n")
        os.replace(tmp, args.out)
    print(out)
    return 3 if drift_total else 0


if __name__ == "__main__":
    sys.exit(main())