#!/usr/bin/env python3
"""corpus-gate.py — L4 digest-delay gate for falsification execution.

Motivation (2026-12-22 quintuple-readiness-audit, runbook lines 123-135):
the tick-prompt deferral rule is WALL-CLOCK-scoped (defer before 08:00 CET,
execute at/after), not CORPUS-scoped. If the 07:30 digest slips past 08:00,
an at/after tick would judge against a pre-digest corpus - a vacuous pass
plus a burned status flip. This tool is the corpus gate the runbook names:
before judging ANY due registry entry on target day T, confirm the corpus
actually reflects T's ingestion.

Gate logic (runbook falsification-runbook-12-23-2026-12-22.md, mitigation):
  GATE-OPEN   when EITHER
    (a) incidents.jsonl mtime > baseline (corpus grew since snapshot), OR
    (b) digest job f4e3df0aaee7 last completed run falls on target date T
        (Stockholm date; a quiet digest is still evidence - no appends means
        the baseline holds, which is a meaningful pass condition).
  GATE-CLOSED otherwise -> defer with rationale, re-check next tick.

Baseline (2026-12-22 ~12:55 CET snapshot): incidents.jsonl mtime
2026-12-22T06:32:32Z, 94 records. Override with --baseline after a
re-snapshot.

Stdlib only; read-only. Exit codes: 0 = GATE-OPEN, 1 = GATE-CLOSED,
2 = error (missing corpus/db, unparseable baseline).

Usage: python3 corpus-gate.py [--target-date YYYY-MM-DD] [--baseline ISO_Z]
                              [--corpus PATH] [--db PATH] [--json]
"""
import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone, timedelta

CORPUS_DEFAULT = os.path.expanduser('~/.hermes/cache/threat-dataset/incidents.jsonl')
DB_DEFAULT = os.path.expanduser('~/.hermes/cron/executions.db')
DIGEST_JOB = 'f4e3df0aaee7'
BASELINE_DEFAULT = '2026-12-22T06:32:32Z'  # runbook 12-22 ~12:55 CET snapshot
CEST = timedelta(hours=1)  # December: Europe/Stockholm == UTC+1 (no DST in Dec)


def parse_z(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)


def stockholm_date(dt_utc):
    return (dt_utc + CEST).date().isoformat()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--target-date', default=None,
                    help='YYYY-MM-DD the judgment is for (default: today, Stockholm)')
    ap.add_argument('--baseline', default=BASELINE_DEFAULT,
                    help='corpus mtime baseline, ISO Z (default: 12-22 snapshot)')
    ap.add_argument('--baseline-recs', type=int, default=94,
                    help='record count at the baseline snapshot (default: 94, '
                         'runbook 12-22 ~12:55 CET); pass after any re-snapshot')
    ap.add_argument('--corpus', default=CORPUS_DEFAULT)
    ap.add_argument('--db', default=DB_DEFAULT)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    now_utc = datetime.now(timezone.utc)
    target = a.target_date or stockholm_date(now_utc)
    try:
        baseline = parse_z(a.baseline)
    except ValueError:
        print('ERROR: unparseable baseline %r' % a.baseline, file=sys.stderr)
        sys.exit(2)

    out = {'target_date': target, 'baseline': a.baseline,
           'now_utc': now_utc.strftime('%Y-%m-%dT%H:%M:%SZ')}

    # (a) corpus growth vs baseline
    if not os.path.exists(a.corpus):
        print('ERROR: corpus missing at %s' % a.corpus, file=sys.stderr)
        sys.exit(2)
    st = os.stat(a.corpus)
    mtime = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc)
    recs = sum(1 for _ in open(a.corpus, encoding='utf-8'))
    # baseline is recorded at second precision; truncate mtime micros to match,
    # else 06:32:32.428 > 06:32:32.000 is always True (caught in selftest 1-2)
    mtime_advanced = mtime.replace(microsecond=0) > baseline
    out.update(corpus=a.corpus,
               corpus_mtime=mtime.strftime('%Y-%m-%dT%H:%M:%SZ'),
               corpus_recs=recs,
               mtime_advanced=mtime_advanced)

    # (b) digest ran on target date
    digest_last = None
    digest_ran_on_target = False
    if os.path.exists(a.db):
        try:
            con = sqlite3.connect('file:%s?mode=ro' % a.db, uri=True)
            row = con.execute(
                "SELECT max(started_at) FROM executions "
                "WHERE job_id=? AND status='completed'", (DIGEST_JOB,)).fetchone()
            con.close()
            if row and row[0]:
                digest_last = str(row[0])
                # started_at observed as e.g. 2026-12-22T06:30Z (minute precision)
                dt = datetime.strptime(digest_last[:19], '%Y-%m-%dT%H:%M:%S').replace(tzinfo=timezone.utc)
                digest_ran_on_target = stockholm_date(dt) == target
        except sqlite3.Error as e:
            out['db_error'] = type(e).__name__
    out.update(digest_job=DIGEST_JOB, digest_last_success=digest_last,
               digest_ran_on_target=digest_ran_on_target)

    gate_open = mtime_advanced or digest_ran_on_target
    out['verdict'] = 'GATE-OPEN' if gate_open else 'GATE-CLOSED'
    if gate_open:
        out['reason'] = ('corpus grew since baseline' if mtime_advanced
                         else 'digest completed on target date %s (quiet day: baseline holds)' % target)
    else:
        out['reason'] = ('neither corpus growth nor digest-on-%s; judging now would be '
                         'VACUOUS - defer with rationale, re-check next tick' % target)

    # Vacuity addendum (2026-12-23 holiday-vacuity-audit): branch (b) can open the
    # gate on digest-completion alone; if the digest appended ZERO records the
    # corpus-scoped checks have n=0 samples - "0 findings" is trivially true.
    # Verdict/rc semantics unchanged; the runbook executor reads these fields.
    postpin = recs - a.baseline_recs
    out['baseline_recs'] = a.baseline_recs
    out['postpin_recs'] = postpin
    out['vacuous_risk'] = bool(gate_open and postpin <= 0)
    if out['vacuous_risk']:
        out['reason'] += ('; VACUOUS-RISK: gate opened on digest-completion only, '
                          'zero post-pin samples - apply the runbook VACUOUS-NO-GROWTH '
                          'clause (record outcome, do NOT flip to RESOLVED)')

    if a.json:
        print(json.dumps(out, indent=1))
    else:
        print('corpus-gate target=%s' % target)
        print('  corpus   : %s mtime=%s recs=%d (baseline %s, %d recs)' %
              (out['corpus'], out['corpus_mtime'], recs, a.baseline, a.baseline_recs))
        print('  mtime_advanced: %s' % mtime_advanced)
        print('  digest   : %s last-success=%s ran-on-target=%s' %
              (DIGEST_JOB, digest_last, digest_ran_on_target))
        print('  postpin_recs=%d vacuous_risk=%s' % (postpin, out['vacuous_risk']))
        print('  VERDICT  : %s - %s' % (out['verdict'], out['reason']))
    sys.exit(0 if gate_open else 1)


if __name__ == '__main__':
    main()