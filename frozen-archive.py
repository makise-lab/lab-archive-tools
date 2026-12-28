#!/usr/bin/env python3
"""frozen-archive.py - derived extracted view of alarm-ledger FROZEN rows.

Backlog #60 (consolidation-retention-policy F3, memo #20 TIER-2):
the alarm ledger is append-only, so a "cold archive" of frozen alarms can
only ever be a DERIVED view. This tool extracts every ledger row that the
authoritative v1 census (alarm-ledger-census.py) classifies FROZEN into
state/frozen-archive.jsonl, with extraction metadata in
state/frozen-archive-meta.json. Both files are rewritten atomically on
each run (derived => regenerable; the ledger itself is never touched).

Classification reuses the census's own normalize() via importlib (no
logic duplication beyond the ~15-line v1 rule loop) and self-verifies
against a live `alarm-ledger-census.py --json` run (--verify, on by
default): extracted FROZEN count must equal the census's, else rc 1.

TRIGGER (memo #20 F3, quantified): build when FROZEN rows >= 300 OR
ledger >= 1.0 MB (1_000_000 bytes). Below trigger the tool reports
PENDING status and writes nothing unless --force.

Usage: python3 ~/lab-archive/bin/frozen-archive.py [--force] [--no-verify]
Exit 0 = ran (status reported); 1 = verify mismatch or IO error.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
BIN = HOME / 'lab-archive' / 'bin'
STATE = HOME / 'lab-archive' / 'state'
LEDGER = STATE / 'alarm-ledger.jsonl'
OUT = STATE / 'frozen-archive.jsonl'
META = STATE / 'frozen-archive-meta.json'

TRIGGER_ROWS = 300
TRIGGER_BYTES = 1_000_000


def _load_census_module():
    """Import alarm-ledger-census.py (hyphenated name) to reuse normalize()."""
    spec = importlib.util.spec_from_file_location(
        'alarm_ledger_census', BIN / 'alarm-ledger-census.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classify_frozen_rows(rows, normalize):
    """Mirror of census v1 rule, keeping FULL row references.

    FROZEN = non-OK row whose normalized message shape repeats (any
    other row, incl. OK) AND no later OK row exists for the same gate.
    Returns list of (gate, raw_row) in ledger order.
    """
    first_seen = {}
    for r in rows:
        b = r.get('build')
        if b and (b not in first_seen or r['ts'] < first_seen[b]):
            first_seen[b] = r['ts']
    builds = sorted(first_seen, key=first_seen.get)

    per_gate = defaultdict(list)
    for idx, r in enumerate(rows):
        g = r.get('gate')
        if g and r.get('build') in first_seen:
            per_gate[g].append((builds.index(r['build']), idx,
                                r.get('cls', '?'),
                                normalize(r.get('msg', '')), r))

    frozen = []
    for g, seq in sorted(per_gate.items()):
        seq.sort(key=lambda x: x[0])
        ok_idx = [i for i, (b, _, c, _, _) in enumerate(seq) if c == 'OK']
        for i, (b, idx, c, nm, raw) in enumerate(seq):
            if c == 'OK':
                continue
            later_ok = any(j > i for j in ok_idx)
            same_shape = [k for k, (_, _, _, nm2, _) in enumerate(seq)
                          if nm2 == nm and k != i]
            if same_shape and not later_ok:
                frozen.append((g, raw))
    return frozen


def _atomic_write(path, text):
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def main():
    force = '--force' in sys.argv
    verify = '--no-verify' not in sys.argv

    rows = [json.loads(l) for l in open(LEDGER) if l.strip()]
    if not rows:
        print('frozen-archive: ledger empty')
        return 0

    mod = _load_census_module()
    frozen = classify_frozen_rows(rows, mod.normalize)
    n_frozen = len(frozen)
    n_bytes = os.path.getsize(LEDGER)
    trig_rows = n_frozen >= TRIGGER_ROWS
    trig_bytes = n_bytes >= TRIGGER_BYTES
    trigger_met = trig_rows or trig_bytes

    which = []
    if trig_rows:
        which.append('FROZEN rows %d >= %d' % (n_frozen, TRIGGER_ROWS))
    if trig_bytes:
        which.append('ledger %d B >= %d B' % (n_bytes, TRIGGER_BYTES))

    print('frozen-archive: %d FROZEN rows, ledger %d B | trigger %s%s'
          % (n_frozen, n_bytes,
             'MET' if trigger_met else 'PENDING',
             (' (' + '; '.join(which) + ')') if which else ''))

    # self-verification against the authoritative census
    verify_note = 'skipped'
    if verify:
        try:
            out = subprocess.run(
                [sys.executable, str(BIN / 'alarm-ledger-census.py'), '--json'],
                capture_output=True, text=True, timeout=120)
            # census prints the human table first, then an indent=1 JSON
            # object starting with '{' on its own line; take from there.
            lines = out.stdout.splitlines()
            start = next((i for i, l in enumerate(lines) if l == '{'), None)
            if start is None:
                raise ValueError('no JSON block in census output')
            census = json.loads('\n'.join(lines[start:]))
            n_census = len(census['classes'].get('FROZEN', []))
            if n_census == n_frozen:
                verify_note = 'match (%d == census FROZEN)' % n_frozen
            else:
                verify_note = 'MISMATCH extracted=%d census=%d' % (
                    n_frozen, n_census)
                print('frozen-archive: VERIFY FAIL %s' % verify_note)
                return 1
        except Exception as e:
            verify_note = 'census-run-error: %s' % e
            print('frozen-archive: VERIFY ERROR %s' % verify_note)
            return 1

    if not trigger_met and not force:
        print('frozen-archive: below trigger - no write (use --force to '
              'pre-build)')
        return 0

    if force and not trigger_met:
        print('frozen-archive: --force pre-build below trigger')

    by_gate = defaultdict(int)
    for g, _ in frozen:
        by_gate[g] += 1

    lines = [json.dumps(raw, sort_keys=True) for _, raw in frozen]
    _atomic_write(OUT, '\n'.join(lines) + '\n')

    meta = {
        'extracted_utc': datetime.now(timezone.utc)
            .strftime('%Y-%m-%dT%H:%M:%SZ'),
        'source': str(LEDGER),
        'source_rows': len(rows),
        'source_bytes': n_bytes,
        'frozen_rows': n_frozen,
        'frozen_by_gate': dict(sorted(by_gate.items())),
        'trigger': {
            'threshold_rows': TRIGGER_ROWS, 'threshold_bytes': TRIGGER_BYTES,
            'frozen_now': n_frozen, 'ledger_bytes_now': n_bytes,
            'met': trigger_met, 'which': which, 'forced': force,
        },
        'verify': verify_note,
        'classifier': 'census v1 rule (OK-presence boundary), '
                      'normalize() reused via importlib',
    }
    _atomic_write(META, json.dumps(meta, indent=1) + '\n')
    print('frozen-archive: wrote %s (%d rows) + %s | verify: %s'
          % (OUT.name, n_frozen, META.name, verify_note))
    return 0


if __name__ == '__main__':
    sys.exit(main())