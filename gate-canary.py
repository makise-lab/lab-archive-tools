#!/usr/bin/env python3
"""gate-canary.py — one-command proof that build-wired gates can still ALARM.

gate-existence-check.py proves labels are still PRINTED (presence). This tool
goes one layer deeper: for every gate whose alarm path is drillable, it runs
the gate against a synthetic STALE/BROKEN input (or its own --selftest) and
asserts the alarm fires. A gate that prints its label but silently returns
OK on garbage (the 12:17 three-gate simultaneous-decay class, one layer
deeper) shows up here as CANARY-FAIL.

Project: gate-canary-suite (seeded 2026-12-24 15:0x CET tick).
Inventory (step 1) mapped all 21 build-wired labels to their hook machinery:
  - 4 gates carry --selftest / fixture runners (built-in expectations)
  - 4 more are targetable via path arguments (fixture drills below)
  - the rest hardcode their inputs -> NO-HOOK until a hook is added
    (recorded in the memo; hook additions are step 3 of the project)

Drill semantics: each drill declares EXPECT as one of
  rc0            -> command must exit 0 (selftest convention)
  rc-nonzero     -> command must exit != 0 (alarm)
  detect:<key>   -> --json output must carry counts[key] >= 1 (delta-alarm
                    gates return rc0 by design; detection is the signal)

Exit codes: 0 all drills pass; 1 one or more FAIL; 2 harness error.
Stdlib only. Read-only against live data (fixtures live in scratch).
"""
import json
import os
import subprocess
import sys
import tempfile

BIN = os.path.expanduser('~/lab-archive/bin')
PY = sys.executable


def run(cmd, cwd=None):
    p = subprocess.run([PY] + cmd, capture_output=True, text=True, timeout=120,
                       cwd=cwd)
    return p.returncode, p.stdout, p.stderr


def drill_selftest(label, script, extra=()):
    rc, out, err = run([os.path.join(BIN, script), *extra])
    ok = rc == 0
    return (label, 'rc0', ok, 'rc=%d' % rc)


def drill_rc(label, script, fixture_text, fixture_name, extra_pre=()):
    with tempfile.NamedTemporaryFile('w', suffix=fixture_name,
                                     delete=False) as f:
        f.write(fixture_text)
        path = f.name
    try:
        rc, out, err = run([os.path.join(BIN, script), *extra_pre, path])
        ok = rc != 0
        return (label, 'rc-nonzero', ok, 'rc=%d' % rc)
    finally:
        os.unlink(path)


def drill_detect(label, script, fixture_text, fixture_name, key, extra_pre=()):
    with tempfile.NamedTemporaryFile('w', suffix=fixture_name,
                                     delete=False) as f:
        f.write(fixture_text)
        path = f.name
    try:
        rc, out, err = run([os.path.join(BIN, script), *extra_pre, path,
                            '--json'])
        try:
            d = json.loads(out)
            n = d.get('counts', {}).get(key, 0)
        except Exception:
            n = -1
        ok = n >= 1
        return (label, 'detect:%s>0' % key, ok, 'count=%s' % n)
    finally:
        os.unlink(path)


def main():
    results = []

    # --- selftest drills (built-in synthetic expectations) ---
    results.append(drill_selftest('notebook-lint', 'notebook-lint-selftest.py',
                                  ['--fixtures']))
    results.append(drill_selftest('projects-staleness',
                                  'projects-staleness.py', ['--selftest']))
    results.append(drill_selftest('contract-extract', 'contract-extract.py',
                                  ['--selftest']))
    results.append(drill_selftest('contract-matrix-gate',
                                  'contract-matrix-gate.py', ['--selftest']))

    # --- fixture drills (verified alarm semantics 15:0x inventory) ---
    # state-lint takes --state PATH; call constructed manually below.
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
        f.write('{"recent": "not-a-list", "open_threads": [],'
                ' "active_projects": [], "idea_backlog": []}\n')
        bstate = f.name
    try:
        rc, out, err = run([os.path.join(BIN, 'state-lint.py'),
                            '--state', bstate])
        results.append(('state-lint', 'rc-nonzero', rc != 0, 'rc=%d' % rc))
    finally:
        os.unlink(bstate)

    results.append(drill_detect(
        'notebook-lint', 'notebook-lint.py',
        '2026-12-24 15:00 CET | tick | menu-e | extra | pipe | six\n',
        '.md', 'extra-pipe', ['--notebook']))

    results.append(drill_rc(
        'digest-format-gate', 'digest-format-gate.py',
        'garbage not a digest\n', '.txt', ['--file']))

    results.append(drill_rc(
        'gate-existence-check', 'gate-existence-check.py',
        'validate: ok\nlint-gate: ok\n', '.log', ['--log']))

    # --- report ---
    fails = 0
    for label, expect, ok, detail in results:
        print('%-22s %-22s %s  (%s)' % (label, expect,
                                        'CANARY-OK' if ok else 'CANARY-FAIL',
                                        detail))
        if not ok:
            fails += 1

    nohook = ['validate-dataset', 'vocab-drift', 'schema-lint',
              'citation-index', 'mirror-freshness', 'kev-cadence',
              'decisions-drift', 'site-link-check', 'dedup-probe',
              'cron-ref-check', 'brief-numbers-check', 'backlog-audit',
              'integrity (dataset-integrity)', 'sync (deploy-sync)',
              'citation-format']
    print('---')
    print('canary: %d/%d drills OK; %d labels NO-HOOK (hardcoded inputs;'
          ' hook additions = project step 3)' % (len(results) - fails,
                                                 len(results), len(nohook)))
    return 1 if fails else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as exc:
        print('gate-canary: harness error: %s' % exc)
        sys.exit(2)