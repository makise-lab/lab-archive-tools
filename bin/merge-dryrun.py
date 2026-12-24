#!/usr/bin/env python3
"""merge-dryrun.py — read-only rehearsal of the D4 dup-pair merge execution.

merge-rules.json E1 says: re-derive all indices from the live file at
execution time; decision numbers decay. This tool rehearses that execution
WITHOUT touching the corpus:

  1. Encodes the adjudicated conservative merge plan (the 16-drop branch +
     the 3 R2 same-event re-coverages = 19 drops, 120 -> 101) as events with
     0-based pair indices and title fragments.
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
# keep/drop resolved by V1 unless in ADJUDICATED.
EVENTS = [
    ('Atlas Copco group-wide',        0,  10,  'atlas copco',            'atlas copco'),
    ('Sundsvall municipal email',     1,   9,  'sundsvall',              'sundsvall'),
    ('NemesIIS/ARTEX wave',          12,  22,  'nemesiis',               r'nemesiis|artex|80\+'),
    ('KEV ONLYOFFICE-142119',        16,  27,  'onlyoffice|142119',      'onlyoffice|142119'),
    ('KEV vCenter-123903',           17,  26,  'vcenter|123903',         'vcenter|123903'),
    ('Karlskoga insider conviction', 11,  20,  'karlskoga',              'karlskoga'),
    ('Cisco ASA/FTD CVE-2026-131524',24,  83,  'cisco|131524',           'cisco|131524'),
    ('Cisco cluster member 66',      24,  66,  'cisco|131524',           'cisco|131524'),
    ('KEV three-adds PingAM et al.', 47,  64,  'pingam|barracuda|drupal', 'pingam|barracuda|drupal'),
    ('KEV three-adds member 82',     47,  82,  'pingam|barracuda|drupal', 'pingam'),
    ('Polisen system supplier',      49,  68,  'polismyndigheten|polisen', 'polisen|polismyndigheten'),
    ('Payex/Coop Matkonto',          35,  53,  'payex|pay',              'payex|coop'),
    ('Mitel MiCollab zero-days',     78,  91,  'mitel',                  'mitel'),
    ('Omaha/Douglas ransomware',    100, 112,  'omaha',                  'omaha'),
    ('Akira Operation Dystopia',     56, 106,  'dystopia|akira',         'dystopia|akira'),
    ('Ivanti ITSM cloud',           104, 118,  'ivanti',                 'ivanti'),
    ('Nova Scotia files accessed',   40,  57,  'nova scotia',            'nova scotia'),
    ('USPS/The Cabal',               87,  99,  'usps',                   'usps'),
    ('CERT-SE holiday advisory',     96, 109,  'cert-se|holiday|jul',    'cert-se|holiday|ny'),
]

# Adjudicated keep-side overrides (V1 mechanical result would otherwise win):
ADJUDICATED_KEEP = {
    'Ivanti ITSM cloud': 104,          # 08:46 tick adjudication: keep-104/drop-118
    'Akira Operation Dystopia': 56,    # 106 is the re-report of 56 (08:33 tick);
                                       # the (8,56) takedown edge stays user-judgment
    'Atlas Copco group-wide': 10,      # 12-18 memo table: keep 10 (Cision primary,
                                       # carries 'authorities informed/restoration');
                                       # V1 sumlen alone picks 0 - the memo adjudication
                                       # wins (primary-source rule, not length rule)
}

def norm(s):
    return re.sub(r'[^a-z0-9 ]', ' ', str(s).lower())

def main():
    corpus = CORPUS_DEFAULT
    if '--corpus' in sys.argv:
        corpus = sys.argv[sys.argv.index('--corpus') + 1]
    recs = [json.loads(l) for l in open(corpus) if l.strip()]
    n = len(recs)
    fails = []
    events = []

    print(f"merge-dryrun: corpus {corpus} ({n} records)\n")

    # 1+2: verify indices + resolve keep/drop per V1
    drops = set()
    keeps = {}
    for label, ia, ib, fa, fb in EVENTS:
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
    if fails:
        print(f"VERIFY: {len(fails)} FAILURE(S)")
        for f in fails:
            print(f"  FAIL {f}")
        rc = 1
    else:
        print(f"VERIFY: all {len(EVENTS)} events verified against live corpus; "
              f"plan reproduces {n} -> {len(surviving)} records")
        rc = 0
    sys.exit(rc)

if __name__ == '__main__':
    main()