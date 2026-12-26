#!/usr/bin/env python3
"""alarm-ledger-census.py - first ledger-native alarm yield census (stdlib only).

Reads state/alarm-ledger.jsonl (machine twin of gate alarm emissions,
wired 2026-12-25) and classifies every non-OK row:

  TRANSIENT   - a gate whose non-OK run is followed by an OK run (self-resolved)
  FROZEN      - identical metric message repeated across builds (stuck state;
                the alarm repeats but the underlying count never moved)
  NOVEL       - any other non-OK row (first occurrence of its message shape)

v2 delta-constancy classifier (--v2 flag, memo H2 of
alarm-ledger-census-2026-12-26): for message shapes carrying an explicit
delta value (CUMULATIVE +N class), OK-presence is the WRONG boundary - a
gate can oscillate OK/alarm while the underlying delta never moves. v2
classifies by delta-value constancy across repeats:
  - all repeats carry the SAME delta value  -> FROZEN (delta-constancy)
  - repeats carry DIFFERENT delta values    -> TRANSIENT (condition moving)
  - shapes without delta info fall back to the v1 rule
Default output is v1; --v2 prints the v1-vs-v2 reclassification table.

Replaces the regex-over-notebook census class (46% over-match noise,
alarm-yield-census-2026-12-25 memo) with in-line verdicts at the source.

Usage: python3 ~/lab-archive/bin/alarm-ledger-census.py [--json] [--v2]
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

    # ---- v2 delta-constancy classifier (memo H2) ----
    # v1 class boundary is OK-presence; for shapes carrying an explicit
    # delta value the underlying condition may be static while the gate
    # oscillates. v2 classifies by delta-value constancy across repeats.
    # Grouping strips the delta value from the shape so that delta-MOVING
    # repeats (+5 then +7) land in one group and can be compared.
    _DELTA = re.compile(r'CUMULATIVE\s+([+-]?\d+)')
    _V2SHAPE = re.compile(r'CUMULATIVE\s+[+-]?\d+')
    v1_by_shape = {}  # (gate, v2_shape) -> v1 class (first row wins)
    for cls in ('TRANSIENT', 'FROZEN', 'NOVEL'):
        for g, raw in findings[cls]:
            key = (g, _V2SHAPE.sub('CUMULATIVE <+N>', normalize(raw)))
            v1_by_shape.setdefault(key, cls)

    v2_findings = defaultdict(list)
    reclass = []  # (gate, shape, n_repeats, deltas, v1, v2, reason)
    for g, seq in sorted(per_gate.items()):
        seq.sort(key=lambda x: x[0])
        shape_rows = defaultdict(list)  # v2_shape -> [(idx, raw, delta)]
        for i, (b, c, nm, raw) in enumerate(seq):
            if c == 'OK':
                continue
            m = _DELTA.search(raw)
            key = _V2SHAPE.sub('CUMULATIVE <+N>', nm)
            shape_rows[key].append((i, raw, m.group(1) if m else None))
        for nm, rows_ in shape_rows.items():
            v1cls = v1_by_shape.get((g, nm), '?')
            deltas = {d for _, _, d in rows_ if d is not None}
            has_nd = any(d is None for _, _, d in rows_)
            if len(rows_) >= 2 and not has_nd and len(deltas) == 1:
                v2cls = 'FROZEN'
                reason = 'delta-constancy (%s x%d)' % (next(iter(deltas)), len(rows_))
            elif len(rows_) >= 2 and not has_nd and len(deltas) > 1:
                v2cls = 'TRANSIENT'
                reason = 'delta-moving (%s)' % '/'.join(sorted(deltas))
            else:
                v2cls = v1cls  # no delta info or singleton: v1 rule stands
                reason = 'v1-fallback'
            v2_findings[v2cls].extend((g, raw) for _, raw, _ in rows_)
            if v2cls != v1cls:
                reclass.append((g, nm, len(rows_), sorted(deltas), v1cls, v2cls, reason))

    # --summary: single machine-readable line for the hourly build's
    # informational ledger-census line (project ledger-census-build-wiring,
    # 2026-12-26). v2 counts are the authoritative class boundary (H2
    # confirmed, ledger-census-v2 memo). Exit 0; findings are printed.
    if '--summary' in sys.argv:
        _vc = {c: len(v2_findings[c]) for c in ('TRANSIENT', 'FROZEN', 'NOVEL')}
        print('ledger-census: %d builds, %d rows, %d non-OK | '
              'v2: TRANSIENT=%d FROZEN=%d NOVEL=%d'
              % (len(builds), len(rows),
                 sum(1 for r in rows if r.get('cls') != 'OK'),
                 _vc['TRANSIENT'], _vc['FROZEN'], _vc['NOVEL']))
        return 0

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

    if '--v2' in sys.argv:
        print('--- v2 delta-constancy classifier ---')
        for cls in ('TRANSIENT', 'FROZEN', 'NOVEL'):
            items = v2_findings[cls]
            print('  %-10s %d' % (cls, len(items)))
            shown = defaultdict(int)
            for g, raw in items:
                shown[g] += 1
            for g, n in sorted(shown.items()):
                print('      %s x%d' % (g, n))
        print('  reclassified shapes: %d' % len(reclass))
        for g, nm, n, deltas, v1, v2, reason in reclass:
            print('      %s: %s -> %s (%s, deltas=%s, x%d)'
                  % (g, v1, v2, reason, ','.join(deltas) or '-', n))
        if reclass:
            print('  H2 verdict: v1 OK-presence boundary reclassified for %d shape(s)'
                  % len({(g, nm) for g, nm, *_ in reclass}))
        else:
            print('  H2 verdict: no reclassification - v1 boundary stands on this window')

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