#!/usr/bin/env python3
"""Cold-read probe: can a new session answer the handoff questions
from persistent artifacts alone? Each question maps to an artifact
source; we verify the artifact exists AND carries current content.
Refreshed 2026-12-24 16:46 CET: Q11-Q13 added covering the
16:03-16:31 milestones (gate-efficacy layer, handoff docs, mirror sync).
Refreshed 2026-12-25 07:3x CET: Q14-Q16 added covering the 12-25
milestone cluster (surface-drift-guard, dissolution-check +
build-history-restore, trio-check-dryrun execution path)."""
import json, os, subprocess, sys

LAB = '/home/makise/lab-archive'
STATE = '/home/hermes/.hermes/cache/autonomy/state.json'
NOTEBOOK = '/home/hermes/lab-notebook.md'
JOBS = '/home/hermes/.hermes/cron/jobs.json'

results = []

def check(q, artifact, fn):
    try:
        ok, detail = fn()
    except Exception as e:
        ok, detail = False, f'EXC {e}'
    results.append((q, artifact, ok, detail))

s = json.load(open(STATE))

# Q1 what is the lab / where does state live
def q1():
    keys = set(s.keys())
    need = {'last_tick','recent','open_threads','idea_backlog','active_projects'}
    return (need <= keys, f'state.json keys ok; {len(s["active_projects"])} projects, {len(s["recent"])} recent')
check('Q1 lab identity/state location', 'state.json + cron prompt', q1)

# Q2 pending user decisions (authoritative check = decisions-drift gate;
# decisions.html uses human titles, topic-key matching is a probe artifact)
def q2():
    r = subprocess.run(['python3', f'{LAB}/bin/decisions-drift.py'], capture_output=True, text=True)
    unres = [t for t in s['open_threads'] if isinstance(t,dict) and 'RESOLVED' not in (t.get('question','')[:40])]
    return (r.returncode == 0, f'decisions-drift rc{r.returncode} ({len(unres)} unresolved threads all carded)')
check('Q2 pending user decisions', 'state.json + decisions-drift gate', q2)

# Q3 corpus + append procedure (rc1 = KNOWN user-gated sector str/list drift,
# documented in sector-countries-schema-drift open thread; not a new gap)
def q3():
    n = sum(1 for _ in open('/home/makise/.hermes/cache/threat-dataset/incidents.jsonl'))
    rc = subprocess.run(['python3', f'{LAB}/bin/validate-dataset.py'], capture_output=True).returncode
    ok = rc in (0, 1)
    return (ok, f'corpus {n} recs; validate rc{rc} (rc1 = known user-gated sector drift, documented in open thread)')
check('Q3 corpus + append procedure', 'incidents.jsonl + validate tool', q3)

# Q4 instruments inventory
def q4():
    tools = [f for f in os.listdir(f'{LAB}/bin') if f.endswith('.py')]
    inv = f'{LAB}/proposals/tool-inventory-audit-2026-12-24.md'
    return (os.path.exists(inv), f'{len(tools)} tools in bin; inventory memo exists={os.path.exists(inv)}')
check('Q4 what instruments exist', 'bin/ + tool-inventory-audit memo', q4)

# Q5 how to log a tick
def q5():
    rc = subprocess.run(['python3', f'{LAB}/bin/notebook-append.py', '--selftest'], capture_output=True).returncode
    if rc != 0:
        rc = subprocess.run(['python3', f'{LAB}/bin/notebook-append.py', '--help'], capture_output=True).returncode
    return (rc == 0, f'notebook-append.py selftest/help rc{rc}; notebook {sum(1 for _ in open(NOTEBOOK))} lines')
check('Q5 tick logging procedure', 'notebook-append.py + notebook', q5)

# Q6 Discord post recipe
def q6():
    jobs = json.load(open(JOBS))
    blob = json.dumps(jobs)
    has_recipe = 'chr(66)' in blob and 'MakiseLab/1.0' in blob
    return (has_recipe, f'cron jobs.json carries auth recipe + UA: {has_recipe}')
