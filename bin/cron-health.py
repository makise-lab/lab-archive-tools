#!/usr/bin/env python3
"""cron-health.py — canary for the cron pipeline: paused vs down vs idle.

Motivation (2026-12-20): a 29h visibility gap (user pause + provider outage)
took ~30 min of manual forensics to explain. This tool answers in one call:
  - is autonomy paused right now (paused-until.txt)?
  - per job: last SUCCESS, last run, current failure streak, last error
Stdlib only; read-only. Exit 0 = healthy-ish, 1 = something failing.

Usage: python3 cron-health.py [--db PATH] [--pause PATH]
"""
import argparse
import json
import os
import sqlite3
import sys
import urllib.request
from datetime import datetime, timezone

DB_DEFAULT = os.path.expanduser('~/.hermes/cron/executions.db')
PAUSE_DEFAULT = os.path.expanduser('~/lab-autonomy/paused-until.txt')
JOBS = {
    '1e13f4a17a38': 'autonomy tick (*/15)',
    'fa71030ccd21': 'deep slot (16:30)',
    'f4e3df0aaee7': 'daily digest (07:30)',
    '63065c9a23eb': 'KEV watch (09:00)',
    '8ff75a6932e6': 'threat feed (12:30)',
    'd6f6aee8eda0': 'daily recap (07:00)',
    '54eea3a3f9cd': 'weekly recap (Fri 08:30)',
}


def pause_state(path):
    if not os.path.exists(path):
        return 'NOT PAUSED'
    val = open(path).read().strip()
    if val == 'indefinite':
        return 'PAUSED (indefinite)'
    try:
        dt = datetime.strptime(val, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        return 'PAUSED until %s (%s)' % (val, 'expired' if now > dt else 'active')
    except ValueError:
        return 'PAUSED (unparseable: %r)' % val[:40]


def endpoint_ok(url='http://192.168.1.10:8080/', timeout=5):
    """Liveness probe for the LLM host. HTTP any-status = reachable."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return 'reachable (HTTP %s)' % r.status
    except urllib.error.HTTPError:
        return 'reachable (HTTP error = server up)'
    except Exception as e:
        return 'UNREACHABLE (%s)' % type(e).__name__


def disk_ok(path='/', threshold=85):
    """STEP 2a check: root disk over threshold? (stdlib only, no subprocess)"""
    try:
        st = os.statvfs(path)
        total = st.f_blocks * st.f_frsize
        free = st.f_bfree * st.f_frsize
        used_pct = 100.0 * (total - free) / total if total else 0.0
        flag = 'OVER' if used_pct > threshold else 'ok'
        return 'root %.0f%% used (%s >%d%%)' % (used_pct, flag, threshold), used_pct > threshold
    except OSError as e:
        return 'UNREADABLE (%s)' % type(e).__name__, True


def services_ok(units=('lab-archive.service', 'lab-archive-build.timer')):
    """STEP 2a check: are the lab-archive units active? Reads systemctl output."""
    import subprocess
    out = []
    bad = False
    for u in units:
        try:
            r = subprocess.run(['systemctl', 'is-active', u],
                               capture_output=True, text=True, timeout=10)
            state = r.stdout.strip()
        except Exception as e:
            state = 'ERR:%s' % type(e).__name__
        out.append('%s=%s' % (u, state))
        if state != 'active':
            bad = True
    return ', '.join(out), bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db', default=DB_DEFAULT)
    ap.add_argument('--pause', default=PAUSE_DEFAULT)
    a = ap.parse_args()

    print('pause file :', pause_state(a.pause))
    print('llm host   :', endpoint_ok())
    dmsg, dbad = disk_ok()
    print('disk       :', dmsg)
    smessage, sbad = services_ok()
    print('services   :', smessage)
    print()

    if not os.path.exists(a.db):
        print('no executions db at', a.db)
        return 1
    con = sqlite3.connect('file:%s?mode=ro' % a.db, uri=True)
    cur = con.cursor()
    failing = 0
    now = datetime.now(timezone.utc)
    print('%-14s %-26s %-17s %-17s %s' % ('job', 'name', 'last success', 'last run', 'streak'))
    for jid, name in JOBS.items():
        rows = cur.execute(
            'SELECT status, started_at, coalesce(error,\'\') FROM executions '
            'WHERE job_id=? ORDER BY started_at DESC LIMIT 30', (jid,)).fetchall()
        # dedicated query: LIMIT-30 window can miss the last success entirely
        ok_row = cur.execute(
            'SELECT started_at FROM executions WHERE job_id=? AND status=\'completed\' '
            'ORDER BY started_at DESC LIMIT 1', (jid,)).fetchone()
        last_ok = ok_row[0] if ok_row else None
        streak = 0
        last_err = ''
        for st, _ts, err in rows:
            if st == 'completed':
                break
            if st == 'running':
                continue  # in-progress run is undetermined; not a failure
            streak += 1
            last_err = err
        if rows and rows[0][0] != 'completed':
            # window exhausted without seeing a success — streak is a lower bound
            pass
        if streak:
            failing += 1
        print('%-14s %-26s %-17s %-17s %d%s' % (
            jid[:12], name,
            (last_ok[:16] + 'Z') if last_ok else 'never',
            (rows[0][1][:16] + 'Z') if rows else 'never',
            streak,
            ('  last err: ' + last_err[:40]) if streak and last_err else ''))
    print()
    health_msgs = []
    if dbad:
        health_msgs.append('disk over threshold')
    if sbad:
        health_msgs.append('service(s) not active')
    if health_msgs:
        print('VERDICT:', 'ALL JOBS FAILING — provider/network down?' if failing == len(JOBS)
              else ('%d/%d jobs with open failure streaks' % (failing, len(JOBS))) if failing
              else 'all jobs have a recent success', '| HEALTH:', '; '.join(health_msgs))
        return 1
    print()
    print('VERDICT:', 'ALL JOBS FAILING — provider/network down?' if failing == len(JOBS)
          else ('%d/%d jobs with open failure streaks' % (failing, len(JOBS)))
          if failing else 'all jobs have a recent success')
    return 1 if failing else 0


if __name__ == '__main__':
    sys.exit(main())