#!/usr/bin/env python3
"""spacing-effect-lit-memo step-2: measure (A) lab re-verification interval
distribution from notebook timestamps, (B) corpus/notebook growth rates,
(C) per-claim-class time-to-staleness spread from census records.
Stdlib only. Writes artifact state/spacing-step2-2027-01-01.json."""
import json, re, statistics, os
from datetime import datetime, date

NB = '/home/hermes/lab-notebook.md'
CORPUS = '/home/makise/.hermes/cache/threat-dataset/incidents.jsonl'
CENSUS = '/home/makise/lab-archive/state/proposal-decay-census-step1-2027-01-01.json'
OUT = '/home/makise/lab-archive/state/spacing-step2-2027-01-01.json'

# ---- A. re-verification event cadence from notebook ----
tick_re = re.compile(r'^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}) CET \| tick \|')
REV_RE = re.compile(r'(re-?check|re-?verif|re-?run|re-?deriva|re-?test|re-?pin|'
                    r're-?sweep|re-?adjudicat|falsification|trio executed|'
                    r'verdict day|gate re-?run|re-?derive|rebuild)', re.I)

ticks, revs = [], []
with open(NB) as f:
    for line in f:
        m = tick_re.match(line)
        if m:
            ts = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)),
                          int(m.group(4)), int(m.group(5)))
            ticks.append(ts)
            if REV_RE.search(line):
                revs.append(ts)

def interval_stats(ts_list):
    ts_list = sorted(ts_list)
    deltas = [(b - a).total_seconds() / 60.0 for a, b in zip(ts_list, ts_list[1:])]
    if not deltas:
        return None
    deltas_sorted = sorted(deltas)
    n = len(deltas)
    q = lambda p: deltas_sorted[min(n - 1, int(p * n))]
    mean = statistics.mean(deltas)
    return {
        'n_events': len(ts_list), 'n_intervals': n,
        'median_min': round(q(0.5), 1), 'p25_min': round(q(0.25), 1),
        'p75_min': round(q(0.75), 1), 'min_min': round(deltas_sorted[0], 1),
        'max_min': round(deltas_sorted[-1], 1),
        'mean_min': round(mean, 1),
        'cv': round(statistics.pstdev(deltas) / mean, 3) if mean else None,
        'p90_p50_ratio': round(q(0.9) / q(0.5), 2) if q(0.5) else None,
    }

all_tick_stats = interval_stats(ticks)
rev_stats = interval_stats(revs)

# ---- B. growth rates ----
per_day_corpus = {}
with open(CORPUS) as f:
    for line in f:
        try:
            d = json.loads(line)['date'][:10]
        except Exception:
            continue
        per_day_corpus[d] = per_day_corpus.get(d, 0) + 1
days = sorted(per_day_corpus)
# corpus n grows by the per-day record counts themselves (date field ~ ingestion
# lag); mean of consecutive diffs telescopes to nonsense, so use the mean of the
# daily counts over the last 7 observed days as the increment rate.
recent7 = days[-7:]
corpus_rate = sum(per_day_corpus[d] for d in recent7) / len(recent7)

# notebook: census basis ~ non-empty lines. live = non-empty now; rate proxy =
# mean dated lines/day over last 7 calendar days (basis caveat recorded).
nb_dates = []
nb_nonempty = 0
with open(NB) as f:
    for line in f:
        if line.strip():
            nb_nonempty += 1
        m = re.match(r'^(\d{4})-(\d{2})-(\d{2})', line)
        if m:
            nb_dates.append(m.group(0))
nb_per_day = {}
for d in nb_dates:
    nb_per_day[d] = nb_per_day.get(d, 0) + 1
nb_day_keys = sorted(nb_per_day)[-7:]
nb_rate = sum(nb_per_day[d] for d in nb_day_keys) / len(nb_day_keys)

# ---- C. per-claim-class time-to-staleness ----
census = json.load(open(CENSUS))
live_corpus = sum(per_day_corpus.values())
live_nb_lines = nb_nonempty