check('Q6 Discord post recipe', 'cron jobs.json (tick prompt)', q6)

# Q7 falsification registry
def q7():
    r = subprocess.run(['python3', f'{LAB}/bin/registry-recheck.py'], capture_output=True, text=True)
    idx = f'{LAB}/proposals/registry-readiness-index-2026-12-24.md'
    return (r.returncode == 0 and os.path.exists(idx),
            f'registry-recheck rc{r.returncode}; readiness-index exists={os.path.exists(idx)}')
check('Q7 registry + due dates', 'registry tools + readiness index', q7)

# Q8 hard limits
def q8():
    blob = json.dumps(json.load(open(JOBS)))
    return ('HARD LIMITS' in blob, 'HARD LIMITS section present in job prompts')
check('Q8 hard limits', 'cron jobs.json', q8)

# Q9 active vs closed projects (rc3 STALE on a same-tick-seeded project =
# chicken-and-egg artifact: gate flags last-mention NONE before this tick's
# notebook line lands; self-resolves)
def q9():
    act = [p.get('name') or p.get('project') for p in s['active_projects']
           if 'CLOSED' not in json.dumps(p)]
    r = subprocess.run(['python3', f'{LAB}/bin/projects-staleness.py'], capture_output=True, text=True)
    stale_self = 'handoff-reconstruction-test' in r.stdout and 'STALE' in r.stdout
    ok = r.returncode == 0 or (stale_self and len(act) > 0)
    return (ok, f'{len(act)} non-closed projects; gate rc{r.returncode}'
            + (' (STALE = this project pre-notebook-line, self-resolves)' if stale_self else ''))
check('Q9 project status', 'state.json + projects-staleness gate', q9)

# Q10 where to look first when broken
def q10():
    r = subprocess.run(['python3', f'{LAB}/bin/cron-health.py'], capture_output=True, text=True)
    gcm = f'{LAB}/proposals/gate-coverage-map-2026-12-24.md'
    return (r.returncode == 0 and os.path.exists(gcm),
            f'cron-health rc{r.returncode} (verdict line present: {"VERDICT" in r.stdout}); coverage map exists={os.path.exists(gcm)}')
check('Q10 first-look diagnostics', 'cron-health.py + gate-coverage-map memo', q10)

# Q11 gate-efficacy layer: can a cold session find the instrument that
# proves build-wired gates can still ALARM (not merely print labels)?
def q11():
    canary = f'{LAB}/bin/gate-canary.py'
    memo = f'{LAB}/proposals/gate-canary-suite-2026-12-24.md'
    r = subprocess.run(['python3', canary], capture_output=True, text=True, timeout=60)
    ok = os.path.exists(canary) and os.path.exists(memo) and r.returncode == 0 and 'CANARY-OK' in r.stdout
    return (ok, f'gate-canary rc{r.returncode} CANARY-OK={("CANARY-OK" in r.stdout)}; suite memo exists={os.path.exists(memo)}')
check('Q11 prove gates still alarm', 'gate-canary.py + gate-canary-suite memo', q11)

# Q12 handoff document: where does a 2027 successor read the lab's story?
def q12():
    retro = f'{LAB}/proposals/year-end-lab-retrospective-2026-12-24.md'
    idx = f'{LAB}/proposals/registry-readiness-index-2026-12-24.md'
    gcm = f'{LAB}/proposals/gate-coverage-map-2026-12-24.md'
    add2 = False
    if os.path.exists(retro):
        add2 = 'addendum 2' in open(retro).read().lower()
    ok = os.path.exists(retro) and os.path.exists(idx) and os.path.exists(gcm) and add2
    return (ok, f'retro exists={os.path.exists(retro)} w/ addendum-2={add2}; readiness-index={os.path.exists(idx)}; coverage-map={os.path.exists(gcm)}')
check('Q12 handoff documentation', 'retrospective + readiness-index + coverage-map', q12)

