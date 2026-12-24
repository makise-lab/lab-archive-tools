#!/usr/bin/env python3
"""brief-numbers-check.py - staleness alarm for corpus-count claims in the
pending-decision brief.

Failure mode this catches (2026-12-24, decision-binder-d4-refresh): the D4
corpus-count numbers in proposals/pending-decision-brief-*.md went stale
THREE times in 24 h (94 -> 106 -> 120) because each daily digest appends
records to incidents.jsonl while the brief is append-only. The 2026-12-22
decision-decay memo predicted this recurrence. This tool makes the next
refresh self-service: it extracts every corpus-size claim from the newest
brief, compares against the live corpus, and alarms when the live corpus
has grown past the brief's latest claim.

Assumption (documented): the corpus only grows (append-only convention), and
the newest addendum carries the largest claimed number, so max(claims) is
the brief's latest authoritative corpus size. An AHEAD verdict (live < max
claim) is anomalous and flagged, never silently ignored.

Read-only. Warn-only: rc=0 always unless the brief or corpus file is
missing (rc=2). Intended wiring: build-archive.py non-fatal gate (same
pattern as decisions-drift.py / vocab-drift gate).
"""
import glob
import re
import sys
from pathlib import Path

HOME = Path.home()
BRIEF_GLOB = str(HOME / 'lab-archive' / 'proposals' / 'pending-decision-brief-*.md')
CORPUS = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'

# Corpus-size claim patterns. Each yields (line_number, claimed_size, context).
# Kept narrow on purpose: only claims about TOTAL corpus size, not drop
# counts or per-decision sub-counts (those are derived, not staleness-prone
# in the same way; the drop-count arithmetic is re-derived at execution).
CLAIM_RES = [
    re.compile(r'corpus is now (\d+) records'),
    re.compile(r'corpus is (\d+) records'),
    re.compile(r'Live corpus is\s+(\d+)'),          # single-line form
    # (trailing "Live corpus is" at EOL handled separately below - no group)
    re.compile(r'corpus, (\d+) records'),
    re.compile(r'\((\d+) -> \d+/\d+ records\)'),     # "(120 -> 102/101 records)"
    re.compile(r'\((\d+) -> \d+\)'),                 # "(120 -> 104)"
    re.compile(r'(\d+)\s*->\s*\d+/\d+ records'),     # "120 -> 102/101 records"
]


def find_brief(explicit=None):
    if explicit:
        p = Path(explicit)
        return p if p.exists() else None
    cands = sorted(glob.glob(BRIEF_GLOB), key=lambda p: Path(p).stat().st_mtime)
    return Path(cands[-1]) if cands else None


def count_corpus(path):
    n = 0
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.strip():
                n += 1
    return n


def extract_claims(text):
    """Return list of dicts {line, claim, ctx} for every corpus-size claim."""
    lines = text.split('\n')
    claims = []
    seen = set()
    for i, line in enumerate(lines, 1):
        for rx in CLAIM_RES:
            for m in rx.finditer(line):
                v = int(m.group(1))
                # sanity: corpus-size claims are 2-4 digits; skip noise
                if not (2 <= v <= 9999):
                    continue
                key = (i, v)
                if key in seen:
                    continue
                seen.add(key)
                claims.append({'line': i, 'claim': v,
                               'ctx': line.strip()[:90]})
        # "Live corpus is" at end of line -> value on next line
        if re.search(r'Live corpus is\s*$', line):
            if i < len(lines):
                m = re.match(r'\s*(\d+)', lines[i])
                if m and (i + 1, int(m.group(1))) not in seen:
                    claims.append({'line': i + 1, 'claim': int(m.group(1)),
                                   'ctx': lines[i].strip()[:60] + ' / ' + lines[i].strip()[:30]})
    return claims


def main():
    args = sys.argv[1:]
    brief_arg = corpus_arg = None
    if '--brief' in args:
        brief_arg = args[args.index('--brief') + 1]
    if '--corpus' in args:
        corpus_arg = args[args.index('--corpus') + 1]

    brief = find_brief(brief_arg)
    if brief is None:
        print('brief-numbers-check: ERROR no brief found %s' % BRIEF_GLOB)
        return 2
    corpus_path = Path(corpus_arg) if corpus_arg else CORPUS
    if not corpus_path.exists():
        print('brief-numbers-check: ERROR corpus missing %s' % corpus_path)
        return 2

    text = brief.read_text(encoding='utf-8')
    claims = extract_claims(text)
    live = count_corpus(corpus_path)

    print('brief-numbers-check: %s' % brief.name)
    print('  live corpus      : %d records (%s)' % (live, corpus_path.name))
    if not claims:
        print('  verdict          : NO-CLAIMS (no corpus-size claims found;'
              ' brief may predate the claim convention)')
        return 0

    for c in claims:
        print('  claim L%-4d: %4d  | %s' % (c['line'], c['claim'], c['ctx']))
    mx = max(c['claim'] for c in claims)
    if live == mx:
        print('  verdict          : FRESH (latest claim %d == live %d)' % (mx, live))
    elif live > mx:
        print('  ALARM            : STALE by %d record(s) - live %d > latest claim %d.'
              % (live - mx, live, mx))
        print('                     A digest appended since the last brief'
              ' refresh; append an addendum with the new arithmetic.')
    else:
        print('  ALARM            : AHEAD - live %d < latest claim %d'
              ' (anomalous; corpus shrinks only via merge/repair edits).'
              % (live, mx))
    return 0


if __name__ == '__main__':
    sys.exit(main())