#!/usr/bin/env python3
"""decision-thread-staleness.py — mechanical recurrence check for open
decision threads (project decision-thread-freshness step 3, wired
2026-12-29 ~03:1x CET tick).

Problem it solves: the dup-pair-merge thread went stale 3x because
freshness checks only ran at decision time (memo, 2026-12-28 16:3x
fleet audit). This tool makes staleness build-visible: every hour it
compares each open decision thread's last dated UPDATE against the
live corpus's newest record date. If the corpus grew after a thread's
last update, the thread carries figures older than the latest growth
batch -> STALE.

Classification per open thread in state.json:
  FRESH          last dated mention >= corpus max record date
  STALE          last dated mention <  corpus max record date (rc 1)
  UNDATED        no ISO date mention at all, but corpus-dependent (rc 1)
  NO-CORPUS-DEP  thread text never references the corpus (no
                 incidents.jsonl / n= / recs marker) -> exempt, reported

Output contract (consumed by build-archive.py, non-fatal):
  decision-thread-staleness: <summary>
  one extra line per STALE/UNDATED thread: decision-thread-staleness: STALE <topic> ...
rc: 0 = all fresh/exempt, 1 = at least one STALE or UNDATED, 2 = error.

Flags:
  --json            machine-readable dump
  --corpus-date D   override corpus max date (selftest of the STALE path)
  --corpus N        override corpus record count
"""
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json'
CORPUS = HOME / 'lab-archive' / 'site' / 'data' / 'incidents.jsonl'

ISO_RE = re.compile(r'20\d{2}-\d{2}-\d{2}')
# corpus-dependence markers: a thread whose text never mentions the
# dataset cannot go stale from corpus growth.
CORPUS_DEP_RE = re.compile(r'incidents\.jsonl|n=\d|\brecs\b', re.IGNORECASE)


def corpus_max_date(path=CORPUS):
    mx = ''
    n = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            n += 1
            try:
                d = str(json.loads(line).get('date', ''))[:10]
            except Exception:
                continue
            if ISO_RE.fullmatch(d) and d > mx:
                mx = d
    return mx, n


def classify(thread, corpus_mx):
    # 2026-12-30: tolerate bare-string threads (shape drift from writes
    # outside add-thread). The check must not die on one bad entry - that
    # is the instrument-artifact class (memo #1/#54): a degraded check
    # reads as a green build while the gate is silently dead.
    if isinstance(thread, str):
        txt = thread
    else:
        txt = ' '.join(str(thread.get(k, ''))
                       for k in ('topic', 'question', 'evidence'))
    dates = ISO_RE.findall(txt)
    dep = bool(CORPUS_DEP_RE.search(txt))
    if not dep:
        return 'NO-CORPUS-DEP', (max(dates) if dates else None)
    if not dates:
        return 'UNDATED', None
    last = max(dates)
    if corpus_mx and last < corpus_mx:
        return 'STALE', last
    return 'FRESH', last


def main(argv):
    corpus_date_override = None
    corpus_n_override = None
    as_json = False
    i = 0
    while i < len(argv):
        if argv[i] == '--json':
            as_json = True
        elif argv[i] == '--corpus-date' and i + 1 < len(argv):
            corpus_date_override = argv[i + 1]
            i += 1
        elif argv[i] == '--corpus' and i + 1 < len(argv):
            corpus_n_override = argv[i + 1]
            i += 1
        i += 1

    try:
        state = json.loads(STATE.read_text())
        threads = state.get('open_threads', [])
        if corpus_date_override is not None:
            corpus_mx = corpus_date_override
            corpus_n = int(corpus_n_override or 0)
        else:
            corpus_mx, corpus_n = corpus_max_date()
        rows = []
        for t in threads:
            cls, last = classify(t, corpus_mx)
            topic = (t[:60] if isinstance(t, str) else t.get('topic', '?'))
            rows.append({'topic': topic, 'class': cls,
                         'last_update': last})
        bad = [r for r in rows if r['class'] in ('STALE', 'UNDATED')]
        summary = ('%d threads | corpus n=%s max-date=%s | %d FRESH, '
                   '%d STALE, %d UNDATED, %d NO-CORPUS-DEP' % (
                       len(rows),
                       corpus_n_override or corpus_n, corpus_mx,
                       sum(1 for r in rows if r['class'] == 'FRESH'),
                       len(bad),
                       sum(1 for r in rows if r['class'] == 'UNDATED'),
                       sum(1 for r in rows if r['class'] == 'NO-CORPUS-DEP')))
        if as_json:
            print(json.dumps({'corpus_max_date': corpus_mx,
                              'corpus_n': corpus_n,
                              'threads': rows,
                              'summary': summary}, indent=1))
        else:
            print('decision-thread-staleness: ' + summary)
            for r in bad:
                print('decision-thread-staleness: %s %s (last update %s)'
                      % (r['class'], r['topic'], r['last_update']))
        return 1 if bad else 0
    except Exception as e:
        print('decision-thread-staleness: ERROR %s' % e)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))