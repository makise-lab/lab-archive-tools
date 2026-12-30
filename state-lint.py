#!/usr/bin/env python3
"""state-lint.py — structural integrity gate for the autonomy state file.

Origin: tick-telemetry memo caught a truncated state.json read live
(2026-12-22 04:47 CET). The atomic-write convention (tmp + os.replace,
rolled out 05:16 notebook-lint-gate step 2) enforces the WRITE side;
this gate enforces the READ side — the state file is an interface every
tick consumes, and until now nothing alarmed when it went structurally
bad (interfaces-without-enforcement, one layer deeper: the shared
instrument itself was ungated).

Checks (all read-only):
  1. parses as JSON            -> else TRUNCATED/UNPARSEABLE (the 04:47 class)
  2. required keys present, right types:
       last_tick  str|null
       recent             list[str] | dated dict {'ts','summary'} (2026-12-30 convention)
       open_threads list[dict] w/ str topic+question
       idea_backlog list
       active_projects list[dict] w/ str name+goal+next_step
  3. recent length <= 20 (documented cap; over-cap is drift, not alarm-quiet)

Exit: 0 = OK, 3 = findings (each finding printed as 'state-lint: <class> ...').
Usage: state-lint.py [--state PATH] [--json]
"""
import argparse
import json
import sys
from pathlib import Path

HOME = Path.home()
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json'
MAX_RECENT = 20


def lint(path):
    findings = []
    try:
        raw = path.read_text(encoding='utf-8')
    except OSError as e:
        return ['READ-FAIL %s' % e]
    if not raw.strip():
        return ['EMPTY file (0 bytes)']
    try:
        d = json.loads(raw)
    except json.JSONDecodeError as e:
        return ['UNPARSEABLE %s at char %d (truncated-write class)' % (e.msg, e.pos)]
    if not isinstance(d, dict):
        return ['TOP-LEVEL not an object (%s)' % type(d).__name__]

    if not isinstance(d.get('last_tick'), (str, type(None))):
        findings.append('last_tick wrong type %s' % type(d.get('last_tick')).__name__)
    rec = d.get('recent')
    if not isinstance(rec, list):
        findings.append('recent not a list')
    else:
        if len(rec) > MAX_RECENT:
            findings.append('recent over cap %d>%d' % (len(rec), MAX_RECENT))
        def _ok_recent(x):
            # 2026-12-30 dated-dict convention (notebook-record-completeness
            # decision): str (legacy/informational) OR {'ts': str, 'summary': str}
            if isinstance(x, str):
                return True
            return (isinstance(x, dict) and isinstance(x.get('ts'), str)
                    and isinstance(x.get('summary'), str))
        bad = [i for i, x in enumerate(rec) if not _ok_recent(x)]
        if bad:
            findings.append('recent malformed entries at %s' % bad[:5])
    ot = d.get('open_threads')
    if not isinstance(ot, list):
        findings.append('open_threads not a list')
    else:
        for i, t in enumerate(ot):
            if not isinstance(t, dict) or not isinstance(t.get('topic'), str) \
               or not isinstance(t.get('question'), str):
                findings.append('open_threads[%d] malformed (need str topic+question)' % i)
    ib = d.get('idea_backlog')
    if not isinstance(ib, list):
        findings.append('idea_backlog not a list')
    ap = d.get('active_projects')
    if not isinstance(ap, list):
        findings.append('active_projects not a list')
    else:
        for i, p in enumerate(ap):
            if not isinstance(p, dict):
                findings.append('active_projects[%d] not an object' % i)
                continue
            for k in ('name', 'goal', 'next_step'):
                if not isinstance(p.get(k), str):
                    findings.append('active_projects[%d].%s missing/not-str' % (i, k))

    # BYPASS-SUSPECTED (adoption-bypass instrumentation, 2026-12-25):
    # if a write journal exists next to the state file and state.json's
    # mtime is newer than the last journaled tool write (+5s tolerance),
    # something wrote the state file outside state-write.py. Journal
    # absent => skip (pre-instrumentation baseline, no false alarm).
    try:
        jpath = path.with_name('state-write-journal.jsonl')
        if jpath.exists():
            last_epoch = None
            for line in jpath.read_text(encoding='utf-8').splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(e.get('epoch'), (int, float)):
                    last_epoch = float(e['epoch'])
            if last_epoch is not None:
                sm = path.stat().st_mtime
                if sm > last_epoch + 5.0:
                    findings.append(
                        'BYPASS-SUSPECTED state.json mtime %.0f newer than '
                        'last journaled write %.0f (written outside '
                        'state-write.py?)' % (sm, last_epoch))
    except OSError:
        pass
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--state', default=str(STATE))
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    f = lint(Path(a.state))
    if a.json:
        print(json.dumps({'findings': f, 'rc': 0 if not f else 3}))
    elif f:
        for x in f:
            print('state-lint: %s' % x)
    else:
        try:
            d = json.loads(Path(a.state).read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            d = {}
        print('state-lint: OK (%d recent, %d threads, %d projects)' % (
            len(d.get('recent', [])), len(d.get('open_threads', [])),
            len(d.get('active_projects', []))))
    sys.exit(0 if not f else 3)


if __name__ == '__main__':
    main()