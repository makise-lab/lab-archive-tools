#!/usr/bin/env python3
"""reference-resolution.py - REFERENCE-RESOLUTION gate (gateable-now-wiring step-2).

memo#29 GATEABLE-NOW class REFERENCE-RESOLUTION had ZERO standing coverage.
Seed FP classes (state/extraction-fp-audit.json):
  A. clock-times parsed as line refs ('recorded 12:47', 'post-14:48-build')
  B. cross-file shorthand resolved same-file ('the :68 ladder hook')

Adjudication rules encoded here (calibrated 2027-01-01 on 256 live files):
  - CLOCK: HH:MM (hour<=23, min<=59) not part of a file:line ref resolves
    as a clock time -> not flagged.
  - BIBLIO: vol(issue):pages citations ('Cell Stem Cell 22(4):589-599')
    -> not flagged.
  - SELF: bare ':NN' shorthand with no explicit file ref on the line
    resolves against the document itself (lab convention: memo hooks
    ':60/:66' are same-file line refs) -> adjudicated, not flagged.
  - AMBIGUOUS-SHORTHAND: bare ':NN' on a line that ALSO carries an
    explicit file ref -> the shorthand may point at that other file;
    flagged for adjudication (seeded class B).
  - UNRESOLVED-FILE: 'file.ext:NN' whose stem resolves nowhere (lab-archive
    proposals/bin/state/root, or external ~/.hermes/hermes-agent tree)
    -> flagged.
  - ACK: entries in state/ref-resolution-ack.json (list of
    'file:lineno:KIND' keys) are adjudicated and suppressed; the ack
    file is the append-only adjudication surface.

rc0 = no unadjudicated references (QUIET)
rc1 = candidates found (WARN, non-fatal; --verbose lists them)
rc2 = tool error

stdlib only. Read-only over proposals/*.md. Non-fatal build wiring.
"""
import json
import os
import re
import sys

HOME = os.environ.get('HOME', '/home/makise')
LA = os.path.join(HOME, 'lab-archive')

