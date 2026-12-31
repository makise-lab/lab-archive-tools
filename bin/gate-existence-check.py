#!/usr/bin/env python3
"""gate-existence-check.py — verify every build-wired guard label is present
in a recent lab-archive build log (gate-coverage-map step 2, 2026-12-24).

The gate-coverage-map memo (proposals/gate-coverage-map-2026-12-24.md) maps
20 observed failure classes to the instruments that guard them. Most of those
instruments print a labeled line at build time. This tool checks that the
labels still appear: a guard that silently stops running (crash swallowed by
the non-fatal try/except pattern, import error, refactor casualty) shows up
here within the hour instead of decaying unnoticed — the same failure mode
the 12:17 state-surface-contract-repair found in three gates at once.

Default log source: the most recent completed lab-archive-build.service run
from journald. --log FILE checks an arbitrary log file instead (used for the
synthetic missing-label test and for offline verification).

Exit codes: 0 all expected labels present; 1 one or more missing; 2 no log.
"""
import re
import subprocess
import sys

# label -> (coverage-map class number, short description)
EXPECTED = {
    'validate':              (1,  'schema drift (validate-dataset)'),
    'lint-gate':             (1,  'schema-lint delta alarm'),
    'vocab-drift':           (2,  'actor/sector vocab drift delta alarm'),
    'dedup-probe':           (4,  'duplicate re-coverage advisory'),
    'digest-format-gate':    (5,  'digest format drift'),
    'citation-format':       (5,  'citation format drift'),
    'contract-extract':      (6,  'prompt-contract extraction'),
    'contract-matrix-gate':  (6,  'contract matrix pinned cells'),
    'notebook-lint':         (7,  'notebook writer/detector classes'),
    'state-lint':            (9,  'state.json shape gates'),
    'brief-numbers-check':   (10, 'brief corpus-number staleness'),
    'decisions-drift':       (11, 'decisions-page coverage drift'),
    'backlog-audit':         (12, 'backlog stamp hygiene'),
    'projects-staleness':    (13, 'project staleness'),
    'mirror-freshness':      (14, 'mirror repo staleness'),
    'site-link-check':       (15, 'site internal link/asset rot'),
    'integrity':             (17, 'dataset hash-log integrity'),
    'sync':                  (17, 'site-copy divergence'),
    'kev-cadence':           (18, 'KEV catalog staleness'),
    'cron-ref-check':        (19, 'cron prompt path references'),
    'citation-index':        (20, 'citation orphans (informational)'),
    'gate-canary':           (21, 'gate efficacy (canary drills)'),
    'destructive-surface-check': (22, 'destructive-command proxy (persistent-path roster floors)'),
    'package-surface-audit': (23, 'install-surface guard (stdlib-only hard limit, importlib.metadata vs baseline)'),
}

RE_LABEL = re.compile(r'^([a-z][a-z0-9-]*)(?:: |$)')


def read_journal_last_run():
    """Return the text of the most recent build run from journald, or None.

    A build run is one invocation of lab-archive-build.service; we take the
    last 400 journal lines and keep everything after the last 'archive built:'
    anchor-free heuristic: simply scan all lines - labels only ever appear in
    build output, so cross-run contamination is benign (a label present in
    ANY recent run counts as present; the alarm is for labels that vanished
    entirely, not per-run flakiness).
    """
    try:
        r = subprocess.run(
            ['journalctl', '-u', 'lab-archive-build.service',
             '-n', '400', '--no-pager', '-o', 'cat'],
            capture_output=True, text=True, timeout=20)
        if r.returncode != 0:
            return None
        return r.stdout
    except Exception:
        return None


def main():
    log_text = None
    src = 'journald last 400 lines'
    args = sys.argv[1:]
    if args and args[0] == '--log':
        if len(args) < 2:
            print('gate-existence-check: usage --log FILE')
            return 2
        try:
            with open(args[1], encoding='utf-8', errors='replace') as f:
                log_text = f.read()
            src = args[1]
        except OSError as e:
            print('gate-existence-check: cannot read %s: %s' % (args[1], e))
            return 2
    else:
        log_text = read_journal_last_run()

    if not log_text or not log_text.strip():
        print('gate-existence-check: no build log available (?)')
        return 2

    present = set()
    for line in log_text.splitlines():
        m = RE_LABEL.match(line)
        if m:
            present.add(m.group(1))

    missing = sorted(k for k in EXPECTED if k not in present)
    if missing:
        print('gate-existence-check: MISSING %d/%d labels in %s:'
              % (len(missing), len(EXPECTED), src))
        for k in missing:
            cls, desc = EXPECTED[k]
            print('  %s (class %d: %s)' % (k, cls, desc))
        return 1
    print('gate-existence-check: ok %d/%d build-wired labels present (%s)'
          % (len(EXPECTED), len(EXPECTED), src))
    return 0


if __name__ == '__main__':
    sys.exit(main())