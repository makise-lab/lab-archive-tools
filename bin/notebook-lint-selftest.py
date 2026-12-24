#!/usr/bin/env python3
"""notebook-lint-selftest.py — persistent regression suite for notebook-lint.py.

Origin: project notebook-lint-selftest (2026-12-23 16:2x tick). notebook-lint
absorbed 4 writer/instrument blind-spot classes on 2026-12-23 alone
(extra-pipe, midline-concat, dup-date, quote-FP); each fix was verified with
ad-hoc synthetic regressions that were then discarded. A 5th regression would
be invisible without a persistent suite. This tool pins every documented
classification class as a fixture with an expected label, plus the two
quote-aware counter regressions (quoted template must NOT alarm; true concat
after an apostrophe must still alarm).

Usage:
  notebook-lint-selftest.py            # fixture suite + live-notebook sanity scan
  notebook-lint-selftest.py --fixtures # fixture suite only

Exit: 0 = all fixtures pass; 1 = mismatch (details on stdout).
Stdlib only. Read-only (never writes the notebook or baseline state).
"""
import argparse
import importlib.util
import sys
from pathlib import Path

HOME = Path.home()
LINT = HOME / 'lab-archive' / 'bin' / 'notebook-lint.py'
NOTEBOOK = HOME / 'lab-notebook.md'

# Load notebook-lint.py (hyphenated filename -> importlib)
spec = importlib.util.spec_from_file_location('notebook_lint', LINT)
nl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nl)

