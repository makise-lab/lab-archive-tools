#!/usr/bin/env python3
"""calendar-coverage-audit.py — cross-check date-gated PENDING hooks against the
q1-gated-work-calendar artifact.

Origin: residual-trigger-audit 2026-12-28 found dated residuals hide in prose;
the q1 calendar (2027-01-01) consolidated known date-gated commitments, but no
instrument verifies that every date-bearing PENDING hook is represented there.

Method (stdlib only):
  1. Load hook-verdicts.json; keep PENDING* hooks.
  2. For each, read the source proposal line (+ condition field) and classify:
       DATE-GATED  - carries an explicit future date / period reference
       EVENT       - event-driven language, no date
       STANDING    - neither (standing/observational hook)
  3. DATE-GATED hooks must map to a calendar entry via keyword matching
     (BALT/NBCC, WIND, HOOK-AGING/aging, R1C, NORD/DK/AAR, H73, decay-gate,
     energy-v2, corpus-172, etc.). Unmapped DATE-GATED hooks are GAPS.

Exit codes: 0 = no gaps; 1 = gaps found (listed); 2 = bad input/missing files.
"""
import json, os, re, sys
from datetime import date

BASE = os.path.expanduser('~/lab-archive')
HV = os.path.join(BASE, 'state', 'hook-verdicts.json')
CAL = os.path.join(BASE, 'state', 'q1-gated-work-calendar-2027-01-01.json')

# keyword -> calendar item label (for mapping report)
CALENDAR_KEYS = [
    (r'BALT|NBCC', 'BALT-NBCC-SE'),
    (r'\bWIND\b|wind-coupling|wind share', 'WIND-P1/P2/P3'),
    (r'HOOK-AGING|aging re-run|hook-lifecycle', 'HOOK-AGING'),
    (r'R1C|r1c-recheck', 'R1C-RECHECK'),
    (r'NORD|Demark|Danmark|\bDK\b|Aar', 'NORD-DK-AAR'),
    (r'H73|proposal-decay|decay-gate|re-verify', 'H73-3 residual'),
    (r'H56|CLS framing|retro/archaeology', 'H56-3 barrenness'),
    (r'energy-v2|SE coverage|energy-charts|P2/P3 window|2027-06 executor|meta probe',
     'WIND-P2/P3 + energy-v2'),
    (r'corpus-172|172-hooks', 'corpus-172 hooks'),
]

DATE_PAT = re.compile(
    r'(20\d{2}-\d{2}(-\d{2})?|~?\d{2}-\d{2}\b|Q[1-4]\b|\bby \d{4}|due \d{2}-\d{2})')
FUTURE_GATE_PATS = [
    # gate keyword + up to 40 chars + an MM-DD reference ("rides ... >=01-02")
    re.compile(r'(?:\bby\b|\bbefore\b|\bdue\b|\bexpected\b|\bwindow\b|\bnext\b'
               r'|\bopens?\b|\rides\b).{0,40}?~?>\s*=?\s*\d{2}-\d{2}\b', re.I),
    # tilde- or >=-prefixed bare relative dates ("~01-02", ">=01-02")
    re.compile(r'[~>]=?\s*\d{2}-\d{2}\b'),
]
EVENT_PAT = re.compile(
    r'\b(if|when|once|after|upon|trigger|event|re-run|next|future|ever)\b', re.I)

# Adjudicated non-gaps: date-bearing PENDING hooks whose date is a citation or
# example, not a scheduled commitment (adjudicated 2027-01-01 13:2x CET tick).
ADJUDICATED = {
    'falsification-board-2026-12-26.md:34':
        'H2 event-driven; 2027-01-01 is a parenthetical example, not a gate',
    'municipal-beredskap-law-2026-12-31.md:33':
        'H69-1 year-scale corpus reference (2027 collection), no fixed date',
}


