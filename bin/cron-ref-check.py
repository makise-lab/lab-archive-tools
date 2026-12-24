#!/usr/bin/env python3
"""cron-ref-check.py - verify that path references inside cron job prompts resolve.

Failure mode addressed: the 2026-12-17 hermes->makise rename broke
/home/hermes paths; nothing checked whether cron prompts still pointed at
files that exist. This check extracts /home/... and ~/... path references
from every job prompt in jobs.json and reports missing ones.

Volatile-by-design references are allowlisted:
  - scratch template paths (contain '<' placeholders or end in '-')
  - lab-autonomy/paused-until.txt (exists only while paused)

Read-only. Exit 0 = all references resolve (or are allowlisted);
exit 1 = at least one missing reference. Warn-only when wired into build.
"""
import json
import os
import re
import sys

JOBS = '/home/makise/.hermes/cron/jobs.json'
PATH_RE = re.compile(r'(?:/home/(?:hermes|makise)|~/)[\w./<-]+')

ALLOWLIST_SUBSTR = (
    'cache/scratch/',          # ephemeral by design
    'paused-until.txt',        # optional pause file
)


def norm(p):
    p = p.replace('~', '/home/makise').rstrip('.,;:')
    return p


def main():
    # Hook (gate-canary-suite step 3): --jobs PATH overrides the live jobs
    # file for fixture drills; default unchanged. Additive, read-only.
    jobs_path = JOBS
    if '--jobs' in sys.argv:
        jobs_path = sys.argv[sys.argv.index('--jobs') + 1]
    with open(jobs_path) as f:
        jobs = json.load(f)
    jl = jobs if isinstance(jobs, list) else jobs.get('jobs', [])
    refs = {}
    for j in jl:
        p = j.get('prompt') or j.get('body') or ''
        jid = str(j.get('id', '?'))[:12]
        for m in PATH_RE.findall(p):
            refs.setdefault(norm(m), set()).add(jid)
    missing = []
    checked = 0
    for r in sorted(refs):
        if any(a in r for a in ALLOWLIST_SUBSTR):
            continue
        if '<' in r or '>' in r:   # template placeholders like <name>
            continue
        checked += 1
        if not os.path.exists(r):
            missing.append((r, sorted(refs[r])))
    if missing:
        print(f'cron-ref-check: {len(missing)} MISSING of {checked} checked:')
        for r, js in missing:
            print(f'  MISSING {r} <- {",".join(js)}')
        return 1
    print(f'cron-ref-check: {checked} path refs resolve, 0 missing '
          f'({len(refs)} total distinct, allowlisted skipped)')
    return 0


if __name__ == '__main__':
    sys.exit(main())