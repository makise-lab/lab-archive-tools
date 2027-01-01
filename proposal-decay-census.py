#!/usr/bin/env python3
"""proposal-decay-census: recurring staleness instrument for proposals/*.md.

Extracts mechanically-pinned numeric claims (n=, N records, coverage x/y,
corpus N) and adjudicates them against the corpus size AT THE DOCUMENT'S
DATE (records carry a 'date' field; reference = records dated <= doc date,
or the live corpus for undated files). A pin below its reference is a
STALE CANDIDATE when it falls in the near-miss band [BAND_FLOOR*ref, ref)
- the true failure class from the 2027-01-01 step-2 adjudication was
near-live pins that drifted (n=200 vs live 209); small subset citations
below the band are not corpus-state pins. Dated-provenance context markers
suppress; hand-adjudicated signatures are suppressed via the ack file
(state/proposal-decay-census-ack.json - append adjudications there, never
overwrite).

Exit codes: rc0 = QUIET (no unadjudicated candidates), rc1 = ADVISORY
(candidates found; WARN class - never fails a build), rc2 = internal error.
Read-only. Stdlib only.

Usage: proposal-decay-census.py [--quiet] [--json ARTIFACT_PATH]
       [--band F]  (near-miss band floor, default 0.8)
       --quiet suppresses per-candidate detail lines; the head summary
       line is always printed (build-gate output contract).

Provenance: project proposal-decay-census step 3 (2027-01-01). Step-1
survey patterns (scratch/decay-census-step1.py); step-2 adjudication
(state/proposal-decay-census-step2-2027-01-01.json: 2/17 STALE-PIN,
15/17 HISTORICAL-OK dated citations -> the ack file + date-axis design).
notebook_ln claims are EXCLUDED: the notebook is append-only, pinned line
numbers never go stale.
"""
import bisect
import datetime
import json
import re
import sys
import time
from pathlib import Path

HOME = Path('/home/makise')
PROP = HOME / 'lab-archive' / 'proposals'
CORPUS = HOME / 'lab-archive' / 'site' / 'data' / 'incidents.jsonl'
ACK = HOME / 'lab-archive' / 'state' / 'proposal-decay-census-ack.json'

PATTERNS = {
    'n_eq':     re.compile(r'\bn\s*=\s*(\d{1,4})\b'),
    'n_recs':   re.compile(r'\b(\d{1,4})\s+(?:records?|recs|rows?)\b', re.I),
    'coverage': re.compile(r'\b(\d{1,4})\s*/\s*(\d{1,4})\b'),
    'corpus_n': re.compile(r'corpus[^\n]{0,30}?(\d{1,4})', re.I),
}

BAND_FLOOR = 0.8          # near-miss band: [floor*ref, ref) is candidate class

FILENAME_DATE = re.compile(r'-(\d{4})-(\d{2})-(\d{2})\.md$')

# Context markers that mark a pin as a dated citation, not stale live state.
HISTORICAL_MARK = re.compile(
    r'(\d{4}-\d{2}-\d{2}|\d{8}|baseline|verified|census|probe|'
    r're-deri\w*|pinned|dated|then|was\b|decayed|->|12-\d{2}|1[01]-\d{2}'
    r'|0[1-9]-\d{2})', re.I)
# NOTE: 'at n=' was REMOVED as a marker (calibration 2027-01-01): it matched
# live-state phrasing ("corpus stands at n=170") and swallowed true
# candidates; the lag window is the principled live-at-writing test.

# Lag window: a document written on day D sees the corpus as ingested by the
# D-1 digest, and intraday pins land anywhere in the 3-day growth window.
# A pin within [cat(D-3d), cat(D)] was live at writing -> HISTORICAL-OK.
# Calibration 2027-01-01: explains 105/110 raw candidates; the residual 5
# were ledger self-coverage (133/133) and historical narrative (n=189->200),
# handled by the numerator==denominator skip and the '->'/'decayed' markers.
LAG_WINDOW_DAYS = 3

CTX = 90  # context window chars each side of a claim


def count_lines(p):
    try:
        with open(p, encoding='utf-8', errors='replace') as fh:
            return sum(1 for l in fh if l.strip())
    except OSError:
        return None


