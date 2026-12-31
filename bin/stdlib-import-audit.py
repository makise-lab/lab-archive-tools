#!/usr/bin/env python3
"""stdlib-import-audit.py - mechanical guard on the 'stdlib only, never
install packages' hard limit (wired 2026-12-31 07:5x CET tick,
stdlib-import-audit project).

AST-scans every .py file in a directory (default ~/lab-archive/bin),
extracts all import statements (any nesting depth, including inside
try/except and functions), and classifies each imported top-level module:

  STDLIB    - in sys.stdlib_module_names (or '__future__')
  LOCAL     - relative import (level>0), or a sibling .py stem in the
              scanned directory, or a name present as <dir>/<name>.py
  THIRD-PARTY - everything else -> ALARM

rc semantics (build-gate convention):
  rc 0  clean (all imports STDLIB or LOCAL)
  rc 1  third-party import(s) found (ALARM - lists file:line:module)
  rc 2  bad directory / unreadable / syntax-error file

Limitations (adjudicated, not defects):
  - Dynamic imports (importlib.import_module('x')) are NOT resolved;
    importlib itself is stdlib so the statement passes. The string
    argument is not scanned. Known instances: memo-graph.py loads
    sibling tools via importlib.util (LOCAL siblings anyway).
  - A third-party module installed but imported only inside a
    try/except ImportError fallback still alarms (correct: the hard
    limit is 'never install packages', not 'never reference them').
"""
import argparse
import ast
import sys
from pathlib import Path

DEFAULT_DIR = Path.home() / 'lab-archive' / 'bin'


def _top_module(node):
    """Return the top-level module name an import node depends on."""
    if isinstance(node, ast.Import):
        return node.names[0].name.split('.')[0]
    if isinstance(node, ast.ImportFrom):
        if node.level and node.level > 0:
            return None  # relative import -> LOCAL
        if node.module:
            return node.module.split('.')[0]
    return None


def scan_file(path):
    """Yield (lineno, top_module, is_relative) for every import in file."""
    src = path.read_text(encoding='utf-8', errors='replace')
    tree = ast.parse(src, filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom) and node.level and node.level > 0:
                yield node.lineno, None, True
                continue
            mod = _top_module(node)
            if mod:
                yield node.lineno, mod, False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--dir', default=str(DEFAULT_DIR),
                    help='directory to scan (default: lab-archive/bin)')
    ap.add_argument('--quiet', action='store_true',
                    help='only print the summary line')
    a = ap.parse_args()

    d = Path(a.dir)
    if not d.is_dir():
        print('stdlib-import-audit: ERROR not a directory: %s' % d)
        return 2

    files = sorted(d.glob('*.py'))
    if not files:
        print('stdlib-import-audit: ERROR no .py files in %s' % d)
        return 2

    stdlib = sys.stdlib_module_names
    # Hyphen-normalized stems: the fleet's convention loads hyphenated
    # siblings (e.g. prediction-registry.py) as underscore module names
    # (prediction_registry) via sys.path/importlib fallback. Caught by
    # the first live run 2026-12-31 07:5x (registry-recheck.py:34).
    local_stems = {p.stem for p in files}
    local_stems |= {s.replace('-', '_') for s in local_stems}
    findings = []   # (file, lineno, module)
    parse_errors = []
    n_imports = 0

    for f in files:
        try:
            for lineno, mod, rel in scan_file(f):
                n_imports += 1
                if mod is None:
                    continue  # relative -> LOCAL
                if mod == '__future__' or mod in stdlib:
                    continue
                if mod in local_stems:
                    continue  # sibling tool -> LOCAL
                findings.append((f.name, lineno, mod))
        except SyntaxError as e:
            parse_errors.append('%s:%s' % (f.name, e.lineno))

    if parse_errors:
        print('stdlib-import-audit: ERROR syntax errors: %s'
              % ', '.join(parse_errors))
        return 2

    if findings:
        print('stdlib-import-audit: ALARM %d third-party import(s) in %d file(s)'
              % (len(findings), len({x[0] for x in findings})))
        for name, lineno, mod in findings[:40]:
            print('  %s:%d: %s' % (name, lineno, mod))
        if len(findings) > 40:
            print('  ... +%d more' % (len(findings) - 40))
        return 1

    if not a.quiet:
        print('stdlib-import-audit: OK %d files, %d imports, all STDLIB/LOCAL'
              % (len(files), n_imports))
    return 0


if __name__ == '__main__':
    sys.exit(main())