# (name, line, expected_class). Every documented class + the regression
# classes from the 2026-12-23 blind-spot fixes.
FIXTURES = [
    ('canon',
     '2026-12-23 16:15 CET | tick | menu-e | advance the instrument | rationale text',
     'canon'),
    ('canon-bullet',
     '- 2026-12-23 16:15 CET | tick | menu-e | advance the instrument | rationale text',
     'canon-bullet'),
    ('legacy-4',
     '2026-12-23 16:15 CET | menu-e | advance the instrument | rationale text',
     'legacy-4'),
    ('legacy-4-bullet',
     '- 2026-12-23 16:15 CET | menu-e | advance the instrument | rationale text',
     'legacy-4-bullet'),
    ('tz-variant',
     '2026-12-23 15:15 UTC | tick | menu-e | advance the instrument | rationale text',
     'tz-variant'),
    ('approx-time',
     '2026-12-23 16:1x CET | tick | menu-e | advance the instrument | rationale text',
     'approx-time'),
    ('typo-minute',
     '2026-12-23 04:332 CET | tick | menu-e | advance the instrument | rationale text',
     'typo-minute'),
    ('extra-pipe',
     '2026-12-23 16:15 CET | tick | menu-e | split part one | split part two | rationale text',
     'extra-pipe'),
    ('loose-seconds',
     '2026-12-23 16:15:30 CET | tick | menu-e | advance the instrument | rationale text',
     'loose'),
    ('role-drift',
     '2026-12-23 16:15 CET | policy | menu-e | something happened | rationale text',
     'role-drift'),
    ('concat-midline',
     '2026-12-23 16:15 CET | tick | menu-e | first record ran to completion'
     '2026-12-23 16:20 CET | tick | menu-e | second record | rationale text',
     'concat'),
    ('concat-dup-date',
     '2026-12-23 2026-12-23 12:47 CET | tick | menu-e | advance the instrument | rationale text',
     'concat'),
    # literal-escape concat class (2026-12-24, literal-esc-concat-repair):
    # writer emitted backslash-n as two characters instead of a newline.
    # The line-894 shape: tz-less second record (would be absorbed as
    # extra-pipe without the dedicated rule) + tz-labelled second record.
    ('literal-esc-concat-tzless-second',
     '2026-12-21 14:33 CET | tick | menu-e | first record ran to completion'
     '\\n2026-12-21 14:36 | dashboard-tier3-watchlist-notify | second record | rationale text',
     'concat'),
    ('literal-esc-concat-tz-second',
     '2026-12-24 06:31 CET | tick | menu-e | first record ran to completion'
     '\\n2026-12-24 06:47 CET | tick | menu-e | second record | rationale text',
     'concat'),
    # negative controls: trailing backslash-n artifact and a quoted template
    # are cosmetic/content, NOT concats. (The quoted-template opener must be
    # digit-following per the _quote_spans heuristic, so the quoted content
    # starts with a date.)
    ('literal-esc-trailing-cosmetic',
     '2026-12-23 16:15 CET | tick | menu-e | some record with trailing artifact\\n'
     ' | rationale text',
     'canon'),
    ('literal-esc-quoted-template',
     "2026-12-23 16:15 CET | tick | menu-e | the writer quoted"
     " '2026 template\\n2026-12-24 06:00 CET' as content | rationale text",
     'canon'),
    # quote-FP regressions (2026-12-23 15:1x fix):
    ('quote-fp-canon',
     "2026-12-23 14:31 CET | tick | menu-e | memo quoted '2026-12-23 15:02 CET' timestamp"
     ' | rationale text',
     'canon'),
    ('apostrophe-no-span',
     "2026-12-23 14:31 CET | tick | menu-e | the gate's own baseline absorbed it"
     ' | rationale text',
     'canon'),
    ('concat-after-apostrophe',
     "2026-12-23 16:15 CET | tick | menu-e | the gate's baseline absorbed it silently"
     '2026-12-23 16:20 CET | tick | menu-e | second record | rationale text',
     'concat'),
    # the real line-1038 class: quoted template WITH a pipe inside the quote.
    # Re-pinned 2026-12-24 (backlog #39 re-canonical-quote-awareness): the
    # quoted pipe is content, not a separator -> 4 unquoted pipes < 5 ->
    # 'loose' per its docstring ('internal | inside a field'), not
    # extra-pipe. No alarm impact (both classes no-alarm); this fixture now
    # pins the corrected distribution split.
    ('quote-fp-extra-pipe-sibling',
     "2026-12-23 13:47 CET | tick | menu-e | dup-date writer bug"
     " ('2026-12-23 2026-12-23 12:47 CET |') absorbed silently | rationale text",
     'loose'),
    # true field split STILL extra-pipe when the line also carries a quoted
    # pipe (5 unquoted separators >= 5) and a prose apostrophe that must not
    # open a span (backlog #39 regression, 2026-12-24).
    ('extra-pipe-with-quoted-pipe',
     "2026-12-23 16:15 CET | tick | menu-e | split one | split two"
     " | the gate's quote '2026 template|pipe' | extra field",
     'extra-pipe'),
    ('prose',
     'This is a prose line with no date prefix at all.',
     'prose'),
    ('other-no-tz',
     '2026-12-23 | tick | menu-e | missing time and tz label entirely | rationale text',
     'other'),
]


def run_fixtures():
    fails = 0
    for name, line, expected in FIXTURES:
        got, _ = nl.classify(line)
        ok = got == expected
        if not ok:
            fails += 1
            print(f'FAIL {name}: expected {expected!r}, got {got!r}')
            print(f'     line: {line[:120]}')
        else:
            print(f'ok   {name} -> {got}')
    return fails


def run_notebook_sanity():
    """Live scan of the real notebook: distribution only (no alarm semantics;
    delta-alarming lives in notebook-lint.py main())."""
    if not NOTEBOOK.exists():
        print(f'notebook sanity: {NOTEBOOK} not found, skipped')
        return 0
    counts, _, _, _ = nl.scan(NOTEBOOK)
    total = sum(counts.values())
    print(f'notebook sanity: {total} lines classified, distribution:')
    for k in sorted(counts):
        if counts[k]:
            print(f'  {k}: {counts[k]}')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fixtures', action='store_true',
                    help='fixture suite only (skip live-notebook scan)')
    args = ap.parse_args()
    fails = run_fixtures()
    if not args.fixtures:
        run_notebook_sanity()
    n = len(FIXTURES)
    if fails:
        print(f'\nSELFTEST FAIL: {fails}/{n} fixtures mismatched')
        return 1
    print(f'\nSELFTEST PASS: {n}/{n} fixtures classified as expected')
    return 0


if __name__ == '__main__':
    sys.exit(main())