#!/usr/bin/env python3
"""merge-dryrun.py — read-only rehearsal of the D4 dup-pair merge execution.

merge-rules.json E1 says: re-derive all indices from the live file at
execution time; decision numbers decay. This tool rehearses that execution
WITHOUT touching the corpus:

  1. Encodes the FINAL decision plan (proposals/dup-decision-brief-2026-12-29.md:
     section A = 12 confirmed pairs, 175 -> 163; section B = optional 13th
     pair via --with-b, 175 -> 162) as events with 0-based pair indices and
     title fragments. Refresh 2026-12-29 16:0x CET supersedes the 12-24
     19-drop/120->101 rehearsal plan (indices stale at n=175).
  2. VERIFIES every index against the live corpus (title fragment must
     match; corpus size must cover the index) — catches index drift.
  3. Resolves keep/drop per V1 (keep-rich/drop-poor: more sources wins,
     then longer summary) except where adjudicated (Ivanti keep-104).
  4. Simulates the removal, builds the old->new index map.
  5. Computes the E2 blast radius: rec-NN refs (1-based per memo
     convention, rec-N = idx N-1) in lab-notebook.md + proposals/*.md
     classified DANGLE (points at a dropped idx) vs SHIFT (points above
     the lowest drop).
  6. Prints a structured report; rc 0 = all verifications pass.

Provenance of the plan (memo chain):
  dup-pair-merge-consolidated-2026-12-18.md (original 6 pairs table;
  12-22 addendum: Cisco/KEV-3/Polisen; 12-23 addendum: 66, Payex, Mitel;
  12-24 addenda: Omaha, Akira-106, Ivanti adjudication)
  dedup-paraphrase-recall-2026-12-24.md (R2 adds Nova Scotia/USPS/CERT-SE).
Index-convention note: several memo lines are 1-BASED (rec-NN prose);
the 09:04 tick fixed the convention ((16,117) memo = 0-based (16,116)).
All indices below are 0-based and were verified against the live corpus
on 2026-12-24 (title fragments embedded as drift guards).

Usage: merge-dryrun.py [--corpus PATH]
"""
import json, os, re, sys, glob

CORPUS_DEFAULT = '/home/makise/lab-archive/site/data/incidents.jsonl'
SCAN_GLOBS = ['/home/hermes/lab-notebook.md',
              '/home/makise/lab-archive/proposals/*.md']

# (event label, idx_a, idx_b, title_fragment_a, title_fragment_b)
# keep/drop per dup-decision-brief-2026-12-29.md section A unless in
# ADJUDICATED_KEEP; V1 keep-rich decides Omaha/ThaiCERT/PaperCut-B.
EVENTS = [
    ('Atlas Copco group-wide',        0,  10,  'atlas copco',   'atlas copco'),
    ('Sundsvall municipal email',     1,   9,  'sundsvall',     'sundsvall'),
    ('Karlskoga insider conviction', 11,  20,  'karlskoga',     'karlskoga'),
    ('NemesIIS/ARTEX wave 80+',      12,  22,  'nemesiis',      'nemesiis|artex'),
    ('Omaha/Douglas ransomware',    100, 112,  'omaha',         'omaha'),
    ('ThaiCERT 4-CVE re-coverage',  115, 139,  'catdv|movable', 'catdv|movable'),
    ('Cisco ASA/FTD CVE-2026-131524',24,  83,  'cisco',         'cisco'),
    ('Polisen system supplier',      49,  68,  'polismyndigheten|polisen', 'polisen'),
    ('iOS zero-day re-coverage',     92, 149,  '145459',        '145459'),
    ('BankID julafton DDoS',        121, 134,  'bankid',        'bankid'),
    ('Trellix HX wave',             141, 148,  'trellix',       'trellix'),
    ('Orlando Health ARTEX',        151, 165,  'orlando',       'orlando'),
]
# Section B: optional 13th drop, enabled with --with-b (175 -> 162).
EVENTS_B = [
    ('PaperCut chained zero-days',  161, 172,  'papercut',      'papercut'),
]

# Adjudicated keep-side (brief section A explicit Keep column):
ADJUDICATED_KEEP = {
    'Atlas Copco group-wide': 10,        # A1: Cision primary (carries restoration detail)
    'Sundsvall municipal email': 9,      # A2
    'Karlskoga insider conviction': 11,  # A3
    'NemesIIS/ARTEX wave 80+': 22,       # A4
    'Cisco ASA/FTD CVE-2026-131524': 24, # A7: Cisco+CISA+Canada sources, 83 is subset
    'Polisen system supplier': 49,       # A8: date/vector/IMY (68 facts -> CAVEATS)
    'iOS zero-day re-coverage': 149,     # A9: deadline-passed + US (summaries merge)
    'BankID julafton DDoS': 121,         # A10: 21-Dec context (134 subset)
    'Trellix HX wave': 148,              # A11: CVE superset + 3 NCSC sources
    'Orlando Health ARTEX': 151,         # A12: offline/pen-paper/Epic (165 subset)
    # NOT adjudicated (V1 keep-rich decides): Omaha (100,112),
    # ThaiCERT (115,139), PaperCut-B (161,172).
}