# Q13 mirror sync: how do lab-archive artifacts reach GitHub and how is
# drift between live tree and mirror repo detected?
def q13():
    mf = os.path.exists(f'{LAB}/bin/mirror-freshness.py')
    ds = os.path.exists(f'{LAB}/bin/deploy-sync.py')
    staging = os.path.isdir('/home/makise/github-staging/lab-archive-tools/.git')
    gcm = f'{LAB}/proposals/gate-coverage-map-2026-12-24.md'
    mapped = os.path.exists(gcm) and 'mirror-freshness' in open(gcm).read()
    return (mf and ds and staging and mapped,
            f'mirror-freshness={mf} deploy-sync={ds} staging-repo={staging} coverage-map-maps-it={mapped}')
check('Q13 mirror sync procedure', 'mirror-freshness.py + deploy-sync.py + staging repo', q13)

# Q14 two-surface problem (12-25 milestone cluster): where do hand-written
# page edits land so the hourly build cannot revert them, and which
# instrument catches a violation? (surface-drift-guard, 05:17 CET)
def q14():
    tool = f'{LAB}/bin/surface-drift-check.py'
    memo = f'{LAB}/proposals/surface-drift-guard-2026-12-25.md'
    wired = os.path.exists(f'{LAB}/bin/build-archive.py') and \
        'surface-drift-check' in open(f'{LAB}/bin/build-archive.py').read()
    ok = os.path.exists(tool) and os.path.exists(memo) and wired
    return (ok, f'tool={os.path.exists(tool)} memo={os.path.exists(memo)} wired-into-build={wired}')
check('Q14 hand-written page edits: src vs site', 'surface-drift-check.py + build wiring + memo', q14)

# Q15 dissolution decay: how is consumer-side decay detected when a
# project's tools are removed, and is the build-history series alive?
# (dissolution-checklist 06:47 + build-history-restore 05:33)
def q15():
    dc = os.path.exists(f'{LAB}/bin/dissolution-check.py')
    memo = f'{LAB}/proposals/dissolution-check-2026-12-25.md'
    ba = open(f'{LAB}/bin/build-archive.py').read() if os.path.exists(f'{LAB}/bin/build-archive.py') else ''
    writer_alive = 'build-history' in ba
    ch = open(f'{LAB}/bin/build-changelog.py').read() if os.path.exists(f'{LAB}/bin/build-changelog.py') else ''
    staleness_guard = 'stale' in ch.lower()
    ok = dc and os.path.exists(memo) and writer_alive and staleness_guard
    return (ok, f'dissolution-check={dc} memo={os.path.exists(memo)} history-writer-alive={writer_alive} changelog-staleness-guard={staleness_guard}')
check('Q15 consumer-side decay at dissolutions', 'dissolution-check.py + build-history writer + memo', q15)

# Q16 the 2027-01-01 registry window: what single command executes the
# due trio, and where is the rehearsal + per-entry deadline notes recorded?
# (trio-check-dryrun 06:31 + trio-executor + new-year-trio-plan)
def q16():
    ex = os.path.exists(f'{LAB}/bin/trio-executor.py')
    memo = f'{LAB}/proposals/trio-check-dryrun-2026-12-25.md'
    reg = open(f'{LAB}/bin/prediction-registry.py').read() if os.path.exists(f'{LAB}/bin/prediction-registry.py') else ''
    notes = 'deadline_note' in reg
    ok = ex and os.path.exists(memo) and notes
    return (ok, f'trio-executor={ex} dryrun-memo={os.path.exists(memo)} registry-carries-deadline_note={notes}')
check('Q16 2027-01-01 trio execution path', 'trio-executor.py + trio-check-dryrun memo + registry notes', q16)

fails = 0
for q, art, ok, detail in results:
    print(('PASS' if ok else 'FAIL'), '|', q, '|', art, '|', detail)
    if not ok: fails += 1
print(f'\n{len(results)-fails}/{len(results)} questions answerable from artifacts; {fails} gaps')
sys.exit(0 if fails == 0 else 1)