# claim type -> (pinned-value extractor, live value, daily drift rate)
def drift_class(ct, pinned_val):
    if ct == 'notebook_ln':
        # notebook_ln claims are LINE ANCHORS ('L522'), not line counts:
        # under the append-only gate, position anchors do not decay
        # numerically. Classify as anchor-type, excluded from rate math.
        return ('anchor', None, None)
    if ct in ('n_recs', 'corpus_n', 'n_eq'):
        if pinned_val is None:
            return None
        # subset pins (e.g. '18 records' about one actor) track subset growth,
        # not the corpus total; exclude pins far below the live total.
        if pinned_val < 0.5 * live_corpus:
            return ('subset', None, None)
        return (pinned_val, live_corpus, corpus_rate)
    if ct == 'coverage':
        return None  # ratio claims: no simple scalar drift
    return None

def pinned_int(text, ctype):
    m = re.search(r'(\d+)', text or '')
    if not m:
        return None
    v = int(m.group(1))
    if ctype == 'coverage':
        return None
    return v

by_class = {}
subset_excluded = 0
for fe in census.get('all_files', []):
    for c in fe.get('claims', []):
        ct = c.get('type')
        pv = pinned_int(c.get('text'), ct)
        dc = drift_class(ct, pv)
        entry = by_class.setdefault(ct, {'n': 0, 'stale_days': [], 'subset_excluded': 0,
                                         'anchor_excluded': 0})
        entry['n'] += 1
        if dc is None:
            continue
        if dc[0] in ('subset', 'anchor'):
            entry[dc[0] + '_excluded'] += 1
            continue
        pinned, live, rate = dc
        if rate > 0 and live > pinned:
            entry['stale_days'].append((live - pinned) / rate)
            entry.setdefault('rel', []).append((live - pinned) / pinned)
            entry.setdefault('rate_rel', []).append(100.0 * rate / pinned)

class_summary = {}
for ct, e in sorted(by_class.items()):
    sd = sorted(e['stale_days'])
    class_summary[ct] = {
        'n_claims': e['n'],
        'n_driftable': len(sd),
        'n_subset_excluded': e['subset_excluded'],
        'n_anchor_excluded': e['anchor_excluded'],
        'median_days_of_accumulated_drift': round(statistics.median(sd), 1) if sd else None,
        'max_days_of_accumulated_drift': round(sd[-1], 1) if sd else None,
        'median_relative_drift_pct': round(100 * statistics.median(e['rel']), 2) if e.get('rel') else None,
        'median_relative_decay_rate_pct_per_day': round(statistics.median(e['rate_rel']), 2) if e.get('rate_rel') else None,
    }

result = {
    'step': 2,
    'project': 'spacing-effect-lit-memo',
    'ts': datetime.now().astimezone().isoformat(timespec='minutes'),
    'scope': 'H74-1/H74-2 measurement: re-verification interval distribution + per-claim decay spread',
    'A_reverification_cadence': {
        'all_ticks': all_tick_stats,
        'reverification_events': rev_stats,
        'rev_keywords': 're-check/re-verify/re-run/re-derive/re-test/re-pin/re-sweep/re-adjudicate/falsification/trio-executed/verdict-day/gate-re-run/rebuild',
    },
    'B_growth_rates': {
        'corpus_records_total': live_corpus,
        'corpus_mean_daily_increment_last14': round(corpus_rate, 2),
        'notebook_lines_total': live_nb_lines,
        'notebook_mean_daily_line_growth': round(nb_rate, 1),
    },
    'C_per_claim_decay_spread': class_summary,
    'interpretation_notes': [
        'H74-1 test: if median accumulated drift (relative %) is flat across claim classes, uniform cadence is fine (FALSIFIED-lab); if classes differ by >2x, coupling supported. drift_days = (live-pinned)/rate assumes pin made at live==pinned; lower-bound estimate.',
        'H74-2 test: CV and p90/p50 ratio of reverification intervals characterize schedule regularity; low CV = fixed-interval (massed-form), high = spaced-form. Outcome axis (decay-per-recheck at equal count) awaits H73-3 (~01-02).',
        'subset pins (<50% of live total) excluded from drift math: they track subset growth, not corpus total; notebook_ln claims are line anchors (append-only => numerically drift-free), excluded; excluded counts reported per class.',
    ],
}
with open(OUT, 'w') as f:
    json.dump(result, f, indent=1)
print(json.dumps(result, indent=1))