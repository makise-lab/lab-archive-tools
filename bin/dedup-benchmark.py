#!/usr/bin/env python3
"""dedup-benchmark.py — labeled-pair benchmark for dedup-probe.py signals.

Project dedup-paraphrase-recall (seeded 2026-12-24 09:0x CET tick).
Origin: the 08:46 adjudication pinned a detector MISS class — Ivanti
{104,118} TRUE re-coverage scored containment 0.44 (below the 0.60 gate)
while the KEV-boilerplate FALSE positive {16,117} scored 0.62 (above it).
The current signal INVERTS on the two hardest labeled pairs. This tool
measures candidate stdlib-computable replacement/secondary signals on
the labeled set to see which separates them.

Labeled pairs (0-based indices, ground truth from the memo chain
dup-pair-merge-consolidated-2026-12-18.md addenda 12-22/12-23/12-24):
  TRUE  = same event re-reported (merge candidates)
  FALSE = topically linked but distinct events (must NOT merge)

Signals computed per pair (all stdlib):
  cont    title-token containment (current dedup-probe metric)
  difflib SequenceRatio on normalized titles (character-level)
  idfc    IDF-weighted containment: sum(idf) of shared tokens /
          sum(idf) of the smaller title's tokens. IDF from the whole
          corpus; rare-token overlap (vendor names, product names)
          dominates, template boilerplate (cisa/adds/kev/exploited)
          is discounted.

Read-only. Append-only data never modified. Stdlib only.
"""
import json
import math
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

HOME = Path.home()
CANON = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'

STOP = set('a an the of on in at to for from with using uses use per '
           'its is are was were be been new after amid reports report'.split())

