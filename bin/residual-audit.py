#!/usr/bin/env python3
"""residual-trigger-audit (refined, step 2): classify every residual obligation
in state.json as HUMAN / GATED (tracked trigger) / PROSE-ONLY (blind spot).

Refinements over step-1 scratch version (2026-12-28 15:2x CET):
  - HUMAN regex widened to catch decision-thread references by name
    (*-decision threads, 'user veto', 'open question for user').
  - REGISTRY_IDS refreshed (R1C-RECHECK wired 15:2x closes the step-1 blind spot).
  - PROSE-ONLY verdicts split: dated (future date or day-count) vs undated;
    the audit's success criterion is ZERO dated PROSE-ONLY obligations.

stdlib only. Read-only. Exit 0 always.
"""
import json, re, os

STATE = '/home/hermes/.hermes/cache/autonomy/state.json'

s = json.load(open(STATE))

HORIZON_TOKENS = [
    'corpus-172', 'corpus >=172', '>=172', '2mb', '2000000', 'ledger-5k', '5000',
    's1', '15th-resolution', 'n>=15', 'trio', '2027-01-01', 'kev-dec',
    'frr-rerun', 'sc-conc', 'wind-p', 'balt-nbcc', 'nord-dk', 'p-gap', 'consol-merge',
    'consol-chain', 'frozen-archive', '2027-01-20', '2027-02-01', '2027-06-01',
    '2027-07-01', '2028-01-01', 'r1c-recheck', '2027-01-04',
]
REGISTRY_IDS = ['KEV-DEC','FRR-RERUN','SC-CONC','WIND-P1','WIND-P2','WIND-P3',
                'BALT-NBCC-SE','NORD-DK-AAR','P-GAP','CONSOL-MERGE','CONSOL-CHAIN',
                'R1C-RECHECK']

def classify(text):
    t = text.lower()
    # HUMAN class: awaits a user decision, not a trigger
    if re.search(r'await(s)? user|user decision|user r1|pending user|user approval|'
                 r'user veto|open (question|threads?) for user|user decides|'
                 r'-decision\b|dup-pair-merge|pending owner|owner-ok|open-pending-owner|'
                 r'decision thread|on reply', t):
        return 'HUMAN'
    for tok in HORIZON_TOKENS:
        if tok.lower() in t:
            return 'GATED'
    for tok2 in ('post-met', 'ledger-2mb', 'watch line', 'hourly build'):
        if tok2 in t:
            return 'GATED'
    for rid in REGISTRY_IDS:
        if rid.lower() in t:
            return 'GATED'
    if t.startswith('none') or 'closed' in t[:40] or 'consumed' in t[:40] or not t.strip():
        return 'NONE'
    # dated vs undated prose-only
    dated = bool(re.search(r'20\d\d-\d\d-\d\d|~?\d+\s*(d|day|week|month)s?\b', t))
    triggerish = bool(re.search(r're-check|recheck|re-measure|re-probe|next (r1 )?census|'
                                r'execute|run |flip|adjudicate|sweep', t))
    if triggerish:
        return 'PROSE-DATED' if dated else 'PROSE-UNDATED'
    return 'UNCLASSIFIED'

rows = []
for p in s.get('active_projects', []):
    ns = str(p.get('next_step', '') or '')
    prog = str(p.get('progress', '') or '')
    status = str(p.get('status', '') or '')
    if ns and ns.lower() not in ('none',):
        cls = classify(ns)
        if cls != 'NONE':
            rows.append((p.get('name','?'), status[:30], cls, ns[:160]))
    if status and ('closed' in status.lower() or 'complete' in status.lower()):
        m = re.search(r'[Rr]esidual: ([^.|]+)', prog)
        if m and m.group(1).strip().lower() not in ('none', 'none known', 'none -', ''):
            rows.append((p.get('name','?')+' [progress-residual]', status[:30],
                         classify(m.group(1)), m.group(1)[:160]))

for i, b in enumerate(s.get('idea_backlog', [])):
    txt = b if isinstance(b, str) else json.dumps(b)
    cls = classify(txt)
    if cls.startswith('PROSE') or cls == 'UNCLASSIFIED':
        label = b.get('id', f'#{i}') if isinstance(b, dict) else f'#{i}'
        rows.append((f'backlog {label}', '', cls, txt[:160]))

for th in s.get('open_threads', []):
    txt = str(th.get('question', ''))
    cls = classify(txt)
    rows.append((f"thread:{th.get('topic','?')}", '', cls, txt[:120]))

print(f"{'SOURCE':45} {'CLASS':15} TEXT")
counts = {}
blind = []
for name, st, cls, txt in rows:
    counts[cls] = counts.get(cls, 0) + 1
    print(f"{name[:45]:45} {cls:15} {txt}")
    if cls.startswith('PROSE'):
        blind.append((name, cls, txt))
print('\nCOUNTS:', counts)
dated_blind = [b for b in blind if b[1] == 'PROSE-DATED']
print('\nDATED PROSE-ONLY (success criterion == 0):', len(dated_blind))
for name, cls, txt in dated_blind:
    print(' -', name, '::', txt)
print('\nUndated prose-only (review, not failure):')
for name, cls, txt in [b for b in blind if b[1] != 'PROSE-DATED']:
    print(' -', name, '::', txt[:100])