# Fact-loss caveats carried from the brief (resolve before/at execution):
CAVEATS = {
    'Polisen system supplier': "idx68 unique facts: server shutdown + jaktregister-holder emails - backfill into kept record or accept loss",
    'iOS zero-day re-coverage': "both thin; 92's original patch framing lost - merge summaries",
    'Trellix HX wave': "minor: SecurityIntel attribution + internet-facing detail lost",
}

def norm(s):
    return re.sub(r'[^a-z0-9 ]', ' ', str(s).lower())

def main():
    corpus = CORPUS_DEFAULT
    if '--corpus' in sys.argv:
        corpus = sys.argv[sys.argv.index('--corpus') + 1]
    plan = EVENTS + (EVENTS_B if '--with-b' in sys.argv else [])
    recs = [json.loads(l) for l in open(corpus) if l.strip()]
    n = len(recs)
    fails = []
    events = []

    print(f"merge-dryrun: corpus {corpus} ({n} records)"
          f"{' [+section B]' if '--with-b' in sys.argv else ''}\n")

    # 1+2: verify indices + resolve keep/drop per V1
    drops = set()
    keeps = {}
    for label, ia, ib, fa, fb in plan:
        for idx, frag in ((ia, fa), (ib, fb)):
            if idx >= n:
                fails.append(f"{label}: idx {idx} >= corpus {n}")
                continue
            title = norm(recs[idx].get('title', ''))
            if not re.search(frag.lower(), title):
                fails.append(f"{label}: idx {idx} title '{recs[idx].get('title','')[:60]}' does not match /{frag}/")
        if fails and fails[-1].startswith(label):
            continue
        ra, rb = recs[ia], recs[ib]
        sa, sb = len(ra.get('sources') or []), len(rb.get('sources') or [])
        la, lb = len(str(ra.get('summary') or '')), len(str(rb.get('summary') or ''))
        if label in ADJUDICATED_KEEP:
            keep = ADJUDICATED_KEEP[label]
        else:
            keep = ia if (sa, la) >= (sb, lb) else ib
        drop = ib if keep == ia else ia
        # multi-member events (Cisco, KEV-3): keep-side must be the hub
        if label in keeps and keeps[label] != keep:
            fails.append(f"{label}: inconsistent keep-side ({keeps[label]} vs {keep})")
        keeps[label] = keep
        drops.add(drop)
        events.append((label, keep, drop, sa, sb, la, lb))

    # 3: simulate
    surviving = [i for i in range(n) if i not in drops]
    old2new = {old: new for new, old in enumerate(surviving)}

    print(f"{'event':32s} {'keep':>4s} {'drop':>4s}  src(a/b)  sumlen(a/b)  rule")
    for label, keep, drop, sa, sb, la, lb in events:
        rule = 'ADJ' if label in ADJUDICATED_KEEP else 'V1'
        print(f"{label:32s} {keep:4d} {drop:4d}  {sa}/{sb}       {la}/{lb}       {rule}")

    print(f"\ndrops: {len(drops)}  corpus {n} -> {len(surviving)}")
    if len(drops) != len(events):
        fails.append(f"drop count {len(drops)} != event count {len(events)} (keep/drop collision?)")

    # 4+5: blast radius on rec-NN refs (1-based prose convention)
    lowest_drop = min(drops)
    total = dangle = shift = 0
    files_scanned = 0
    for g in SCAN_GLOBS:
        for path in sorted(glob.glob(g)):
            if not os.path.isfile(path):
                continue
            files_scanned += 1
            text = open(path, errors='replace').read()
            for m in re.finditer(r'\brec-(\d+)\b', text):
                idx = int(m.group(1)) - 1
                if idx < 0 or idx >= n:
                    continue  # out-of-corpus refs (older corpora) not disturbed by this edit
                total += 1
                if idx in drops:
                    dangle += 1
                elif idx > lowest_drop:
                    shift += 1
    disturbed = dangle + shift
    print(f"\nE2 blast radius (rec-NN refs, 1-based, idx<{n}): {total} refs in {files_scanned} files")
    print(f"  DANGLE {dangle} (point at dropped idx) | SHIFT {shift} (above lowest drop {lowest_drop}) | disturbed {disturbed}/{total}")

    # 6: verification verdict
    print()
    caveated = [e[0] for e in events if e[0] in CAVEATS]
    if caveated:
        print("FACT-LOSS CAVEATS (resolve before/at execution):")
        for c in caveated:
            print(f"  ! {c}: {CAVEATS[c]}")
        print()
    if fails:
        print(f"VERIFY: {len(fails)} FAILURE(S)")
        for f in fails:
            print(f"  FAIL {f}")
        rc = 1
    else:
        print(f"VERIFY: all {len(plan)} events verified against live corpus; "
              f"plan reproduces {n} -> {len(surviving)} records")
        rc = 0
    sys.exit(rc)

if __name__ == '__main__':
    main()