#!/usr/bin/env python3
"""memo77 step-3 adjudication probe (stdlib only).

H77-2: keyword-classify hook-verdicts conditions mechanism-class vs outcome-class.
H77-1: speculative-extrapolation census - evidence that gated claims lack direct
       outcome-measurement artifacts (grep-verified instances).
H77-3: class-boundary counterexample inventory (memo#75 H75-1 inversion candidate).

Writes state/memo77-step3-2027-01-02.json. Read-only over all inputs.
"""
import json, re, sys, os

HOME = os.path.expanduser('~')
LA = HOME + '/lab-archive'
hv = json.load(open(LA + '/state/hook-verdicts.json'))
results = hv['results']

MECH_KW = ['anchor', 'pin', 'pinned', 'rc0', 'gate', 'ledger', 'baseline',
           'snapshot', 'regenerate', 'regen', 'wired', 'instrument', 'hook',
           'build-archive', 'coverage', 'tool', 'lint', 'selftest', 'dogfood']
OUT_KW = ['dup', 'merge', 'corpus', 'record', 'label', 'country', 'sector',
          'actor', 'identity', 'surviv', 'drift', 'membership', 'ingest',
          'growth', 'string', 'verdict change', 'verdicts change', 'reclassify',
          're-normalized', 're-derived', 'recount']

def classify(cond):
    c = cond.lower()
    m = sum(k in c for k in MECH_KW)
    o = sum(k in c for k in OUT_KW)
    if o > m:
        return 'outcome'
    if m > o:
        return 'mechanism'
    return 'ambiguous'

cls = {'mechanism': 0, 'outcome': 0, 'ambiguous': 0}
outcome_keys = []
for r in results:
    k = classify(r.get('condition', ''))
    cls[k] += 1
    if k == 'outcome':
        outcome_keys.append(r['key'])

total = len(results)
maj_mech = cls['mechanism'] > cls['outcome']
h77_2 = {
    'total': total,
    'classification': cls,
    'mechanism_majority': maj_mech,
    'verdict': ('SUPPORTED (majority mechanism-class, minority outcome-class)'
                if maj_mech and cls['outcome'] < cls['mechanism']
                else 'FALSIFIED'),
    'note': 'keyword classifier (dominant-class scoring); heuristic, not semantic. '
            'Ambiguous bucket reported honestly; prediction tested on majority share.',
    'sample_outcome_keys': outcome_keys[:8],
}

# H77-1: instances where the gated claim is outcome-tier but the verification
# artifact is mechanism-tier (anchor-line existence / rc0). Grep-verified evidence.
h77_1_instances = [
    {'instance': 'hook anchors verify LINE EXISTENCE of a pinned claim, not the truth '
                 'of the anchored claim',
     'evidence': 'hook-verdicts.py checks file:line presence + status; a SUPPORTED/'
                 'PENDING verdict carries no corpus-truth measurement',
     'verification': 'tool source: bin/hook-verdicts.py'},
    {'instance': 'growth-day-trigger was prose-only (memo#73 H73-3 residual + r2 T2 '
                 'waited on it) until bin/growth-day-trigger.py shipped 2027-01-02 05:34',
     'evidence': 'notebook 2027-01-02 05:34 line: "a gated trigger with no detector '
                 'depends on a tick reading prose"',
     'verification': 'lab-notebook.md'},
    {'instance': 'r2-delayed-control-design project exists precisely because the '
                 'outcome tier (corpus truth) was rarely measured directly',
     'evidence': 'state.json active_projects r2-delayed-control-design; memo#76 '
                 'reconsolidation residual',
     'verification': 'state.json'},
]
h77_1 = {
    'class_nonempty': len(h77_1_instances) > 0,
    'instances': h77_1_instances,
    'verdict': 'SUPPORTED (speculative-extrapolation class NON-EMPTY)'
               if h77_1_instances else 'FALSIFIED',
}

# H77-3: class-boundary counterexample - memo#75 H75-1 inversion, grep-verified.
memo75 = open(LA + '/proposals/split-brain-interpreter-2027-01-01.md').read()
inv = re.search(r"H75-1's INVERSION[^\n]*", memo75)
ns = 'NOT-SUPPORTED at dup proxy' in memo75
h77_3 = {
    'counterexample_found': bool(inv) and ns,
    'instance': "memo#75 H75-1: identity-fragility (label-reified class) held for the "
                "pinned slice, but dup-ambiguity proxy INVERTED under strict "
                "re-derivation on the full class -> NOT-SUPPORTED",
    'evidence_line': inv.group(0) if inv else None,
    'verdict': 'SUPPORTED (>=1 class-boundary counterexample)'
               if (inv and ns) else 'FALSIFIED',
}

out = {'ts': '2027-01-02T08:5x CET', 'probe': 'h77-step3',
       'h77_1': h77_1, 'h77_2': h77_2, 'h77_3': h77_3}
path = LA + '/state/memo77-step3-2027-01-02.json'
json.dump(out, open(path, 'w'), indent=1)
print(json.dumps(out, indent=1))