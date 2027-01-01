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
  3. (removed 2026-12-22: the sweden-vuln-map project was dissolved at
     user request - Pages builder/index payload checks no longer apply)
  4. mirror unpushed commits (@{u}..HEAD)  -> UNPUSHED
  5. mirror last-commit age > --stale-hours (default 96) -> STALE only
     when content findings exist; if content is clean + unpushed=0 the
     result is 'idle-clean' (STALE-on-quiet fix, gate-fp-audit step 2)
data/ is excluded by design: aggregates.jsonl is regenerated every
build, so transient mirror drift there is expected, not a defect.

Exit codes: 0 = clean; 1 = drift/stale/unpushed detected.
The build wires this as a NON-FATAL informational line (same pattern as
citation-format / prediction-registry / source-concentration).

2026-12-26 14:0x CET tick fix: REGEN-TRANSIENT class. field-coverage.py
regenerates proposals/field-coverage-2026-12-17.md with a fresh header
timestamp every hourly build, so byte-compare vs the mirror flags DRIFTED
hourly - the same 'transient drift is expected' situation data/ exclusions
document. A diff confined to lines that differ ONLY in a
YYYY-MM-DD HH:MM stamp is classified REGEN-TRANSIENT (info line, counted
matched, rc-neutral). Genuine content drift still classifies DRIFTED.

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
# 2026-12-26 13:2x CET tick: added .json to proposals - the R1 sidecar
# JSON (actor-roles-draft) drifted 40->49 roles at the 13:03 sidecar-
# drift-refresh milestone while the gate only watched .md/.py, so the
# drift was invisible to the hourly build line. Lesson: every file class
# a milestone ships must be in CHECK_DIRS, not just the prose class.
CHECK_DIRS = [
    ('bin', 'bin', '.py'),
    ('proposals', 'proposals', '.md'),
    ('proposals', 'proposals', '.json'),
    # 2027-01-01 14:1x CET tick (hook-verdicts mirror-drift catch): the
    # mirror keeps a MILESTONE-ARTIFACT subset of state/*.json (142 files
    # of 187 live). 28d2b1e (13:32 CET) shipped a hook-verdicts.py flip;
    # the regenerated state/hook-verdicts.json was never re-mirrored and
    # the gate stayed silent because state/ was unwatched. Rule for
    # state files present in BOTH trees: bytes equal -> matched; bytes
    # differ AND live mtime is newer than the mirror's last commit
    # touching that path -> STALE-STATE (a milestone shipped after the
    # mirror copy); otherwise (mirror copy is at least as new) the diff
    # is hourly regen churn -> REGEN-TRANSIENT, rc-neutral. Live-only
    # state files are NOT findings by design (the subset is intentional).
    ('state', 'state', '.json', 'statetime'),
    # 2026-12-31 06:4x CET (mirror-drift-scan residual): the repo keeps
    # ROOT-LEVEL COPIES of tools (mirror rule: root + bin copies). The
    # root copies sat ungated since ~12-24 and 18 had silently drifted
    # from live bin/ by 12-31. lsub=bin msub='' compares live bin/*.py
    # against the repo root. 4th field 'rootopt': root copies are an
    # OPT-IN subset - a live tool with no root copy is informational
    # (NO-ROOT-COPY), not a MISSING-IN-MIRROR finding; DRIFTED (both
    # exist, bytes differ) and ORPHAN (root copy, no live counterpart)
    # remain findings.
    ('bin', '', '.py', 'rootopt'),
]


