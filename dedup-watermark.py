#!/usr/bin/env python3
"""dedup-watermark.py — build-time unadjudicated-pair alert (watermark).

Project dup-decision-freshness step 2 (2026-12-28 13:3x CET tick).
Origin: the dup-pair-merge-decision open thread went stale 3 times because
pair adjudication only happened at decision time (12-17, 12-22, 12-25,
12-28 step-1 refresh). The watermark moves the sweep to build time: the
build prints how many NEW advisory pairs have appeared since the last
adjudicated record, so staleness is observable hourly, not at OK time.

Semantics:
  watermark_idx = highest 0-based record index adjudicated in the most
  recent sweep (step-1 refresh 2026-12-28 adjudicated the full live
  corpus through idx 165). New records are idx > watermark_idx.

Modes:
  default (check)   compute k = n_records - watermark_idx - 1; if k > 0
                    run dedup-probe --since k --r2 --cve and report the
                    advisory count as PENDING (rc 1) or CLEAN (rc 0).
                    If k <= 0 (no growth, or corpus shrank below the
                    watermark after a merge) print the appropriate note.
  --set N           advance/rebase the watermark to record index N
                    (call after an adjudication sweep or a merge edit).
  --status          print watermark, corpus size, pending count.

State: state/dedup-watermark.json (atomic write via tmp+rename).
Detector scope note: this tool covers detector-level channels (primary
containment + R2 paraphrase + CVE-overlap). The blind-spot class (#3:
sub-threshold pairs found by title review only, instances {145,157} and
{132,142}) is NOT machine-covered; it remains a manual sweep obligation
at each --set.

Exit codes: 0 clean/no new advisories, 1 PENDING advisories, 2 error.
Stdlib only. Read-only over the corpus; state file is the only write.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
CANON = HOME / '.hermes' / 'cache' / 'threat-dataset' / 'incidents.jsonl'
STATE = HOME / 'lab-archive' / 'state' / 'dedup-watermark.json'
PROBE = HOME / 'lab-archive' / 'bin' / 'dedup-probe.py'


def load_state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text())
        except (ValueError, OSError):
            pass
    return None


def save_state(d):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(d, indent=1) + '\n')
    os.replace(tmp, STATE)


def corpus_n():
    if not CANON.exists():
        return None
    n = 0
    for line in CANON.read_text().splitlines():
        if line.strip():
            n += 1
    return n


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def main():
    args = sys.argv[1:]
    n = corpus_n()
    if n is None:
        print('dedup-watermark: ERROR missing %s' % CANON)
        return 2

    if '--set' in args:
        i = args.index('--set')
        try:
            new_wm = int(args[i + 1])
        except (IndexError, ValueError):
            print('dedup-watermark: bad --set value')
            return 2
        if new_wm < 0 or new_wm >= n:
            print('dedup-watermark: --set %d out of range (corpus %d recs, '
                  'valid 0..%d)' % (new_wm, n, n - 1))
            return 2
        old = load_state()
        old_wm = old.get('watermark_idx') if old else None
        save_state({'watermark_idx': new_wm, 'updated': now(),
                    'corpus_n_at_set': n,
                    'note': 'adjudication sweep through idx %d' % new_wm})
        print('dedup-watermark: watermark %s -> %d (corpus %d recs)'
              % (old_wm, new_wm, n))
        return 0

    st = load_state()
    if st is None:
        print('dedup-watermark: NO STATE — run --set <idx> after the first '
              'adjudication sweep (corpus currently %d recs)' % n)
        return 2
    wm = st.get('watermark_idx')
    if not isinstance(wm, int):
        print('dedup-watermark: ERROR malformed state %s' % STATE)
        return 2

    if '--status' in args:
        k = n - wm - 1
        print('dedup-watermark: watermark idx %d (set %s), corpus %d recs, '
              '%d new unadjudicated' % (wm, st.get('updated', '?'), n,
                                        max(k, 0)))
        return 0

    k = n - wm - 1
    if k <= 0:
        if k < 0:
            print('dedup-watermark: watermark idx %d ABOVE live corpus '
                  '(%d recs) — corpus shrank (merge edit?). Rebase with '
                  '--set %d after re-adjudication.' % (wm, n, n - 1))
        else:
            print('dedup-watermark: CLEAN — watermark idx %d covers all '
                  '%d recs, 0 new since last sweep (%s)'
                  % (wm, n, st.get('updated', '?')))
        return 0

    # growth since watermark: scan the new window via dedup-probe
    try:
        p = subprocess.run([sys.executable, str(PROBE),
                            '--since', str(k), '--r2', '--cve'],
                           capture_output=True, text=True, timeout=120)
    except (subprocess.TimeoutExpired, OSError) as e:
        print('dedup-watermark: WARN probe failed: %s' % e)
        return 2

    advisories = 0
    for line in (p.stdout or '').splitlines():
        if line.startswith('dedup-probe:'):
            for tag in ('PAIR ', 'CLUSTER ', 'CHECK-TITLE-PARAPHRASE ',
                        'CVE-OVERLAP '):
                if tag in line:
                    advisories += 1
                    break
    if p.returncode not in (0, 1):
        print('dedup-watermark: WARN probe rc=%d' % p.returncode)
        return 2

    if advisories:
        print('dedup-watermark: PENDING %d new advisory line(s) over %d new '
              'rec(s) since watermark idx %d (corpus %d) — unadjudicated '
              'window [%d..%d]; adjudicate then --set %d'
              % (advisories, k, wm, n, wm + 1, n - 1, n - 1))
        return 1
    print('dedup-watermark: %d new rec(s) since watermark idx %d, 0 new '
          'advisory lines (primary+R2+CVE) — detector-clean window '
          '[%d..%d]; title-review obligation still stands (blind-spot '
          'class #3)' % (k, wm, wm + 1, n - 1))
    return 0


if __name__ == '__main__':
    sys.exit(main())