# ---- resolvable file stems ----------------------------------------------
def build_resolvable():
    stems = set()
    for sub in ('proposals', 'bin', 'state'):
        d = os.path.join(LA, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                stems.add(f)
                stems.add(os.path.splitext(f)[0])
    for f in os.listdir(LA):
        if os.path.isfile(os.path.join(LA, f)):
            stems.add(f)
            stems.add(os.path.splitext(f)[0])
    return stems

RESOLVABLE = build_resolvable()

_EXT_ROOTS = [os.path.join(HOME, '.hermes', 'hermes-agent')]
_EXT_INDEX = None

def ext_resolvable(stem):
    global _EXT_INDEX
    if _EXT_INDEX is None:
        _EXT_INDEX = set()
        for root in _EXT_ROOTS:
            for dirpath, dirnames, filenames in os.walk(root):
                for f in filenames:
                    _EXT_INDEX.add(f)
                    _EXT_INDEX.add(os.path.splitext(f)[0])
    return stem in _EXT_INDEX or os.path.splitext(stem)[0] in _EXT_INDEX

# ---- token patterns -------------------------------------------------------
# explicit file reference: name.ext:NN  (e.g. extraction-fp-audit.json:63)
RE_FILE_REF = re.compile(r'([A-Za-z0-9_.-]+\.(?:md|py|json|html|jsonl)):(\d{1,5})(?!\d)')
# bare shorthand :NN not already consumed by a file-ref match
RE_BARE = re.compile(r'(?<![A-Za-z0-9_.:\-]):(\d{1,5})(?!\d)')
# clock token HH:MM
RE_CLOCK = re.compile(r'(?<![\d:])(\d{1,2}):(\d{2})(?![\d:])')
# bibliographic citation: vol(issue):pages e.g. 'Cell Stem Cell 22(4):589-599'
RE_BIBLIO = re.compile(r'\d+\(\d+\):\d+')

def load_ack():
    p = os.path.join(LA, 'state', 'ref-resolution-ack.json')
    try:
        with open(p) as fh:
            return set(json.load(fh).get('adjudicated', []))
    except (OSError, ValueError):
        return set()

ACK = load_ack()

def _in_spans(pos, spans):
    return any(s <= pos < e for s, e in spans)

def scan_file(path, fname):
    findings = []          # (lineno, kind, excerpt)
    adjud = {'clock': 0, 'biblio': 0, 'self': 0, 'resolved': 0, 'xref': 0}
    with open(path, 'r', errors='replace') as fh:
        for i, line in enumerate(fh, 1):
            biblio_spans = [m.span() for m in RE_BIBLIO.finditer(line)]
            file_ref_spans = []
            line_has_file_ref = False
            for m in RE_FILE_REF.finditer(line):
                if _in_spans(m.start(), biblio_spans):
                    continue
                stem = m.group(1)
                key = '%s:%d:UNRESOLVED-FILE' % (fname, i)
                if stem in RESOLVABLE or ext_resolvable(stem):
                    adjud['resolved'] += 1
                elif key not in ACK:
                    findings.append((i, 'UNRESOLVED-FILE', m.group(0)[:60]))
                file_ref_spans.append(m.span())
                line_has_file_ref = True
            # clock tokens (class A): HH:MM not inside a file-ref or biblio span
            for m in RE_CLOCK.finditer(line):
                hh, mm = int(m.group(1)), int(m.group(2))
                if hh > 23 or mm > 59:
                    continue
                if _in_spans(m.start(), file_ref_spans) or \
                   _in_spans(m.start(), biblio_spans):
                    continue
                adjud['clock'] += 1
            # bare :NN shorthand (class B)
            for m in RE_BARE.finditer(line):
                s = m.start()
                if _in_spans(s, file_ref_spans) or _in_spans(s, biblio_spans):
                    continue
                nn = int(m.group(1))
                if nn > 5000:
                    continue  # implausible line number
                # part of a valid clock token?
                covered = False
                for cm in RE_CLOCK.finditer(line):
                    if cm.start() <= s < cm.end():
                        if int(cm.group(1)) <= 23 and int(cm.group(2)) <= 59:
                            covered = True
                if covered:
                    continue
                key = '%s:%d:AMBIGUOUS-SHORTHAND' % (fname, i)
                if key in ACK:
                    continue
                if line_has_file_ref:
                    # resolves against an explicit same-line file ref when
                    # (a) the number matches that ref's line number, or
                    # (b) it is labeled 'file :NN' (explicit shorthand).
                    num_match = any(
                        fm.group(2) == m.group(1)
                        for fm in RE_FILE_REF.finditer(line))
                    labeled = re.search(r'\bfile\s*$', line[max(0, s - 8):s],
                                        re.I)
                    if num_match or labeled:
                        adjud['xref'] += 1
                        continue
                    findings.append((i, 'AMBIGUOUS-SHORTHAND',
                                     line.strip()[max(0, s - 25):s + 12][:60]))
                else:
                    adjud['self'] += 1
    return findings, adjud

def main():
    verbose = '--verbose' in sys.argv
    if not os.path.isdir(os.path.join(LA, 'proposals')):
        print('ref-resolution: ERROR no proposals dir')
        return 2
    files = sorted(f for f in os.listdir(os.path.join(LA, 'proposals'))
                   if f.endswith('.md'))
    all_findings = []
    tot = {'clock': 0, 'biblio': 0, 'self': 0, 'resolved': 0, 'xref': 0}
    for f in files:
        try:
            fl, adj = scan_file(os.path.join(LA, 'proposals', f), f)
        except OSError as e:
            print('ref-resolution: ERROR %s %s' % (f, e))
            return 2
        all_findings.extend((f,) + x for x in fl)
        for k in tot:
            tot[k] += adj[k]
    n_f = sum(1 for x in all_findings if x[2] == 'UNRESOLVED-FILE')
    n_s = sum(1 for x in all_findings if x[2] == 'AMBIGUOUS-SHORTHAND')
    summary = ('ref-resolution: scanned %d files, clock-adj %d, '
               'self-adj %d, xref-adj %d, resolved-refs %d, '
               'UNRESOLVED-FILE %d, AMBIGUOUS-SHORTHAND %d') % (
        len(files), tot['clock'], tot['self'], tot['xref'], tot['resolved'],
        n_f, n_s)
    if verbose:
        for x in all_findings[:40]:
            print('  %s:%d %s | %s' % x)
        if len(all_findings) > 40:
            print('  ... +%d more' % (len(all_findings) - 40))
    print(summary)
    return 1 if all_findings else 0

if __name__ == '__main__':
    sys.exit(main())