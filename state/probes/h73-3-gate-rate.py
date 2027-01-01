#!/usr/bin/env python3
"""h73-3-gate-rate.py - H73-3 adjudication probe (memo#73 ebbinghaus-savings-decay).

H73-3: REPETITION SLOWS FADE (Ebbinghaus Ch. VIII S3 analog) - after the
proposal-decay-census build gate is wired, newly-stale candidates per build
stay below the pre-gate baseline rate. FALSIFIES if gated-build candidate
rates match or exceed the pre-gate baseline.

Measurement (all read-only):
- Parse state/alarm-ledger.jsonl for gate=proposal-decay entries: build ts
  + candidates=N + corpus-n.
- Precondition: >=3 gated builds with the gate live (memo#73 hook rule,
  pinned at ebbinghaus-savings-decay-2027-01-01.md:75). rc2 if fewer.
- Post-gate rate: total candidates / n_builds (per-build) and per-day
  equivalent (builds are hourly: per-build x 24).
- Pre-gate baseline (documented constants, sources in BASELINE_SOURCES):
  the n=200-era stale class accumulated over ~3 days (12-29 -> 01-01):
  17 mechanical candidates (step-1 census) / 2 adjudicated STALE-PIN
  (step-2). Per-day rates 17/3 and 2/3, normalized to per-build (/24).
- Verdict: SUPPORTED if post-gate per-build rate < BOTH baseline rates.
  FALSIFIED if >= the stricter (smaller) baseline. INSUFFICIENT rc2 if
  precondition fails.

Caveats recorded in output: window hours, corpus delta during window
(flat corpus = thin evidence: no candidate-generating events), lag-window
suppression count (instrument blind to <3d-old docs by design).
H74-2 dependency: this probe supplies the COUNT AXIS memo#74 H74-2
outcome axis was waiting for; the outcome axis itself still needs a
schedule experiment (PENDING, unchanged).

Exit codes: 0 = SUPPORTED, 1 = FALSIFIED, 2 = INSUFFICIENT/precondition fail.
"""
import json
import re
import sys
import os
from datetime import datetime, timedelta

HOME = os.path.expanduser('~')
LEDGER = os.path.join(HOME, 'lab-archive', 'state', 'alarm-ledger.jsonl')

# Baseline constants (pre-gate stale-class accumulation).
# Sources:
#   state/proposal-decay-census-step1-2027-01-01.json (08:3x CET 01-01, pre-gate):
#     17 files in the n=200-vs-live-209 stale class.
#   state/ebbinghaus-savings-step2-2027-01-01.json (09:5x CET 01-01):
#     2 of 17 adjudicated STALE-PIN (15 HISTORICAL-OK).
#   Era length: n=200-era arithmetic pinned while corpus grew 200->209 across
#     12-30/12-31 (step-2: records 201-209 dated 12-30/12-31); ~3 days to 01-01.
BASELINE_MECH_COUNT = 17
BASELINE_ADJ_COUNT = 2
BASELINE_ERA_DAYS = 3.0
BUILDS_PER_DAY = 24.0  # hourly timer (lab-archive-build.timer)

MIN_GATED_BUILDS = 3

CAND_RE = re.compile(r'candidates=(\d+)')
CORPUS_RE = re.compile(r'corpus-n=(\d+)')


def parse_ledger():
    entries = []
    with open(LEDGER, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or '"proposal-decay"' not in line:
                continue
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get('gate') != 'proposal-decay':
                continue
            msg = d.get('msg', '')
            m = CAND_RE.search(msg)
            c = CORPUS_RE.search(msg)
            if m is None:
                continue
            ts = None
            try:
                ts = datetime.strptime(d.get('build', ''), '%Y-%m-%d %H:%M UTC')
            except ValueError:
                pass
            entries.append({
                'build': d.get('build'), 'ts': ts,
                'candidates': int(m.group(1)),
                'corpus_n': int(c.group(1)) if c else None,
                'cls': d.get('cls'),
            })
    return entries


def main():
    entries = parse_ledger()
    n = len(entries)
    out = {
        'probe': 'h73-3-gate-rate',
        'ts': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'gated_builds': n,
        'precondition_min': MIN_GATED_BUILDS,
    }
    if n < MIN_GATED_BUILDS:
        out['verdict'] = 'INSUFFICIENT'
        out['reason'] = 'gate has run %d times; hook rule needs >=%d' % (n, MIN_GATED_BUILDS)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 2

    tot_cand = sum(e['candidates'] for e in entries)
    ts_list = [e['ts'] for e in entries if e['ts']]
    window_h = (max(ts_list) - min(ts_list)).total_seconds() / 3600.0 if len(ts_list) >= 2 else 0.0
    corpus_vals = [e['corpus_n'] for e in entries if e['corpus_n'] is not None]
    corpus_delta = (max(corpus_vals) - min(corpus_vals)) if len(corpus_vals) >= 2 else 0

    post_per_build = tot_cand / n
    post_per_day = post_per_build * BUILDS_PER_DAY
    base_mech_per_day = BASELINE_MECH_COUNT / BASELINE_ERA_DAYS
    base_adj_per_day = BASELINE_ADJ_COUNT / BASELINE_ERA_DAYS
    base_mech_per_build = base_mech_per_day / BUILDS_PER_DAY
    base_adj_per_build = base_adj_per_day / BUILDS_PER_DAY

    stricter = min(base_mech_per_build, base_adj_per_build)
    if post_per_build >= stricter:
        verdict = 'FALSIFIED'
        rc = 1
    else:
        verdict = 'SUPPORTED'
        rc = 0

    out.update({
        'verdict': verdict,
        'post_gate': {
            'total_candidates': tot_cand,
            'per_build': round(post_per_build, 4),
            'per_day_equiv': round(post_per_day, 4),
            'window_hours': round(window_h, 2),
            'window_start': min(ts_list).strftime('%Y-%m-%d %H:%M UTC') if ts_list else None,
            'window_end': max(ts_list).strftime('%Y-%m-%d %H:%M UTC') if ts_list else None,
        },
        'baseline': {
            'mech_per_day': round(base_mech_per_day, 3),
            'adj_per_day': round(base_adj_per_day, 3),
            'mech_per_build': round(base_mech_per_build, 4),
            'adj_per_build': round(base_adj_per_build, 4),
            'era_days': BASELINE_ERA_DAYS,
        },
        'caveats': {
            'window_hours': round(window_h, 2),
            'corpus_delta_during_window': corpus_delta,
            'flat_corpus': corpus_delta == 0,
            'note': ('SHORT WINDOW: verdict rests on %d builds / %.1f h over a holiday with '
                     'flat corpus (%s); zero candidate-generating events occurred by construction. '
                     'Lag-window suppression (<3d-old docs) blinds the instrument to fresh '
                     'staleness for 3 days by design. RE-VERIFY at the first non-holiday build '
                     'day with corpus growth (earliest 2027-01-02) and at the 01-04 R1C check.'
                     % (n, window_h, 'n=%s flat' % (corpus_vals[0] if corpus_vals else '?'))),
        },
        'h74_2_dependency': ('COUNT AXIS supplied (per-build candidate measurement now '
                             're-runnable); outcome axis still needs a schedule experiment '
                             '(memo#74 H74-2 PENDING, unchanged).'),
    })
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return rc


if __name__ == '__main__':
    sys.exit(main())