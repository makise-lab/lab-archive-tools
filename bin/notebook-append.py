#!/usr/bin/env python3
"""notebook-append.py - validated append path for ~/lab-notebook.md.

Closes the writer-side residual of the literal-\\n bug class (backlog #40,
forensics 2026-12-24): every historical occurrence was a WRITER artifact -
either a literal two-character backslash-n emitted instead of a real newline
between records, or a tz-less second record silently absorbed as extra-pipe.
Raw shell appends (echo/heredoc) cannot express these constraints; this tool
can.

Contract (mirrors notebook-lint.py):
  canonical line = 'YYYY-MM-DD HH:MM CET|CEST | f1 | f2 | f3 | f4'
  - exactly 4 fields after the timestamp
  - no field contains '|' or a literal backslash-n or a real newline
  - pipe-in-field is SANITIZED at input (each '|' -> ';') by default, per
    the memo#31 F2 convention fix (pipe-in-what was 82% of R1 refusals,
    2026-12-28 census). --strict restores the old refuse-on-pipe behavior.
    Every sanitization emits a stderr note + an R1 ledger WARN row, so the
    repair is visible, never silent.
  - stdin mode with >4 pipe-separated parts: role|category head, rationale
    tail, middle parts rejoined into the what field with ';' (heuristic;
    --strict keeps the old refuse behavior)
  - timestamp is taken from Europe/Stockholm at append time (never passed in)
  - tz label is derived from the actual offset (CET/CEST), never hardcoded

Guarantees:
  - the file always ends with a real newline after append (repairs the
    trailing-artifact precondition that made 12 historical artifacts inert)
  - the assembled line is re-validated against the canonical regex BEFORE
    write; rc=2 on any violation, file untouched
  - post-append read-back verifies the last physical line parses

Usage:
  notebook-append.py --role R --category C --what W --rationale X
  echo 'R|C|W|X' | notebook-append.py --stdin
  notebook-append.py --selftest        (synthetic fixtures, no file writes)

Exit: 0 = appended (or selftest pass), 2 = validation failure (no write),
      3 = environment error (notebook missing/unreadable).
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

NOTEBOOK = Path.home() / 'lab-notebook.md'
F = r'[^|\n]+'
RE_CANON = re.compile(
    rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}} (?:CET|CEST) \| ({F}) \| ({F}) \| ({F}) \| ({F})$')
RE_LIT_N = re.compile(r'\\n')


def stockholm_now():
    """Return (datestr 'YYYY-MM-DD HH:MM', tzlabel) from Europe/Stockholm.

    Uses the system tzdata via the date command (stdlib-only, no zoneinfo
    dependency assumption); falls back to a fixed CET guess if the call fails.
    """
    try:
        out = subprocess.run(
            ['date', '+%Y-%m-%d %H:%M %Z'],
            capture_output=True, text=True, timeout=5,
            env={**os.environ, 'TZ': 'Europe/Stockholm'},
            check=True).stdout.strip()
        parts = out.split()
        if len(parts) == 3 and parts[2] in ('CET', 'CEST'):
            return parts[0] + ' ' + parts[1], parts[2]
    except Exception:
        pass
    return None, None


def sanitize_fields(fields):
    """Replace '|' with ';' inside each field (memo#31 F2 convention fix).

    Returns (sanitized_fields, n_fields_modified). Never mutates the input.
    """
    out, n = [], 0
    for f in fields:
        if '|' in f:
            out.append(f.replace('|', ';'))
            n += 1
        else:
            out.append(f)
    return out, n


def split_stdin(raw):
    """Parse stdin 'R|C|W|X' form. >4 parts: head-2 + tail-1 preserved,
    middle rejoined into the what field with ';' (pipe-in-what heuristic).
    Returns (fields, n_rejoined) where n_rejoined>0 means the heuristic fired.
    """
    parts = raw.strip('\n').split('|')
    if len(parts) > 4:
        fields = [parts[0], parts[1], ';'.join(p.strip() for p in parts[2:-1]), parts[-1]]
        return fields, 1
    return parts, 0


def validate_fields(fields):
    """Return list of error strings (empty = ok)."""
    errs = []
    if len(fields) != 4:
        errs.append(f'expected 4 fields (role|category|what|rationale), got {len(fields)}')
        return errs
    for i, f in enumerate(fields):
        name = ['role', 'category', 'what', 'rationale'][i]
        if not f.strip():
            errs.append(f'field {i+1} ({name}) is empty')
        if '|' in f:
            errs.append(f'field {i+1} ({name}) contains a pipe')
        if '\n' in f or '\r' in f:
            errs.append(f'field {i+1} ({name}) contains a newline')
        if RE_LIT_N.search(f):
            errs.append(f'field {i+1} ({name}) contains literal backslash-n '
                        '(the writer-bug class; write a real newline or rephrase)')
    return errs


def assemble(fields, datestr, tzlabel):
    return f'{datestr} {tzlabel} | ' + ' | '.join(fields)


def selftest():
    """Synthetic fixtures; prints PASS/FAIL per case, rc 0 iff all pass."""
    cases = []
    ok_fields = ['tick', 'menu-e', 'some what text', 'some rationale text']

    # 1. valid line matches canonical regex
    d, tz = '2026-12-24 12:00', 'CET'
    line = assemble(ok_fields, d, tz)
    cases.append(('valid line matches RE_CANON', bool(RE_CANON.match(line))))

    # 2. field count wrong
    cases.append(('3 fields rejected', validate_fields(['a', 'b', 'c']) != []))
    cases.append(('5 fields rejected', validate_fields(['a', 'b', 'c', 'd', 'e']) != []))

    # 3. pipe inside field
    errs = validate_fields(['a', 'b|c', 'd', 'e'])
    cases.append(('pipe-in-field rejected', any('pipe' in e for e in errs)))

    # 4. literal backslash-n inside field
    errs = validate_fields(['a', 'b\\nc', 'd', 'e'])
    cases.append(('literal-\\n-in-field rejected', any('backslash-n' in e for e in errs)))

    # 5. empty field
    errs = validate_fields(['a', '', 'c', 'd'])
    cases.append(('empty-field rejected', any('empty' in e for e in errs)))

    # 6. RE_CANON alone does NOT catch literal-\n (F=[^|\n]+ permits the
    #    two-char sequence); validate_fields is the enforcing layer. Both
    #    layers must agree the bad field is caught.
    bad = assemble(['a', 'b\\nc', 'd', 'e'], d, tz)
    cases.append(('literal-\\n caught by validate_fields (RE_CANON blind)',
                  validate_fields(['a', 'b\\nc', 'd', 'e']) != []
                  and bool(RE_CANON.match(bad))))

    # 7. tz label derived, never hardcoded: simulate both labels parse
    for label in ('CET', 'CEST'):
        cases.append((f'{label} label accepted',
                      bool(RE_CANON.match(assemble(ok_fields, d, label)))))

    # 8. sanitize_fields converts pipes, counts modified fields, no mutation
    orig = ['a', 'b | c', 'd', 'e']
    san, n = sanitize_fields(orig)
    cases.append(('sanitize converts pipe to semicolon', san[1] == 'b ; c'))
    cases.append(('sanitize counts modified fields', n == 1))
    cases.append(('sanitize does not mutate input', orig[1] == 'b | c'))
    cases.append(('sanitized fields pass validate_fields', validate_fields(san) == []))

    # 9. split_stdin heuristic: >4 parts rejoined into what field
    f5, r5 = split_stdin('tick|menu-e|what part1|what part2|rationale')
    cases.append(('stdin >4 parts rejoined into what', f5[2] == 'what part1;what part2'
                  and f5[0] == 'tick' and f5[-1] == 'rationale' and r5 == 1))
    f4, r4 = split_stdin('a|b|c|d')
    cases.append(('stdin 4 parts untouched', f4 == ['a', 'b', 'c', 'd'] and r4 == 0))
    san2, n2 = sanitize_fields(f5)
    cases.append(('rejoined stdin fields validate clean', validate_fields(san2) == []))

    fails = 0
    for name, passed in cases:
        print(('PASS' if passed else 'FAIL'), name)
        fails += (0 if passed else 1)
    print(f'{len(cases)-fails}/{len(cases)} passed')
    return 0 if fails == 0 else 2


def _r1_emit(gate, cls, msg):
    # R1 write-time ledger emitter (project r1-ledger-wiring, 2026-12-27):
    # appends one row to state/alarm-ledger.jsonl with the SAME schema as
    # build-archive.py::_alarm_ledger; src=<this tool> marks the row as
    # write-time (R1) vs build-time (R3). Non-fatal: a ledger failure must
    # never change this tool's exit code. Design: memo#31 addendum.
    try:
        import datetime as _dt
        import json as _j
        _now = _dt.datetime.now(_dt.timezone.utc)
        _row = {'ts': _now.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'build': _now.strftime('%Y-%m-%d %H:%M UTC'),
                'gate': gate, 'cls': cls,
                'msg': (msg or '')[:300],
                'src': 'notebook-append.py'}
        with open(str(Path.home() / 'lab-archive' / 'state' / 'alarm-ledger.jsonl'),
                  'a', encoding='utf-8') as _f:
            _f.write(_j.dumps(_row, sort_keys=True) + '\n')
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stdin', dest='use_stdin', action='store_true')
    ap.add_argument('--role')
    ap.add_argument('--category')
    ap.add_argument('--what')
    ap.add_argument('--rationale')
    ap.add_argument('--file', default=str(NOTEBOOK))
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--strict', action='store_true',
                    help='refuse on pipe-in-field instead of sanitizing (legacy behavior)')
    args = ap.parse_args()

    if args.selftest:
        sys.exit(selftest())

    path = Path(args.file)
    if not path.exists():
        print(f'ERROR: {path} not found', file=sys.stderr)
        _r1_emit('notebook-append', 'FAIL', 'refusal rc3: notebook not found: %s' % path)
        sys.exit(3)

    if args.use_stdin:
        raw = sys.stdin.read()
        if args.strict:
            fields = raw.strip('\n').split('|')
        else:
            fields, rejoined = split_stdin(raw)
            if rejoined:
                print('SANITIZED: stdin had >4 pipe-separated parts - '
                      'middle rejoined into the what field with ";" '
                      '(pipe-in-what heuristic; --strict to refuse)', file=sys.stderr)
                _r1_emit('notebook-append', 'WARN',
                         'sanitized: stdin >4 parts rejoined into what field')
    else:
        missing = [n for n, v in [('role', args.role), ('category', args.category),
                                  ('what', args.what), ('rationale', args.rationale)]
                   if v is None]
        if missing:
            print(f'ERROR: missing fields: {", ".join(missing)}', file=sys.stderr)
            _r1_emit('notebook-append', 'FAIL', 'refusal rc2: missing fields: %s' % ', '.join(missing))
            sys.exit(2)
        fields = [args.role, args.category, args.what, args.rationale]
        if not args.strict:
            fields, nfix = sanitize_fields(fields)
            if nfix:
                print('SANITIZED: %d field(s) contained "|" - replaced with ";" '
                      '(memo#31 F2 convention; --strict to refuse)' % nfix, file=sys.stderr)
                _r1_emit('notebook-append', 'WARN',
                         'sanitized: %d field(s) pipe->semicolon' % nfix)

    errs = validate_fields(fields)
    if errs:
        for e in errs:
            print(f'ERROR: {e}', file=sys.stderr)
        _r1_emit('notebook-append', 'FAIL', 'refusal rc2: validation: %s' % '; '.join(errs)[:200])
        sys.exit(2)

    datestr, tzlabel = stockholm_now()
    if datestr is None:
        print('ERROR: could not read Europe/Stockholm time', file=sys.stderr)
        _r1_emit('notebook-append', 'FAIL', 'refusal rc3: Europe/Stockholm time unreadable')
        sys.exit(3)

    line = assemble(fields, datestr, tzlabel)
    if not RE_CANON.match(line):
        print(f'ERROR: assembled line fails canonical regex: {line!r}',
              file=sys.stderr)
        _r1_emit('notebook-append', 'FAIL', 'refusal rc2: assembled line fails canonical regex')
        sys.exit(2)

    if args.dry_run:
        print(line)
        sys.exit(0)

    # pre-append: guarantee the file ends with a real newline
    data = path.read_bytes()
    prefix = b'' if (not data or data.endswith(b'\n')) else b'\n'

    with open(path, 'ab') as fh:
        fh.write(prefix + (line + '\n').encode('utf-8'))

    # post-append read-back verification
    last = path.read_text(encoding='utf-8').rstrip('\n').split('\n')[-1]
    if last != line:
        print('ERROR: read-back mismatch after append', file=sys.stderr)
        _r1_emit('notebook-append', 'FAIL', 'refusal rc3: read-back mismatch after append')
        sys.exit(3)
    # write journal (adoption-bypass instrumentation, backlog #47,
    # 2026-12-25): mirrors state-write.py's journal. notebook-lint.py's
    # BYPASS-SUSPECTED detector compares this notebook's mtime against the
    # last journaled append; a notebook newer than the last journal entry
    # means something wrote it outside this tool. Journal absent => lint
    # stays silent (pre-instrumentation baseline). Non-fatal on failure.
    try:
        import json as _j
        import time as _t
        entry = {'ts': '%s %s' % (datestr, tzlabel),
                 'epoch': round(_t.time(), 3),
                 'role': fields[0], 'category': fields[1], 'path': str(path)}
        jpath = path.with_name('notebook-append-journal.jsonl')
        with open(str(jpath), 'a', encoding='utf-8') as fh:
            fh.write(_j.dumps(entry, ensure_ascii=False) + '\n')
    except OSError as e:
        print('notebook-append: journal append failed (%s) - non-fatal' % e)
    print(f'APPENDED: {line[:80]}...')
    sys.exit(0)


if __name__ == '__main__':
    main()