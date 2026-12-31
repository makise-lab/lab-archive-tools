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
    results.append(drill_selftest('destructive-surface-check',
                                  'destructive-surface-check.py',
                                  ['--selftest']))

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

    # notebook-lint drill runs ISOLATED (--state-dir tmp). Before the
    # canary-state-isolation fix (2026-12-24 16:1x CET) this drill wrote
    # the SHARED live baseline with fixture counts on every canary run
    # (verdict 'improved' vs live baseline), turning the hourly build's
    # notebook-lint gate ROSE from the 16:00 CET build onward. The
    # canary docstring's "read-only against live data" claim now holds.
    with tempfile.TemporaryDirectory() as _nltd:
        with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False) as f:
            f.write('2026-12-24 15:00 CET | tick | menu-e | extra | pipe '
                    '| six\n')
            _nlpath = f.name
        try:
            rc, out, err = run([os.path.join(BIN, 'notebook-lint.py'),
                                '--notebook', _nlpath,
                                '--state-dir', _nltd, '--json'])
            try:
                n = json.loads(out).get('counts', {}).get('extra-pipe', 0)
            except Exception:
                n = -1
            results.append(('notebook-lint', 'detect:extra-pipe>0',
                            n >= 1, 'count=%s' % n))
        finally:
            os.unlink(_nlpath)

    results.append(drill_rc(
        'digest-format-gate', 'digest-format-gate.py',
        'garbage not a digest\n', '.txt', ['--file']))

    results.append(drill_rc(
        'gate-existence-check', 'gate-existence-check.py',
        'validate: ok\nlint-gate: ok\n', '.log', ['--log']))

    # --- step 3 drills (2026-12-24 15:2x tick): former NO-HOOK class ---
    # Hooks added to the tools themselves (additive --flag overrides,
    # defaults unchanged, live-default rc0 re-verified before wiring):
    #   cron-ref-check --jobs PATH | backlog-audit --state PATH
    #   deploy-sync --canonical PATH --deployed PATH
    # Pre-existing argv hooks discovered targetable this tick:
    #   vocab-drift POSITIONAL_PATH | site-link-check POSITIONAL_SITE_DIR

    results.append(drill_rc(
        'cron-ref-check', 'cron-ref-check.py',
        '{"jobs":[{"id":"tick-1234567890abcdef",'
        ' "prompt":"run /home/makise/lab-archive/bin/no-such-tool.py"}]}\n',
        '.json', ['--jobs']))

    results.append(drill_rc(
        'backlog-audit', 'backlog-audit.py',
        '{"idea_backlog":["an idea with no status stamp at all"]}\n',
        '.json', ['--state']))

    # deploy-sync needs a diverged PAIR -> custom two-path drill
    with tempfile.NamedTemporaryFile('w', suffix='.jsonl',
                                     delete=False) as f1:
        f1.write('{"date":"2026-12-24","title":"A"}\n')
        cpath = f1.name
    with tempfile.NamedTemporaryFile('w', suffix='.jsonl',
                                     delete=False) as f2:
        f2.write('{"date":"2026-12-24","title":"B"}\n')
        dpath = f2.name
    try:
        rc, out, err = run([os.path.join(BIN, 'deploy-sync.py'),
                            '--canonical', cpath, '--deployed', dpath])
        results.append(('deploy-sync', 'rc-nonzero', rc != 0,
                        'rc=%d' % rc))
    finally:
        os.unlink(cpath)
        os.unlink(dpath)

    results.append(drill_rc(
        'vocab-drift', 'vocab-drift.py',
        '{"date":"2026-12-24","title":"t1","actors":["Akira"],'
        '"sector":["finance"]}\n'
        '{"date":"2026-12-24","title":"t2","actors":["Akira crew"],'
        '"sector":["finance"]}\n',
        '.jsonl'))

    # site-link-check needs a DIRECTORY fixture -> custom drill
    import shutil
    sitedir = tempfile.mkdtemp()
    try:
        with open(os.path.join(sitedir, 'index.html'), 'w') as f:
            f.write('<html><body><a href="missing-page.html">x</a>'
                    '</body></html>\n')
        rc, out, err = run([os.path.join(BIN, 'site-link-check.py'),
                            sitedir])
        results.append(('site-link-check', 'rc-nonzero', rc != 0,
                        'rc=%d' % rc))
    finally:
        shutil.rmtree(sitedir, ignore_errors=True)

    # --- report ---
    fails = 0
    for label, expect, ok, detail in results:
        print('%-22s %-22s %s  (%s)' % (label, expect,
                                        'CANARY-OK' if ok else 'CANARY-FAIL',
                                        detail))
        if not ok:
            fails += 1

    nohook = ['validate-dataset', 'schema-lint',
              'citation-index', 'mirror-freshness', 'kev-cadence',
              'decisions-drift', 'brief-numbers-check', 'dedup-probe',
              'integrity (dataset-integrity)', 'citation-format']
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