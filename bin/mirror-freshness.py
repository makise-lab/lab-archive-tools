#!/usr/bin/env python3
"""mirror-freshness.py - observability gate for the lab-archive-tools mirror.

User directive 2026-12-21: the mirror repo
/home/makise/github-staging/lab-archive-tools must be synced (copy live
files, commit, push) after each milestone that ships something. It sat
4 days stale before that directive; this instrument makes the process
observable at every hourly build so staleness cannot recur silently.

Checks:
  1. live bin/*.py  vs mirror bin/<name>   -> MISSING-IN-MIRROR / DRIFTED
  2. live proposals/*.md vs mirror copy    -> same classes
  3. live build-dashboard.py + site/dashboard.html feed payload vs the
     sweden-vuln-map Pages repo copies (builder byte-compare; index
     payload-compare tolerating timestamp-only churn)
  4. mirror unpushed commits (@{u}..HEAD)  -> UNPUSHED
  5. mirror last-commit age > --stale-hours (default 96) -> STALE only
     when content findings exist; if content is clean + unpushed=0 the
     result is 'idle-clean' (STALE-on-quiet fix, gate-fp-audit step 2)
data/ is excluded by design: aggregates.jsonl is regenerated every
build, so transient mirror drift there is expected, not a defect.

Exit codes: 0 = clean; 1 = drift/stale/unpushed detected.
The build wires this as a NON-FATAL informational line (same pattern as
citation-format / prediction-registry / source-concentration).

Usage: mirror-freshness.py [--stale-hours N] [--json]
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HOME = Path(os.environ.get('HOME', '/home/makise'))
LIVE = HOME / 'lab-archive'
MIRROR = HOME / 'github-staging' / 'lab-archive-tools'

# (live subdir, mirror subdir, file suffix)
CHECK_DIRS = [
    ('bin', 'bin', '.py'),
    ('proposals', 'proposals', '.md'),
]


def git(*args):
    r = subprocess.run(['git', '-C', str(MIRROR)] + list(args),
                       capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def main():
    stale_hours = 96
    as_json = '--json' in sys.argv
    if '--stale-hours' in sys.argv:
        try:
            stale_hours = int(sys.argv[sys.argv.index('--stale-hours') + 1])
        except (ValueError, IndexError):
            print('mirror-freshness: bad --stale-hours value')
            return 1

    if not MIRROR.is_dir():
        print('mirror-freshness: WARN mirror repo missing at %s' % MIRROR)
        return 1

    findings = []          # list of (class, path)
    per_dir = {}
    for lsub, msub, suffix in CHECK_DIRS:
        live_dir = LIVE / lsub
        mir_dir = MIRROR / msub
        if not live_dir.is_dir():
            continue
        live_files = sorted(p.name for p in live_dir.iterdir()
                            if p.suffix == suffix and p.is_file())
        matched = 0
        for name in live_files:
            lp = live_dir / name
            mp = mir_dir / name
            if not mp.exists():
                findings.append(('MISSING-IN-MIRROR', '%s/%s' % (lsub, name)))
            else:
                try:
                    if lp.read_bytes() == mp.read_bytes():
                        matched += 1
                    else:
                        findings.append(('DRIFTED', '%s/%s' % (lsub, name)))
                except OSError as e:
                    findings.append(('UNREADABLE', '%s/%s (%s)' % (lsub, name, e)))
        # mirror files with no live counterpart (informational)
        if mir_dir.is_dir():
            mir_files = {p.name for p in mir_dir.iterdir()
                         if p.suffix == suffix and p.is_file()}
            for name in sorted(mir_files - set(live_files)):
                findings.append(('ORPHAN-IN-MIRROR', '%s/%s' % (msub, name)))
        per_dir[lsub] = {'live': len(live_files), 'matched': matched}

    # ---- Pages repo (sweden-vuln-map): builder copy + index payload
    PAGES = HOME / 'github-staging' / 'sweden-vuln-map'
    live_builder = LIVE / 'bin' / 'build-dashboard.py'
    pages_builder = PAGES / 'bin' / 'build-dashboard.py'
    if PAGES.is_dir():
        if pages_builder.exists() and live_builder.exists():
            try:
                if live_builder.read_bytes() != pages_builder.read_bytes():
                    findings.append(('PAGES-BUILDER-DRIFTED',
                                     'bin/build-dashboard.py'))
            except OSError as e:
                findings.append(('UNREADABLE',
                                 'pages builder (%s)' % e))
        elif not pages_builder.exists():
            findings.append(('PAGES-BUILDER-MISSING', 'bin/build-dashboard.py'))
    # index.html feed payload vs live dashboard.html feed payload
    # (payload-compare tolerates timestamp-only churn by design)
    def feed_payload(path):
        try:
            txt = path.read_text(encoding='utf-8')
        except OSError:
            return None
        m = re.search(r'<script type="application/json" id="feed-data">(.*?)'
                      r'</script>', txt, re.S)
        if not m:
            return None
        try:
            payload = json.loads(m.group(1).replace('\\u003c', '<'))
        except ValueError:
            return 'PARSE-ERR'
        # Timestamp-only churn tolerated (fix 2026-12-22): 'generated'
        # updates on EVERY hourly local build, while the Pages push is
        # data-gated, so the stamp legitimately lags until the next data
        # change. Comparing it flagged false PAGES-INDEX-DRIFTED (caught
        # 03:3x CET tick; only diff was the generated stamp).
        if isinstance(payload, dict):
            payload.pop('generated', None)
        return payload
    live_dash = LIVE / 'site' / 'dashboard.html'
    pages_index = PAGES / 'index.html'
    if PAGES.is_dir() and pages_index.exists() and live_dash.exists():
        a, b = feed_payload(live_dash), feed_payload(pages_index)
        if a is not None and b is not None and a != b:
            findings.append(('PAGES-INDEX-DRIFTED',
                             'index.html feed payload differs from '
                             'site/dashboard.html'))

    # unpushed commits
    unpushed = []
    rc, out, _ = git('log', '--oneline', '@{u}..HEAD')
    if rc == 0 and out:
        unpushed = out.splitlines()
    elif rc != 0:
        findings.append(('NO-UPSTREAM', 'git log @{u}..HEAD failed'))
    if unpushed:
        findings.append(('UNPUSHED', '%d commit(s): %s'
                         % (len(unpushed), unpushed[0][:60])))

    # staleness
    age_h = None
    rc, out, _ = git('log', '-1', '--format=%ct')
    if rc == 0 and out:
        try:
            age_h = round((time.time() - int(out)) / 3600.0, 1)
        except ValueError:
            pass
    # STALE-on-quiet fix (gate-fp-audit step 2, 2026-12-22): age alone
    # is only a defect when there is something to sync. If every content
    # check matched and unpushed == 0 (findings empty at this point),
    # the mirror is simply idle between milestones - Pages/mirror pushes
    # are data-gated by design, so quiet days legitimately age past the
    # threshold. Suppress STALE and report 'idle-clean' instead. When any
    # content finding exists, STALE fires exactly as before.
    idle_clean = False
    if age_h is not None and age_h > stale_hours:
        if findings:
            findings.append(('STALE', 'last commit %.1fh ago > %dh threshold'
                             % (age_h, stale_hours)))
        else:
            idle_clean = True

    total_live = sum(v['live'] for v in per_dir.values())
    total_match = sum(v['matched'] for v in per_dir.values())
    summary = ('%s matched (%s), %d unpushed, last commit %s' % (
        total_match,
        ', '.join('%s %d/%d' % (k, v['matched'], v['live'])
                  for k, v in per_dir.items()),
        len(unpushed),
        ('%.1fh ago' % age_h) if age_h is not None else 'unknown'))

    if as_json:
        print(json.dumps({'summary': summary, 'per_dir': per_dir,
                          'unpushed': len(unpushed),
                          'age_hours': age_h, 'idle_clean': idle_clean,
                          'findings': [{'class': c, 'path': p}
                                       for c, p in findings]},
                         indent=1))
    else:
        if findings:
            for c, p in findings:
                print('mirror-freshness: %s %s' % (c, p))
            print('mirror-freshness: DRIFT DETECTED - %s' % summary)
        elif idle_clean:
            print('mirror-freshness: idle-clean - %s '
                  '(age %.1fh > %dh but nothing to sync; STALE suppressed '
                  'per gate-fp-audit 2026-12-22)'
                  % (summary, age_h, stale_hours))
        else:
            print('mirror-freshness: clean - %s' % summary)
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())