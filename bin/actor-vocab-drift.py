#!/usr/bin/env python3
"""actor-vocab-drift.py — arrival-order vocabulary growth measurement for
incidents.jsonl actors field (menu-a instrument, feeds actor-normalization R1/R2/R3).

Axes:
  - arrival order = positional record index (tail-only appends verified convention)
  - the `date` field can be an ORIGINAL event date (RE-COVERAGE class), so it is
    reported as context, not used as the time axis.

Measures:
  1. coverage: records with >=1 actor, total mentions
  2. Heaps fit: cumulative distinct strings V(n) ~ K * n^beta (log-log least
     squares, full fit + n>=20 fit). High beta => normalization debt accumulates
     superlinearly with corpus size.
  3. variant families: case-insensitive containment union-find; families >=2
  4. per-window new-string arrival (first-appearance index buckets)

Stdlib only. Exit 0 on success. Atomic --out write (tmp + os.replace).
"""
import argparse, json, os, re, sys, tempfile
from collections import defaultdict

CANON = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip()


def extract_actors(rec):
    a = rec.get("actors", [])
    if isinstance(a, str):
        a = [a]
    out = []
    for x in a:
        t = norm(x)
        if t:
            out.append(t)
    return out


def families(strings):
    """Union-find on case-insensitive containment (a in b -> same family)."""
    parent = {s: s for s in strings}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    lo = sorted(strings, key=lambda s: len(s.lower()))
    for i, a in enumerate(lo):
        for b in lo[i + 1:]:
            if a.lower() in b.lower() and a != b:
                union(a, b)
    groups = defaultdict(list)
    for s in strings:
        groups[find(s)].append(s)
    return [sorted(v) for v in groups.values() if len(v) >= 2]


def heaps_fit(points):
    """Least-squares fit of log(V) = log(K) + beta*log(n). Returns (beta, K)."""
    import math
    if len(points) < 3:
        return None, None
    points = [(n, v) for n, v in points if v > 0]
    if len(points) < 3:
        return None, None
    xs = [math.log(n) for n, _ in points]
    ys = [math.log(v) for _, v in points]
    m = len(xs)
    mx, my = sum(xs) / m, sum(ys) / m
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    beta = num / den if den else None
    k = math.exp(my - beta * mx) if beta is not None else None
    return beta, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=CANON)
    ap.add_argument("--out", default=None, help="atomic JSON output path")
    ap.add_argument("--window", type=int, default=20, help="arrival window size")
    args = ap.parse_args()

    recs = []
    with open(args.corpus, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))

    seen = {}            # string -> first arrival index
    first_appear = []    # (index, string)
    rec_actor_counts = []
    dates = []
    for i, rec in enumerate(recs):
        acts = extract_actors(rec)
        rec_actor_counts.append(len(acts))
        if rec.get("date"):
            dates.append(str(rec["date"]))
        for a in acts:
            if a not in seen:
                seen[a] = i
                first_appear.append((i, a))

    n = len(recs)
    # cumulative distinct curve at each record boundary (walk)
    curve = []
    live = set()
    fa_by_idx = defaultdict(list)
    for idx, s in first_appear:
        fa_by_idx[idx].append(s)
    for i in range(n):
        live.update(fa_by_idx.get(i, []))
        curve.append((i + 1, len(live)))

    beta_full, k_full = heaps_fit(curve)
    beta_20, k_20 = heaps_fit([p for p in curve if p[0] >= 20])

    distinct = len(seen)
    fams = families(sorted(seen))

    # windowed new-string arrival
    w = args.window
    windows = []
    for start in range(0, n, w):
        cnt = sum(1 for idx, _ in first_appear if start <= idx < start + w)
        windows.append((start, min(start + w, n - 1), cnt))

    result = {
        "corpus": args.corpus,
        "records": n,
        "records_with_actors": sum(1 for c in rec_actor_counts if c > 0),
        "total_mentions": sum(rec_actor_counts),
        "distinct_strings": distinct,
        "date_range": [min(dates), max(dates)] if dates else None,
        "heaps_beta_full": round(beta_full, 4) if beta_full else None,
        "heaps_K_full": round(k_full, 3) if k_full else None,
        "heaps_beta_n20plus": round(beta_20, 4) if beta_20 else None,
        "heaps_K_n20plus": round(k_20, 3) if k_20 else None,
        "variant_families_ge2": fams,
        "arrival_windows": [
            {"recs": f"{a}-{b}", "new_strings": c} for a, b, c in windows
        ],
        "first_appear_top10_latest": [
            {"rec_index": idx, "string": s} for idx, s in first_appear[-10:]
        ],
    }

    print(json.dumps(result, indent=1))
    if args.out:
        d = os.path.dirname(args.out)
        if d:
            os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d or ".", prefix=".avd-", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump(result, f, indent=1)
        os.replace(tmp, args.out)
        print(f"\nwrote {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())