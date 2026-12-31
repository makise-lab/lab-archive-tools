#!/usr/bin/env python3
"""package-surface-audit.py — mechanical guard on the 'stdlib only, never
install packages' hard limit at the INSTALL surface.

Origin: hard-limit-gate-coverage-audit (2026-12-31 12:35 CET) adjudicated
the stdlib-import-audit gate as covering imports but leaving one behavioral
residual: a package can be installed without ever being imported, which an
import scanner never sees. importlib.metadata enumerates INSTALLED
distributions regardless of imports, closing that residual mechanically.

Modes:
  (default)       compare live installed surface vs baseline.
                  NEW / VERSION-CHANGED  -> rc1 (alarm)
                  REMOVED                -> INFO line, rc0
                  all equal              -> rc0
                  baseline missing       -> rc2
  --snapshot      write/replace the baseline (re-adjudicate after a known
                  change; same precedent as port-surface-audit --snapshot)
  --state PATH    alternate baseline path (used by --selftest)
  --selftest      in-memory diff drills (new/changed/removed/ok) +
                  missing-baseline rc2 path; rc0 if all pass

Baseline: ~/lab-archive/state/package-surface-baseline.json
  {"captured": iso, "python": <version>, "packages": {name: [versions]}}

Only stdlib (importlib.metadata, json, sys, os, argparse-free manual flags).
"""
import importlib.metadata
import json
import os
import sys
import time

HOME = '/home/makise'
DEFAULT_STATE = HOME + '/lab-archive/state/package-surface-baseline.json'


def collect():
    """Return {name: sorted list of installed versions} from import metadata."""
    pkgs = {}
    for dist in importlib.metadata.distributions():
        try:
            name = dist.metadata['Name']
            ver = dist.version
        except Exception:
            continue
        if not name or not ver:
            continue
        pkgs.setdefault(name, set()).add(ver)
    return {k: sorted(v) for k, v in pkgs.items()}


def diff(base, live):
    """Return (findings, rc). findings = list of 'package-surface-audit: ...'
    lines. rc: 0 ok, 1 alarm (NEW/VERSION-CHANGED)."""
    findings = []
    rc = 0
    for name in sorted(live):
        if name not in base:
            findings.append('package-surface-audit: NEW %s==%s'
                            % (name, ','.join(live[name])))
            rc = 1
        elif base[name] != live[name]:
            findings.append('package-surface-audit: VERSION-CHANGED %s %s -> %s'
                            % (name, ','.join(base[name]),
                               ','.join(live[name])))
            rc = 1
    for name in sorted(base):
        if name not in live:
            findings.append('package-surface-audit: INFO REMOVED %s (was %s)'
                            % (name, ','.join(base[name])))
    return findings, rc


def load_baseline(path):
    with open(path) as f:
        return json.load(f)


def main(argv):
    args = list(argv)
    state_path = DEFAULT_STATE
    if '--state' in args:
        i = args.index('--state')
        state_path = args[i + 1]
        del args[i:i + 2]

    if '--selftest' in args:
        return selftest()

    live = collect()

    if '--snapshot' in args:
        base = {'captured': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                'python': sys.version.split()[0],
                'packages': live}
        tmp = state_path + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(base, f, indent=1, sort_keys=True)
        os.replace(tmp, state_path)
        print('package-surface-audit: SNAPSHOT %d distributions -> %s'
              % (len(live), state_path))
        return 0

    if not os.path.exists(state_path):
        print('package-surface-audit: MISSING baseline %s '
              '(run --snapshot to capture)' % state_path)
        return 2

    try:
        base_doc = load_baseline(state_path)
    except Exception as e:
        print('package-surface-audit: BAD baseline %s: %s' % (state_path, e))
        return 2
    base = base_doc.get('packages', {})

    findings, rc = diff(base, live)
    if not findings:
        print('package-surface-audit: OK n=%d (live == baseline %s)'
              % (len(live), base_doc.get('captured', '?')))
    for line in findings:
        print(line)
    return rc


def selftest():
    ok = True
    # drill 1: NEW package -> rc1
    f, rc = diff({'a': ['1.0']}, {'a': ['1.0'], 'b': ['2.0']})
    ok &= (rc == 1 and any('NEW b==2.0' in x for x in f))
    # drill 2: VERSION-CHANGED -> rc1
    f, rc = diff({'a': ['1.0']}, {'a': ['1.1']})
    ok &= (rc == 1 and any('VERSION-CHANGED a 1.0 -> 1.1' in x for x in f))
    # drill 3: REMOVED -> INFO rc0
    f, rc = diff({'a': ['1.0'], 'gone': ['0.9']}, {'a': ['1.0']})
    ok &= (rc == 0 and any('INFO REMOVED gone' in x for x in f))
    # drill 4: identical -> rc0 no findings
    f, rc = diff({'a': ['1.0']}, {'a': ['1.0']})
    ok &= (rc == 0 and not f)
    # drill 5: multi-version set change -> rc1
    f, rc = diff({'a': ['1.0', '2.0']}, {'a': ['1.0', '3.0']})
    ok &= (rc == 1)
    # drill 6: missing baseline -> rc2 via subprocess path
    import subprocess
    r = subprocess.run([sys.executable, os.path.abspath(__file__),
                        '--state', '/tmp/psa-nonexistent-%d.json' % os.getpid()],
                       capture_output=True, text=True)
    ok &= (r.returncode == 2 and 'MISSING baseline' in r.stdout)
    print('package-surface-audit: selftest %s (6 drills)'
          % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))