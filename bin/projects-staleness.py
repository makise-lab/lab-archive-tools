#!/usr/bin/env python3
"""projects-staleness.py — semantic staleness gate for active_projects.

Origin: active-projects-hygiene step 1 (2026-12-22 10:47 CET tick) found
10 of 17 'active' entries carried CLOSED stamps. state-lint.py gates the
STRUCTURE of state.json; this gate gates its SEMANTICS: a project that
claims to be active but shows no progress signal within the window is
either abandoned or mislabeled.

Progress signal = the project name appears verbatim in a lab-notebook.md
line whose leading stamp falls inside the window (default 48h).
Rationale (notebook=truth lesson, 2026-12-22 07:02): state.json is a
cache; the notebook is the append-only truth of what a tick actually did.

Exemptions:
  - USER-WAITING: goal or next_step contains 'await user' (case-fold) -
    the lane is blocked on a decision, not on us. Reported as exempt,
    never as stale.
  - DORMANT: next_step or progress contains 'dormant' or 'CLOSED' or
    'no further watch obligation' (case-fold) - the project's own text
    declares it closed/parked; a 48h silence window is the expected
    state, not abandonment. Added 2026-12-24 (state-surface-contract-
    repair): 5 registry-watch projects carried 'project dormant unless
    new falsification window' next_steps and were flagged STALE purely
    because the exemption vocabulary lacked the closure class.
  - Entries whose name appears in any in-window notebook line.

Checks (read-only):
  1. state.json parses + active_projects is a list (delegates classes to
     state-lint; here a read failure degrades to a WARN line, rc 0)
  2. each non-exempt entry with no in-window notebook mention -> STALE
     finding (last mention date printed if any older mention exists)

Exit: 0 = OK (all fresh or exempt), 3 = findings.
Usage: projects-staleness.py [--state PATH] [--notebook PATH] [--hours N]
       projects-staleness.py --selftest
"""
import argparse
import json
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json'
NOTEBOOK = HOME / 'lab-notebook.md'
DEFAULT_HOURS = 48
# leading stamp of a notebook line: '2026-12-22 10:47 CET' or
# '## 2026-12-22 ~10:30 CET'. Only scan the first 40 chars so content
# dates ('due 12-23') never count as line stamps.
STAMP_RE = re.compile(r'(\d{4}-\d{2}-\d{2})\s*[~]?\s*(\d{2}:\d{2})?')
# Exemption vocabulary (extended 2026-12-24, state-surface-contract-repair;
# inflection extended 2026-12-25, alarm-ledger first-true-positive):
#   'await user' / 'awaiting user' / 'awaits user' - lane blocked on a
#   user decision (original class; inflections added 12-25 after the
#   subsea-cable-representation 'awaiting user' next_step was flagged
#   STALE purely on verb inflection - false alarm, not abandonment).
#   'dormant' / 'closed' / 'no further watch obligation' - the project's
#   own text declares closure; silence is expected, not abandonment.
EXEMPT_RE = re.compile(
    r'await(?:s|ing)? user|dormant|closed|no further watch obligation',
    re.IGNORECASE)


def now_stockholm():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo('Europe/Stockholm')).replace(tzinfo=None)
    except Exception:
        # December fallback: fixed CET offset (documented limitation).
        return datetime.now(timezone(timedelta(hours=1))).replace(tzinfo=None)


def line_stamp(line):
    """Return naive datetime for a notebook line's leading stamp, or None."""
    m = STAMP_RE.search(line[:40])
    if not m:
        return None
    try:
        if m.group(2):
            return datetime.strptime(m.group(1) + ' ' + m.group(2),
                                     '%Y-%m-%d %H:%M')
        return datetime.strptime(m.group(1), '%Y-%m-%d')
    except ValueError:
        return None