def _future_dates(text, today):
    """Return True if text carries a FUTURE date reference (not a past citation)."""
    # explicit ISO dates
    for m in re.finditer(r'(20\d{2})-(\d{2})(?:-(\d{2}))?', text):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3) or 28)
        try:
            if (y, mo, d) >= (today.year, today.month, today.day):
                return True
        except ValueError:
            pass
    # relative MM-DD gate language (keyword-gated or ~/>= prefixed)
    for pat in FUTURE_GATE_PATS:
        for m in pat.finditer(text):
            mm = re.search(r'(\d{2})-(\d{2})', m.group(0))
            if not mm:
                continue
            mo, d = int(mm.group(1)), int(mm.group(2))
            try:
                # rough month-day delta; 0..400 days ahead counts as a gate.
                # Ambiguity note: an unprefixed past-month MM-DD (e.g. ~12-28
                # in January) reads as future — accepted heuristic, live gaps
                # are adjudicated by hand anyway.
                delta = (d - today.day) + 30 * (mo - today.month)
                if 0 <= delta <= 400:
                    return True
            except ValueError:
                pass
    return False


def classify(text, today):
    if DATE_PAT.search(text) and _future_dates(text, today):
        return 'DATE'
    if EVENT_PAT.search(text):
        return 'EVENT'
    return 'STANDING'


def main():
    if not (os.path.exists(HV) and os.path.exists(CAL)):
        print('calendar-coverage-audit: missing input (hv=%s cal=%s)' %
              (os.path.exists(HV), os.path.exists(CAL)))
        return 2
    try:
        hv = json.load(open(HV))
        cal = json.load(open(CAL))
    except Exception as e:
        print('calendar-coverage-audit: parse error: %s' % e)
        return 2

    results = hv.get('results', [])
    cal_text = json.dumps(cal).lower()
    counts = {'DATE': 0, 'EVENT': 0, 'STANDING': 0}
    gaps = []
    mapped = []
    adjudicated = []
    for h in results:
        st = str(h.get('status', ''))
        if not st.startswith('PENDING'):
            continue
        f = h.get('file', '')
        ln = h.get('line', 0)
        cond = str(h.get('condition', ''))
        line = ''
        p = os.path.join(BASE, 'proposals', f)
        if os.path.exists(p):
            try:
                lines = open(p).read().splitlines()
                if isinstance(ln, int) and 0 < ln <= len(lines):
                    line = lines[ln - 1]
            except Exception:
                pass
        text = (line + ' ' + cond)[:600]
        cls = classify(text, date.today())
        counts[cls] += 1
        if cls != 'DATE':
            continue
        # date-gated: must map to calendar
        hit = None
        for pat, label in CALENDAR_KEYS:
            if re.search(pat, text, re.I):
                hit = label
                break
        if hit is None:
            # fallback: does any calendar entry keyword appear?
            for pat, label in CALENDAR_KEYS:
                if re.search(pat, cal_text):
                    # calendar mentions this topic somewhere; still require hook-side match
                    pass
        if hit:
            mapped.append((f, ln, hit))
        else:
            key = '%s:%s' % (f, ln)
            if key in ADJUDICATED:
                adjudicated.append((f, ln, ADJUDICATED[key]))
            else:
                gaps.append((f, ln, text[:140]))

    print('calendar-coverage-audit: PENDING hooks classified '
          'DATE=%d EVENT=%d STANDING=%d' %
          (counts['DATE'], counts['EVENT'], counts['STANDING']))
    print('date-gated mapped to calendar: %d' % len(mapped))
    for f, ln, label in mapped:
        print('  MAP  %s:%s -> %s' % (f, ln, label))
    for f, ln, reason in adjudicated:
        print('  ADJ  %s:%s | %s' % (f, ln, reason))
    if gaps:
        print('GAPS (date-gated hooks with no calendar mapping): %d' % len(gaps))
        for f, ln, t in gaps:
            print('  GAP  %s:%s | %s' % (f, ln, t.replace('\n', ' ')))
        return 1
    print('no gaps — every date-gated PENDING hook maps to the q1 calendar')
    return 0


if __name__ == '__main__':
    sys.exit(main())