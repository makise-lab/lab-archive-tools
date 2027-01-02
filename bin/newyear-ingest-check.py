#!/usr/bin/env python3
"""newyear-ingest-check.py — mechanical confirmation of the 2026->2027
year-boundary corpus ingest (newyear-ingest-watch project, step-2).

Pre-staged 2027-01-02 06:5x CET so the post-07:30-digest tick executes
step-2 as ONE command instead of manual inspection.

What it checks (all read-only):
  1. corpus: total records, latest date, count of records with date >= 2027-01-01
  2. build-history: latest n_incidents vs baseline 209 (growth signal)
  3. growth-day-trigger: delegated to bin/growth-day-trigger.py --json
     (rc0=TRIGGERED, rc1=NOT-YET, rc2=error)

Exit codes:
  0 = VERIFIED  — at least one 2027-dated record present (ingest confirmed)
  1 = NOT-YET   — no 2027 records yet; prints state. If current Stockholm
                  time >= 08:00 and digest already ran, prints
                  ADJUDICATE: digest ran but corpus flat -> digest-silent
                  vs feed-empty question (newyear-ingest-watch step-2 branch).
  2 = error     — missing/unparseable corpus or history file

Usage: python3 newyear-ingest-check.py [--corpus PATH] [--json]
"""
import argparse
import datetime as _dt
import json
import os
import subprocess
import sys

CORPUS_DEFAULT = os.path.expanduser('~/lab-archive/site/data/incidents.jsonl')
HIST_DEFAULT = os.path.expanduser('~/lab-archive/state/build-history.jsonl')
TRIGGER_BIN = os.path.expanduser('~/lab-archive/bin/growth-day-trigger.py')
BASELINE_DEFAULT = 209
YEAR_FLOOR = '2027-01-01'
CEST = _dt.timedelta(hours=1)  # January: Europe/Stockholm == UTC+1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', default=CORPUS_DEFAULT)
    ap.add_argument('--build-history', default=HIST_DEFAULT)
    ap.add_argument('--baseline-recs', type=int, default=BASELINE_DEFAULT)
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    out = {'ts_stockholm': None, 'corpus': {}, 'history': {},
           'trigger': {}, 'verdict': None, 'notes': []}

    now_sth = (_dt.datetime.now(_dt.timezone.utc) + CEST).strftime('%Y-%m-%d %H:%M')
    out['ts_stockholm'] = now_sth

    # 1. corpus
    try:
        total = 0
        latest = ''
        n2027 = 0
        with open(a.corpus) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                total += 1
                try:
                    d = json.loads(line).get('date', '')
                except Exception:
                    continue
                if d > latest:
                    latest = d
                if d >= YEAR_FLOOR:
                    n2027 += 1
        out['corpus'] = {'total': total, 'latest_date': latest,
                         'n_2027': n2027}
    except OSError as e:
        out['notes'].append('corpus read error: %s' % e)
        print(json.dumps(out, indent=1) if a.json else 'ERROR: %s' % e)
        return 2

    # 2. build-history latest n_incidents
    try:
        last = None
        with open(a.build_history) as f:
            for line in f:
                line = line.strip()
                if line:
                    last = json.loads(line)
        out['history'] = {'latest_ts': (last or {}).get('ts'),
                          'latest_n': (last or {}).get('n_incidents'),
                          'baseline': a.baseline_recs,
                          'grew': ((last or {}).get('n_incidents') or 0) > a.baseline_recs}
    except (OSError, ValueError) as e:
        out['notes'].append('build-history read error: %s' % e)

    # 3. growth-day-trigger delegation
    try:
        p = subprocess.run([sys.executable, TRIGGER_BIN, '--json',
                            '--baseline-recs', str(a.baseline_recs)],
                           capture_output=True, text=True, timeout=60)
        try:
            out['trigger'] = json.loads(p.stdout)
        except ValueError:
            out['trigger'] = {'raw': p.stdout.strip()[:200]}
        out['trigger']['rc'] = p.returncode
    except (OSError, subprocess.TimeoutExpired) as e:
        out['notes'].append('trigger error: %s' % e)

    # verdict
    if out['corpus'].get('n_2027', 0) >= 1:
        out['verdict'] = 'VERIFIED'
        rc = 0
    else:
        rc = 1
        out['verdict'] = 'NOT-YET'
        hour = int(now_sth[11:13])
        if hour >= 8:
            out['notes'].append(
                'ADJUDICATE: past 08:00, digest window open, corpus still '
                'flat -> digest-silent vs feed-empty (newyear-ingest-watch step-2 branch)')
        else:
            out['notes'].append('pre-digest: expected flat; re-run after 07:30 digest')

    if a.json:
        print(json.dumps(out, indent=1))
    else:
        c, h, t = out['corpus'], out['history'], out['trigger']
        print('newyear-ingest-check %s (Stockholm %s)' % (out['verdict'], now_sth))
        print('  corpus : total=%s latest=%s n_2027=%s' %
              (c.get('total'), c.get('latest_date'), c.get('n_2027')))
        print('  history: latest n=%s (baseline %s) grew=%s ts=%s' %
              (h.get('latest_n'), h.get('baseline'), h.get('grew'), h.get('latest_ts')))
        print('  trigger: rc=%s %s' % (t.get('rc'), t.get('raw') or json.dumps(t)[:120]))
        for n in out['notes']:
            print('  note   : %s' % n)
    return rc


if __name__ == '__main__':
    sys.exit(main())