def scan_notebook(path, cutoff):
    """Return {name_hint: latest_stamp} for in-window lines (any line)."""
    latest = None
    try:
        lines = path.read_text(encoding='utf-8').splitlines()
    except OSError:
        return None  # read failure: caller degrades to WARN
    for ln in lines:
        ts = line_stamp(ln)
        if ts and cutoff <= ts:
            if latest is None or ts > latest:
                latest = ts
    return latest


def last_mention(notebook_lines, name, cutoff):
    """Latest in-window stamp mentioning name; else latest older mention."""
    latest_in = None
    latest_any = None
    for ln in notebook_lines:
        if name not in ln:
            continue
        ts = line_stamp(ln)
        if ts is None:
            continue
        if latest_any is None or ts > latest_any:
            latest_any = ts
        if ts >= cutoff and (latest_in is None or ts > latest_in):
            latest_in = ts
    return latest_in, latest_any


def parse_seeded(s):
    """Parse a seeded_at ISO timestamp to naive Stockholm-comparable datetime.

    Added 2026-12-24 (handoff-reconstruction-test step 2): fixes the Q9
    chicken-and-egg class - a project seeded via state-write.py add-project
    is flagged STALE in the SAME tick, before its notebook line can land.
    state-write now stamps seeded_at; a seeded_at inside the window counts
    as a fresh progress signal (the seed IS the progress event).
    """
    if not isinstance(s, str) or not s:
        return None
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is not None:
        # normalize to Stockholm wall time (state-write stamps tz-aware)
        dt = dt.astimezone(_tzinfo_local()).replace(tzinfo=None)
    return dt


def _tzinfo_local():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo('Europe/Stockholm')
    except Exception:
        from datetime import timezone, timedelta
        return timezone(timedelta(hours=1))