def git(*args):
    r = subprocess.run(['git', '-C', str(MIRROR)] + list(args),
                       capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


# 2026-12-26 14:0x CET: REGEN-TRANSIENT classifier. True when two texts
# differ ONLY in lines whose difference is confined to a date-time stamp
# (YYYY-MM-DD HH:MM or YYYY-MM-DD). Regenerated reports (field-coverage.py
# header, future similar tools) flip their stamp every build; that is
# expected churn, not mirror staleness. A stamp-equal-but-content-different
# pair returns False and classifies DRIFTED as before.
_STAMP_RE = re.compile(r'\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?')


def _stamp_norm(line):
    return _STAMP_RE.sub('<TS>', line)


def regen_only(lb, mb):
    try:
        la = lb.decode('utf-8', 'replace').splitlines()
        lb2 = mb.decode('utf-8', 'replace').splitlines()
    except Exception:
        return False
    if len(la) != len(lb2):
        return False
    diff = [i for i in range(len(la)) if la[i] != lb2[i]]
    if not diff:
        return False  # identical bytes handled by caller
    return all(_stamp_norm(la[i]) == _stamp_norm(lb2[i]) for i in diff)


def _state_stale(lp, mp, name, lsub):
    """True when the LIVE state file is newer than the mirror's last
    commit touching that path - i.e. a milestone shipped after the mirror
    copy was synced and the json was never re-mirrored. False when the
    mirror commit is at least as new (diff = regen churn) or when git
    cannot answer (fail-open: churn assumption, no false alarm)."""
    try:
        rc, out, _ = git('log', '-1', '--format=%ct', '--',
                         '%s/%s' % (lsub, name))
        if rc != 0 or not out:
            return False  # never committed: live-only churn, fail-open
        commit_ct = int(out)
        return lp.stat().st_mtime > commit_ct + 1
    except (OSError, ValueError):
        return False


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
    regen = []             # REGEN-TRANSIENT paths (info, rc-neutral)
    per_dir = {}
    for entry in CHECK_DIRS:
        lsub, msub, suffix = entry[:3]
        rootopt = len(entry) > 3 and entry[3] == 'rootopt'
        statetime = len(entry) > 3 and entry[3] == 'statetime'
        live_dir = LIVE / lsub
        mir_dir = MIRROR / msub
        if not live_dir.is_dir():
            continue
        live_files = sorted(p.name for p in live_dir.iterdir()
                            if p.suffix == suffix and p.is_file())
        matched = 0
        no_copy = []
        for name in live_files:
            lp = live_dir / name
            mp = mir_dir / name
            if not mp.exists():
                if rootopt:
                    # opt-in subset: no root copy is expected, not a defect
                    no_copy.append(name)
                elif statetime:
                    # intentional milestone subset: live-only is normal
                    no_copy.append(name)
                else:
                    findings.append(('MISSING-IN-MIRROR', '%s/%s' % (lsub, name)))
            else:
                try:
                    lb = lp.read_bytes()
                    mb = mp.read_bytes()
                    if lb == mb:
                        matched += 1
                    elif regen_only(lb, mb):
                        # 2026-12-26 fix: diff confined to YYYY-MM-DD HH:MM
                        # stamps = regenerated file (e.g. field-coverage.py
                        # rewrites its header timestamp every hourly build).
                        # Expected transient, not a defect - same principle
                        # as the data/ exclusions above.
                        matched += 1
                        regen.append('%s/%s' % (lsub, name))
                    elif statetime and _state_stale(lp, mp, name, lsub):
                        findings.append(('STALE-STATE', '%s/%s' % (lsub, name)))
                    elif statetime:
                        # mirror copy is at least as new as live: the diff
                        # is hourly regen churn (counters/timestamps), not
                        # a missed milestone ship.
                        matched += 1
                        regen.append('%s/%s' % (lsub, name))
                    else:
                        findings.append(('DRIFTED', '%s/%s' % (lsub, name)))
                except OSError as e:
                    findings.append(('UNREADABLE', '%s/%s (%s)' % (lsub, name, e)))
        # mirror files with no live counterpart (informational)
        if mir_dir.is_dir() and not statetime:
            mir_files = {p.name for p in mir_dir.iterdir()
                         if p.suffix == suffix and p.is_file()}
            for name in sorted(mir_files - set(live_files)):
                findings.append(('ORPHAN-IN-MIRROR', '%s/%s' % (msub, name)))
        # key must be suffix-qualified: two CHECK_DIRS entries can share
        # one lsub (proposals .md + .json since 2026-12-26); a bare lsub
        # key let the second entry clobber the first in the summary.
        # 2026-12-31: also msub-qualified - ('bin','bin','.py') and
        # ('bin','','.py') (root copies) would otherwise both key 'bin.py'.
        _k = '%s%s%s' % (lsub,
                         '' if msub == lsub else '-' + (msub or 'root'),
                         suffix)
        _d = {'live': len(live_files), 'matched': matched}
        if rootopt and no_copy:
            _d['no_root_copy'] = len(no_copy)
        per_dir[_k] = _d

    # ---- Pages repo (sweden-vuln-map): dissolved 2026-12-22, checks removed
    # (builder byte-compare + index feed-payload compare are gone with it)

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
                          'regen_transient': regen,
                          'findings': [{'class': c, 'path': p}
                                       for c, p in findings]},
                         indent=1))
    else:
        for p in regen:
            print('mirror-freshness: REGEN-TRANSIENT %s '
                  '(stamp-only diff vs mirror; regenerated file, expected)' % p)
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