def corpus_dates():
    """Sorted list of record 'date' values for date-axis reference."""
    dates = []
    try:
        with open(CORPUS, encoding='utf-8', errors='replace') as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line).get('date')
                    if isinstance(d, str) and len(d) >= 10:
                        dates.append(d[:10])
                except ValueError:
                    continue
    except OSError:
        pass
    dates.sort()
    return dates


def corpus_at(dates, doc_date):
    """Number of corpus records dated <= doc_date (ISO strings sort fine)."""
    return bisect.bisect_right(dates, doc_date)


def load_acks():
    try:
        doc = json.loads(ACK.read_text(encoding='utf-8'))
        return set(doc.get('acked', []))
    except (OSError, ValueError):
        return set()


def main():
    quiet = '--quiet' in sys.argv
    json_out = None
    if '--json' in sys.argv:
        try:
            json_out = Path(sys.argv[sys.argv.index('--json') + 1])
        except IndexError:
            print('proposal-decay: rc2 --json needs a path')
            return 2
    band = BAND_FLOOR
    if '--band' in sys.argv:
        try:
            band = float(sys.argv[sys.argv.index('--band') + 1])
        except (IndexError, ValueError):
            print('proposal-decay: rc2 --band needs a number')
            return 2

    dates = corpus_dates()
    live_n = len(dates)
    acked = load_acks()
    candidates, suppressed_hist, suppressed_ack, suppressed_lag = [], 0, 0, 0
    n_claims = 0
    files = sorted(PROP.glob('*.md'))
    judged = 0

    for f in files:
        try:
            txt = f.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        mdate = FILENAME_DATE.search(f.name)
        lag_lo = None
        if mdate:
            dd = '-'.join(mdate.groups())
            ref = corpus_at(dates, dd)
            lag_lo = corpus_at(
                dates, (datetime.date.fromisoformat(dd)
                        - datetime.timedelta(days=LAG_WINDOW_DAYS)).isoformat())
        else:
            ref = live_n                      # undated file: judge vs live
        judged += 1
        for name, pat in PATTERNS.items():
            for m in pat.finditer(txt):
                n_claims += 1
                if name == 'coverage':
                    pinned = int(m.group(2))  # denominator
                    if int(m.group(1)) == pinned:
                        continue              # ledger self-coverage (133/133)
                    if not (50 <= pinned <= 1000):
                        continue              # not plausibly a corpus pin
                else:
                    pinned = int(m.group(1))
                if ref is None or pinned >= ref:
                    continue                  # fresh at writing or beyond
                if pinned < band * ref:
                    continue                  # subset citation, not state pin
                if lag_lo is not None and pinned >= lag_lo:
                    suppressed_lag += 1
                    continue                  # live at writing (ingest lag)
                sig = '%s::%s::%d' % (f.name, name, pinned)
                if sig in acked:
                    suppressed_ack += 1
                    continue
                a, b = max(0, m.start() - CTX), min(len(txt), m.end() + CTX)
                if HISTORICAL_MARK.search(txt[a:b]):
                    suppressed_hist += 1
                    continue
                candidates.append({'file': f.name, 'type': name,
                                   'pinned': pinned, 'ref_at_doc_date': ref,
                                   'sig': sig,
                                   'ctx': txt[a:b].strip()[:120]})

    head = ('proposal-decay: files=%d judged=%d claims=%d candidates=%d '
            'suppressed-lag=%d suppressed-hist=%d suppressed-ack=%d '
            'corpus-n=%s'
            % (len(files), judged, n_claims, len(candidates), suppressed_lag,
               suppressed_hist, suppressed_ack, live_n))
    print(head + (' | QUIET' if not candidates else ''))
    if json_out:
        json_out.write_text(json.dumps(
            {'ts': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'head': head,
             'candidates': candidates}, indent=1, ensure_ascii=False) + '\n',
            encoding='utf-8')
    if not candidates:
        return 0
    if quiet:
        return 1
    for c in candidates[:20]:
        print('%s: STALE-CANDIDATE %s pinned %d < ref-at-doc-date %d | %s'
              % (c['file'], c['type'], c['pinned'], c['ref_at_doc_date'],
                 c['ctx']))
    if len(candidates) > 20:
        print('... and %d more' % (len(candidates) - 20))
    return 1


if __name__ == '__main__':
    sys.exit(main())