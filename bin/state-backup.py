#!/usr/bin/env python3
"""state-backup.py — rotating snapshot ring for the autonomy state.json.

Origin: 2026-12-26 14:51 gate-trio incident. A raw bypass write folded
27 project dicts into open_threads and dropped active_projects +
idea_backlog; the backlog was declared unrecoverable from file backups and
had to be reconstructed by notebook archaeology (15:02 tick). A snapshot
ring would have made that a one-command restore.

Design (hard-limit compliant):
  state/backups/ring/    rotating hourly ring, newest KEEP=72 kept,
                         older ring members pruned (generated copies,
                         rotation is the point).
  state/backups/corrupt/ append-only, NEVER pruned: every snapshot taken
                         while state.json fails json.load is stamped
                         -CORRUPT and kept forever (forensic record of
                         the corruption class itself).

Modes:
  (default)        snapshot current state.json into the ring; if it does
                   not parse, also copy to corrupt/ with -CORRUPT suffix.
                   Prints one line: state-backup: ...
  --verify         newest ring member parses + key-count diff vs live
                   (rc0 match-or-warn, rc1 no backup / both broken)
  --restore-dryrun PATH  parse PATH, print key counts + per-key shapes,
                   change nothing (the pre-restore check)

Stdlib only. Exit codes: 0 ok, 1 problem.
"""
import json, os, sys, glob, shutil, argparse, datetime

HOME = os.environ.get('HOME', '/home/makise')
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json' if False else os.path.join(HOME, '.hermes/cache/autonomy/state.json')
BACKUP_DIR = os.path.join(HOME, 'lab-archive', 'state', 'backups')
RING = os.path.join(BACKUP_DIR, 'ring')
CORRUPT = os.path.join(BACKUP_DIR, 'corrupt')
KEEP = 72

def ts():
    return datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')

def parses(path):
    try:
        with open(path) as f:
            json.load(f)
        return True, None
    except Exception as e:
        return False, str(e)

def key_summary(d):
    out = {}
    for k, v in d.items():
        if isinstance(v, list):
            out[k] = 'list[%d]' % len(v)
        elif isinstance(v, dict):
            out[k] = 'dict{%d}' % len(v)
        else:
            out[k] = type(v).__name__
    return out

def do_snapshot():
    os.makedirs(RING, exist_ok=True)
    os.makedirs(CORRUPT, exist_ok=True)
    if not os.path.exists(STATE):
        print('state-backup: SKIP no state.json at %s' % STATE)
        return 0
    ok, err = parses(STATE)
    dest = os.path.join(RING, 'state-%s.json' % ts())
    shutil.copy2(STATE, dest)
    note = ''
    if not ok:
        cdest = os.path.join(CORRUPT, 'state-%s-CORRUPT.json' % ts())
        shutil.copy2(STATE, cdest)
        note = ' CORRUPT-snapshot kept at %s (%s)' % (cdest, err)
    # rotate ring
    ring = sorted(glob.glob(os.path.join(RING, 'state-*.json')))
    for old in ring[:-KEEP]:
        os.remove(old)
    print('state-backup: snapshot %s (ring %d/%d)%s'
          % (os.path.basename(dest), min(len(ring), KEEP), KEEP, note))
    return 0

def do_verify():
    ring = sorted(glob.glob(os.path.join(RING, 'state-*.json')))
    if not ring:
        print('state-backup: FAIL no ring members')
        return 1
    newest = ring[-1]
    ok_n, err_n = parses(newest)
    ok_l, err_l = parses(STATE)
    if not ok_n:
        # newest ring member is the corrupt snapshot itself; find the newest
        # PARSEABLE member as the restore candidate (the 14:51 scenario).
        cand = None
        for p in reversed(ring[:-1] if len(ring) > 1 else []):
            ok_p, _ = parses(p)
            if ok_p:
                cand = p
                break
        print('state-backup: FAIL newest backup %s unparseable (%s)%s'
              % (newest, err_n,
                 '; newest parseable restore candidate: %s' % os.path.basename(cand) if cand
                 else '; NO parseable ring member'))
        return 1
    if not ok_l:
        print('state-backup: WARN live state.json unparseable (%s); backup %s intact' % (err_l, os.path.basename(newest)))
        return 0
    a = key_summary(json.load(open(newest)))
    b = key_summary(json.load(open(STATE)))
    diffs = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
    print('state-backup: VERIFY newest=%s keys=%d; %s'
          % (os.path.basename(newest), len(a),
             'shapes match live' if not diffs else 'SHAPE DIFFS: %s' % ', '.join(sorted(diffs))))
    return 0

def do_restore_dryrun(path):
    ok, err = parses(path)
    if not ok:
        print('state-backup: RESTORE-DRYRUN FAIL %s unparseable (%s)' % (path, err))
        return 1
    d = json.load(open(path))
    print('state-backup: RESTORE-DRYRUN %s ->' % path)
    for k, v in key_summary(d).items():
        print('  %s: %s' % (k, v))
    print('restore command (manual, after user ack): cp %s %s' % (path, STATE))
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--restore-dryrun', metavar='PATH')
    args = ap.parse_args()
    if args.verify:
        return do_verify()
    if args.restore_dryrun:
        return do_restore_dryrun(args.restore_dryrun)
    return do_snapshot()

if __name__ == '__main__':
    sys.exit(main())