def check(state_path, notebook_path, hours):
    findings = []
    try:
        d = json.loads(Path(state_path).read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as e:
        print('projects-staleness: WARN state unreadable (%s) - see state-lint'
              % type(e).__name__)
        return 0
    projects = d.get('active_projects')
    if not isinstance(projects, list):
        print('projects-staleness: WARN active_projects not a list')
        return 0
    cutoff = now_stockholm() - timedelta(hours=hours)
    try:
        nb_lines = Path(notebook_path).read_text(encoding='utf-8').splitlines()
    except OSError as e:
        print('projects-staleness: WARN notebook unreadable (%s)'
              % type(e).__name__)
        return 0
    n_exempt = n_fresh = n_seeded = 0
    for p in projects:
        if not isinstance(p, dict):
            continue
        name = p.get('name') or '?'
        blob = '%s %s %s' % (p.get('goal', ''), p.get('next_step', ''),
                             p.get('progress', '') or '')
        if EXEMPT_RE.search(blob):
            n_exempt += 1
            continue
        latest_in, latest_any = last_mention(nb_lines, name, cutoff)
        if latest_in:
            n_fresh += 1
            continue
        # seeded_at grace (Q9 fix, handoff-reconstruction-test step 2):
        # a project seeded via state-write.py add-project carries seeded_at;
        # the seed itself is a progress event, so a seeded_at inside the
        # window suppresses the same-tick false STALE.
        sa = parse_seeded(p.get('seeded_at'))
        if sa and sa >= cutoff:
            n_seeded += 1
            continue
        ref = latest_any.strftime('%Y-%m-%d %H:%M') if latest_any else 'NONE'
        findings.append('STALE %s last-mention %s (>%dh)' % (name, ref, hours))
    print('projects-staleness: %d active, %d fresh, %d seeded-fresh, '
          '%d user-waiting exempt, %d stale (window %dh)'
          % (len(projects), n_fresh, n_seeded, n_exempt, len(findings), hours))
    for f in findings:
        print('projects-staleness: %s' % f)
    return 3 if findings else 0


def selftest():
    ok = True
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        sp = tdp / 'state.json'
        np_ = tdp / 'notebook.md'
        now = now_stockholm()
        fresh = (now - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M')
        stale = (now - timedelta(hours=72)).strftime('%Y-%m-%d %H:%M')

        # branch 1: all user-waiting -> rc0
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'alpha', 'goal': 'g', 'next_step': 'Await user decision'}]}))
        np_.write_text('# none\n')
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        ok &= (rc == 0 and 'exempt' in buf.getvalue())
        print('selftest branch1 user-waiting-exempt: %s' % ('PASS' if rc == 0 else 'FAIL rc=%d' % rc))

        # branch 2: fresh mention -> rc0
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'beta-proj', 'goal': 'g', 'next_step': 'advance'}]}))
        np_.write_text('%s CET | tick | menu-e | beta-proj step shipped | x\n' % fresh)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        ok &= (rc == 0)
        print('selftest branch2 fresh: %s' % ('PASS' if rc == 0 else 'FAIL rc=%d' % rc))

        # branch 3: stale mention -> rc3 STALE with date
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'gamma-proj', 'goal': 'g', 'next_step': 'advance'}]}))
        np_.write_text('%s CET | tick | menu-e | gamma-proj old work | x\n' % stale)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        good = (rc == 3 and 'STALE gamma-proj last-mention %s' % stale[:10] in buf.getvalue())
        ok &= good
        print('selftest branch3 stale-with-date: %s' % ('PASS' if good else 'FAIL rc=%d out=%s' % (rc, buf.getvalue().strip())))

        # branch 4: no mention at all -> rc3 NONE
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'delta-proj', 'goal': 'g', 'next_step': 'advance'}]}))
        np_.write_text('%s CET | tick | menu-e | unrelated lane | x\n' % fresh)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        good = (rc == 3 and 'last-mention NONE' in buf.getvalue())
        ok &= good
        print('selftest branch4 never-mentioned: %s' % ('PASS' if good else 'FAIL rc=%d' % rc))

        # branch 5: unreadable state -> WARN rc0 (state-lint owns that class)
        sp.write_text('{truncated')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        good = (rc == 0 and 'WARN' in buf.getvalue())
        ok &= good
        print('selftest branch5 state-unreadable-degrades: %s' % ('PASS' if good else 'FAIL rc=%d' % rc))

        # branch 6: seeded_at inside window, zero mentions -> rc0 seeded-fresh
        # (Q9 fix: same-tick seed must not read as abandonment)
        seeded_now = now_stockholm().isoformat(timespec='seconds')
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'epsilon-proj', 'goal': 'g', 'next_step': 'advance',
             'seeded_at': seeded_now}]}))
        np_.write_text('%s CET | tick | menu-e | unrelated lane | x\n' % fresh)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        good = (rc == 0 and 'seeded-fresh' in buf.getvalue())
        ok &= good
        print('selftest branch6 seeded-fresh: %s' % ('PASS' if good else 'FAIL rc=%d out=%s' % (rc, buf.getvalue().strip())))

        # branch 7: seeded_at OLD (outside window), zero mentions -> STALE
        # (the grace must not become a permanent exemption)
        seeded_old = (now_stockholm() - timedelta(hours=72)).isoformat(timespec='seconds')
        sp.write_text(json.dumps({'active_projects': [
            {'name': 'zeta-proj', 'goal': 'g', 'next_step': 'advance',
             'seeded_at': seeded_old}]}))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = check(sp, np_, 48)
        good = (rc == 3 and 'STALE zeta-proj' in buf.getvalue())
        ok &= good
        print('selftest branch7 seeded-at-expired-stale: %s' % ('PASS' if good else 'FAIL rc=%d out=%s' % (rc, buf.getvalue().strip())))

    print('selftest: %s' % ('ALL PASS' if ok else 'FAILURES'))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--state', default=str(STATE))
    ap.add_argument('--notebook', default=str(NOTEBOOK))
    ap.add_argument('--hours', type=int, default=DEFAULT_HOURS)
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    sys.exit(check(a.state, a.notebook, a.hours))


if __name__ == '__main__':
    main()