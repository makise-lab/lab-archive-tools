#!/usr/bin/env python3
"""cron-failure-tax.py — classify the cron failure corpus and detect infra bursts.

Motivation: on 2026-12-20 a 12.5h LLM-host outage produced 55 opaque
'RuntimeError: Connection error.' failures across 5 jobs; on 2026-12-17 a
D-Bus session loss produced 2 more. Both events cost ~30 min to diagnose
because the scheduler records per-job failures with no cross-job context.
This tool reads ~/.hermes/cron/executions.db (READ-ONLY) and answers:
  1. What failure classes exist, and what fraction is unexplained (OTHER)?
  2. Which failures are correlated bursts (= infra event, not job bug)?
  3. Which cron_incidents rows are still open?

Classification (error-text based, from the 2026-12-21 corpus profile):
  DISPATCH   - failure before the LLM call (systemd scope / D-Bus session)
  LLM-RUNTIME- failure during the run against the model endpoint
               ('RuntimeError: Connection error.' = the 12-20 outage signature)
  OTHER      - anything else; these are the job-bug candidates and print as WARN

Burst rule: >=3 failed runs of the SAME class touching >=2 distinct jobs
within a 60-minute window => INFRA-BURST (one event, not N bugs).
Isolated runs => JOB-BUG-CANDIDATE (investigate the job, not the host).

Exit 0 = clean run (OTHER may still be reported). Exit 2 = unparseable db.
Informational: intended as a build-log line or on-demand diagnosis.

Usage: python3 cron-failure-tax.py [--json] [--db PATH]
"""
import json
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

DB = '/home/makise/.hermes/cron/executions.db'

JOB_NAMES = {
    '1e13f4a17a38': 'autonomy-tick',
    'fa71030ccd21': 'deep-slot-1630',
    'f4e3df0aaee7': 'daily-digest-0730',
    '63065c9a23eb': 'kev-watch-0900',
    '8ff75a6932e6': 'threat-feed-1230',
    'd6f6aee8eda0': 'daily-recap-0700',
    '54eea3a3f9cd': 'weekly-recap-fri',
}

DISPATCH_PATTERNS = ('dbus', 'd-bus', 'systemd scope', 'could not be created',
                     'restart-safe')
LLM_PATTERNS = ('connection error', 'connection refused', 'connection reset',
                'timeout', 'timed out', '502', '503', 'overloaded')


def classify(err):
    if not err:
        return 'NO-ERROR-TEXT'
    e = err.lower()
    if any(p in e for p in DISPATCH_PATTERNS):
        return 'DISPATCH'
    if any(p in e for p in LLM_PATTERNS):
        return 'LLM-RUNTIME'
    return 'OTHER'


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s))
    except ValueError:
        return None


def main():
    as_json = '--json' in sys.argv
    db_path = DB
    if '--db' in sys.argv:
        db_path = sys.argv[sys.argv.index('--db') + 1]
    try:
        con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
        con.row_factory = sqlite3.Row
        fails = list(con.execute(
            "SELECT job_id, scheduled_instant, started_at, finished_at, error "
            "FROM executions WHERE status='failed' ORDER BY scheduled_instant"))
        incidents = list(con.execute(
            "SELECT id, job_id, failure_type, state, first_seen_at, last_seen_at, "
            "error FROM cron_incidents ORDER BY first_seen_at"))
    except Exception as e:  # pragma: no cover
        print(f"cron-failure-tax: cannot read {DB}: {e}", file=sys.stderr)
        return 2

    total = len(fails)
    by_class = defaultdict(list)
    for r in fails:
        by_class[classify(r['error'])].append(dict(r))

    # Burst detection: per class, group into windows where consecutive runs
    # are <=60 min apart AND the window spans >=2 distinct jobs.
    events = []
    for cls, rows in by_class.items():
        cur = []
        for r in rows:
            t = parse_ts(r['scheduled_instant'])
            if t is None:
                continue
            if cur and (t - cur[-1][0]) <= timedelta(minutes=60):
                cur.append((t, r))
            else:
                if cur:
                    events.append((cls, cur))
                cur = [(t, r)]
        if cur:
            events.append((cls, cur))

    burst_events, isolated = [], []
    for cls, run in events:
        jobs = {r['job_id'] for _, r in run}
        if len(run) >= 3 and len(jobs) >= 2:
            burst_events.append((cls, run, jobs))
        else:
            isolated.extend((cls, t, r) for t, r in run)

    open_incidents = [i for i in incidents if i['state'] not in ('resolved', 'closed')]

    n_other = len(by_class.get('OTHER', [])) + len(by_class.get('NO-ERROR-TEXT', []))

    if as_json:
        out = {
            'total_failed': total,
            'by_class': {k: len(v) for k, v in by_class.items()},
            'burst_events': [{
                'class': cls,
                'first': run[0][0].isoformat(),
                'last': run[-1][0].isoformat(),
                'n_runs': len(run),
                'jobs': sorted(JOB_NAMES.get(j, j) for j in jobs),
            } for cls, run, jobs in burst_events],
            'isolated': [{
                'class': cls, 'when': t.isoformat(),
                'job': JOB_NAMES.get(r['job_id'], r['job_id']),
                'error': (r['error'] or '')[:120],
            } for cls, t, r in isolated],
            'open_incidents': [dict(i) for i in open_incidents],
            'unexplained': n_other,
        }
        print(json.dumps(out, indent=1))
        return 0

    print(f"cron-failure-tax: {total} failed executions total")
    for cls in sorted(by_class):
        print(f"  class {cls}: {len(by_class[cls])}")
    for cls, run, jobs in burst_events:
        jn = sorted(JOB_NAMES.get(j, j) for j in jobs)
        print(f"  INFRA-BURST {cls}: {run[0][0]:%Y-%m-%d %H:%M} -> "
              f"{run[-1][0]:%Y-%m-%d %H:%M} UTC, {len(run)} runs, "
              f"{len(jobs)} jobs ({', '.join(jn)})")
    if isolated:
        print(f"  ISOLATED (not part of a multi-job burst): {len(isolated)}")
        for cls, t, r in isolated:
            tag = ('dispatch-infra (see 12-17 rename-fix event)' if cls == 'DISPATCH'
                   else 'JOB-BUG-CANDIDATE')
            print(f"    {t:%Y-%m-%d %H:%M} {JOB_NAMES.get(r['job_id'], r['job_id'])} "
                  f"[{cls}] {tag} :: {(r['error'] or '')[:80]}")
    else:
        print("  ISOLATED: none - every failure is explained by a burst event")
    if open_incidents:
        print(f"  open cron_incidents: {len(open_incidents)}")
        for i in open_incidents:
            print(f"    {i['id']} job={JOB_NAMES.get(i['job_id'], i['job_id'])} "
                  f"state={i['state']} type={i['failure_type']} "
                  f"first={str(i['first_seen_at'])[:16]} err={(i['error'] or '')[:60]}")
    else:
        print("  open cron_incidents: none")
    if n_other:
        print(f"  WARN: {n_other} unexplained failure(s) - job-bug candidates")
    else:
        print("  unexplained: 0 - corpus fully explained")
    return 0


if __name__ == '__main__':
    sys.exit(main())