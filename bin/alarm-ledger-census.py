#!/usr/bin/env python3
"""alarm-ledger-census.py - first ledger-native alarm yield census (stdlib only).

Reads state/alarm-ledger.jsonl (machine twin of gate alarm emissions,
wired 2026-12-25) and classifies every non-OK row:

  TRANSIENT   - a gate whose non-OK run is followed by an OK run (self-resolved)
  FROZEN      - identical metric message repeated across builds (stuck state;
                the alarm repeats but the underlying count never moved)
  NOVEL       - any other non-OK row (first occurrence of its message shape)

Replaces the regex-over-notebook census class (46% over-match noise,
alarm-yield-census-2026-12-25 memo) with in-line verdicts at the source.

Usage: python3 ~/lab-archive/bin/alarm-ledger-census.py [--json]
Exit 0 = census ran; findings are printed, not graded.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HOME = Path.home()
LEDGER = HOME / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'

# metric-shape normalizer: strip volatile counters (build-ago, timestamps)
_NORM = [
    (re.compile(r'\d+ builds? ago'), '<N> builds ago'),
    (re.compile(r'\d{4}-\d{2}-\d{2}T[\d:]+Z'), '<TS>'),
    (re.compile(r'pass=\d+ fail=\d+'), 'pass=<N> fail=<N>'),
]


def normalize(msg):
    for pat, rep in _NORM:
        msg = pat.sub(rep, msg)
    return msg


def main():
    as_json = '--json' in sys.argv
    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    if not rows:
        print('alarm-ledger-census: ledger empty')
        return 0

    # build order by first-appearance ts
    first_seen = {}
    for r in rows:
        b = r.get('build')
        if b and (b not in first_seen or r['ts'] < first_seen[b]):
            first_seen[b] = r['ts']
    builds = sorted(first_seen, key=first_seen.get)

    per_gate = defaultdict(list)  # gate -> [(build_idx, cls, norm_msg, raw)]
    for r in rows:
        g = r.get('gate')
        if g and r.get('build') in first_seen:
            per_gate[g].append((builds.index(r['build']), r.get('cls', '?'),
                                normalize(r.get('msg', '')), r.get('msg', '')))

    findings = defaultdict(list)
    for g, seq in sorted(per_gate.items()):
        seq.sort(key=lambda x: x[0])
        # for each non-OK row: is a later OK row for same gate present?
        ok_idx = [i for i, (b, c, _, _) in enumerate(seq) if c == 'OK']
        for i, (b, c, nm, raw) in enumerate(seq):
            if c == 'OK':
                continue
            later_ok = any(j > i for j in ok_idx)
            same_shape = [k for k, (_, c2, nm2, _) in enumerate(seq)
                          if nm2 == nm and k != i]
            if later_ok and same_shape:
                findings['TRANSIENT'].append((g, raw))
            elif same_shape:
                findings['FROZEN'].append((g, raw))
            else:
                findings['NOVEL'].append((g, raw))

    n_builds = len(builds)
    n_rows = len(rows)
    n_nonok = sum(1 for r in rows if r.get('cls') != 'OK')
    print('alarm-ledger-census: %d builds, %d rows, %d non-OK' %
          (n_builds, n_rows, n_nonok))
    for cls in ('TRANSIENT', 'FROZEN', 'NOVEL'):
        items = findings[cls]
        print('  %-10s %d' % (cls, len(items)))
        shown = defaultdict(int)
        for g, raw in items:
            shown[g] += 1
        for g, n in sorted(shown.items()):
            print('      %s x%d' % (g, n))

    if as_json:
        out = {
            'builds': n_builds, 'rows': n_rows, 'non_ok': n_nonok,
            'classes': {c: [{'gate': g, 'msg': m} for g, m in v]
                        for c, v in findings.items()},
        }
        print(json.dumps(out, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())