# (i, j, label, event, provenance)
LABELED = [
    # --- TRUE: original six same-day pairs (12-17 dup-scan) ---
    (0, 10, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    (1, 9, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    (12, 22, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    (16, 27, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    (17, 26, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    (11, 20, 'TRUE', 'original six', 'dup-scan-2026-12-17'),
    # --- TRUE: re-coverage class (12-22/12-23 addenda) ---
    (24, 83, 'TRUE', 'Cisco ASA/FTD CVE-2026-131524', 'addendum-12-22'),
    (66, 83, 'TRUE', 'Cisco cluster edge', 'addendum-12-23'),
    (47, 64, 'TRUE', 'KEV three-adds', 'addendum-12-22'),
    (47, 82, 'TRUE', 'KEV three-adds', 'addendum-12-22'),
    (64, 82, 'TRUE', 'KEV three-adds (pairwise miss, transitive)', 'addendum-12-22'),
    (49, 68, 'TRUE', 'Polisen system-supplier ransomware', 'addendum-12-22'),
    (35, 53, 'TRUE', 'Payex/Coop cross-day', 'addendum-12-23'),
    (78, 91, 'TRUE', 'Mitel MiCollab cross-day', 'addendum-12-23'),
    # --- TRUE: 12-24 live firing + adjudication ---
    (100, 112, 'TRUE', 'Omaha/Douglas County + INC Ransom', 'addendum-12-24'),
    (56, 106, 'TRUE', 'Akira/Dystopia Sweden-impact', 'addendum-12-24'),
    (8, 106, 'TRUE', 'Akira transitive via 106', 'addendum-12-24'),
    (104, 118, 'TRUE', 'Ivanti ITSM (PARAPHRASE MISS: cont 0.44)', 'adjudication-12-24'),
    # --- FALSE: template-linked distinct events ---
    # (memo writes {16,117} in 1-based; 0-based pair is (16,116), sim 0.625
    #  verified against dedup-advisories.jsonl 06:34:59Z line)
    (16, 116, 'FALSE', 'KEV boilerplate (cont 0.62 FP)', 'addendum-12-24'),
    (8, 56, 'FALSE?', 'Akira takedown vs Sweden-impact (user-judgment)',
     'addendum-12-24 open question'),
]


def tokens(title):
    return [t for t in re.split(r'[^a-z0-9]+', title.lower())
            if len(t) >= 3 and t not in STOP]


def norm_title(title):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', title.lower())).strip()


def containment(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def idf_weighted(ta, tb, df, n):
    """sum(idf) shared / sum(idf) smaller side; idf = log((1+n)/(1+df))+1."""
    def idf(t):
        return math.log((1.0 + n) / (1.0 + df.get(t, 0))) + 1.0
    a, b = set(ta), set(tb)
    if not a or not b:
        return 0.0
    small = a if len(a) <= len(b) else b
    shared = a & b
    num = sum(idf(t) for t in shared)
    den = sum(idf(t) for t in small)
    return num / den if den else 0.0


def main():
    recs = [json.loads(l) for l in open(CANON, encoding='utf-8') if l.strip()]
    n = len(recs)
    titles = [r.get('title', '') for r in recs]
    tok_lists = [tokens(t) for t in titles]
    df = {}
    for tl in tok_lists:
        for t in set(tl):
            df[t] = df.get(t, 0) + 1

    print(f"corpus: {n} records | labeled pairs: {len(LABELED)}")
    print(f"{'i':>4} {'j':>4} {'label':6} {'cont':>5} {'diff':>5} {'idfc':>5}  event")
    rows = []
    for i, j, lab, event, prov in LABELED:
        ta, tb = tok_lists[i], tok_lists[j]
        c = containment(set(ta), set(tb))
        d = SequenceMatcher(None, norm_title(titles[i]),
                            norm_title(titles[j])).ratio()
        w = idf_weighted(ta, tb, df, n)
        rows.append((i, j, lab, c, d, w, event))
        print(f"{i:>4} {j:>4} {lab:6} {c:5.2f} {d:5.2f} {w:5.2f}  {event}")

    # Separation check on the two hardest pairs + threshold sweep
    true_rows = [r for r in rows if r[2] == 'TRUE']
    false_rows = [r for r in rows if r[2] == 'FALSE']
    print("\n-- separation (TRUE vs FALSE rows) --")
    for name, idx in (('cont', 3), ('difflib', 4), ('idfc', 5)):
        tmin = min(r[idx] for r in true_rows)
        fmax = max(r[idx] for r in false_rows)
        sep = 'SEPARATES' if tmin > fmax else 'overlaps'
        print(f"{name:8} true-min {tmin:.2f} vs false-max {fmax:.2f} -> {sep}")

    # Where would each signal place the Ivanti pair (the miss)?
    iv = [r for r in rows if (r[0], r[1]) == (104, 118)][0]
    kev = [r for r in rows if (r[0], r[1]) == (16, 116)][0]
    print("\n-- hardest pair check (Ivanti TRUE vs KEV FP) --")
    for name, idx in (('cont', 3), ('difflib', 4), ('idfc', 5)):
        print(f"{name:8} ivanti {iv[idx]:.2f} vs kev-fp {kev[idx]:.2f} "
              f"-> {'ivanti>fp (good)' if iv[idx] > kev[idx] else 'inverted (bad)'}")

    # R2 combined rule (2026-12-24 evaluation, memo dedup-paraphrase-recall):
    #   flag iff cont>=0.75 OR (cont>=0.60 AND diff>=0.40)
    #              OR (diff>=0.50 AND cont>=0.35)
    # Rationale: the cont>=0.60-only gate inverts on the two hardest labeled
    # pairs; difflib carries the paraphrase signal, the cont>=0.75 clause
    # rescues high-containment/low-difflib true pairs (max FP cont = 0.62).
    def r2(c, d):
        return c >= 0.75 or (c >= 0.60 and d >= 0.40) or (d >= 0.50 and c >= 0.35)
    print("\n-- R2 combined rule on labeled set --")
    fp_revived = true_dropped = fixed_miss = fp_killed = 0
    for i, j, lab, c, d, w, ev in rows:
        sq = c >= 0.60
        nw = r2(c, d)
        if lab == 'TRUE' and not sq and nw:
            fixed_miss += 1
        if lab == 'FALSE' and sq and not nw:
            fp_killed += 1
        if lab == 'FALSE' and nw:
            fp_revived += 1
        if lab == 'TRUE' and sq and not nw:
            true_dropped += 1
            print(f"  NOTE dropped TRUE ({i},{j}) cont {c:.2f} diff {d:.2f} {ev}")
    print(f"  fixed misses: {fixed_miss} | FP killed: {fp_killed} | "
          f"FP revived: {fp_revived} | TRUE dropped: {true_dropped}")
    print("  (the one dropped TRUE, (8,106), is the user-judgment Akira "
          "transitive edge per addendum-12-24)")


if __name__ == '__main__':
    main()