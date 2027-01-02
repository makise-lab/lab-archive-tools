#!/usr/bin/env python3
"""h81-step2.py — mtm-sct-controversy-memo step-2 probes (stdlib only).

H81-1: retrieval-creates-new-trace, NON-TAUTOLOGICAL probe.
  The append-only hard limit makes "new traces, no rewrites" trivially true,
  so the probe tests the BEHAVIORAL CONSEQUENCE instead: do re-adjudication
  artifacts get CITED/COMPETED-WITH by later memos (new-trace competition)?
  Mechanical proxy: for each resolved hook whose verdict note cites an
  earlier artifact/memo/proposal (an old index pointing at an old trace),
  count whether any proposal file dated after the adjudication references
  that artifact key. If later work rides re-adjudicated artifacts, new traces
  compete with originals on the citation surface. If ~0, the competition
  consequence is untested here (disclosed, r1/r2 same-day lesson).

H81-2: time-window test, latency vs hook age.
  SCT: re-adjudication of OLD hooks shows latency GROWTH with hook age
  (hippocampal index decays; retrieval of old traces needs more re-access).
  MTM/indexing: latency should NOT grow with age (indexes persist, no decay).
  Probe: H80-1 latency data (reg->adjud days) vs hook age at adjudication
  (adjud - reg is the same quantity, so the discriminating read is instead:
  does latency correlate with registration DATE being older, i.e. compare
  latency for hooks registered in the early window vs late window -
  an age-at-registration cohort split).
  FALSIFIED for SCT if late-registered hooks are NOT adjudicated faster
  than early-registered ones (no decay signature); SUPPORTED-for-MTM if
  latency is flat across registration cohorts.

H81-3: barrenness grep of the controversy axis.
  'indexing theory', 'controversy', 'storage vs indexing', 'competing
  consolidation' in proposals/ — the axis must be unclaimed by #62 etc.
"""
import json, os, re, sys
from datetime import date

STATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = json.load(open(os.path.join(STATE, "hook-verdicts.json")))
RESOLVED = {"FIRED", "FIRED-PARTIAL", "FIRED-ADJACENT", "NOT-FIRED", "SUPERSEDED"}
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")
PROPOSALS = os.path.join(STATE, "proposals")
if not os.path.isdir(PROPOSALS):
    PROPOSALS = os.path.join(STATE, "..", "proposals")

def fname_date(fn):
    m = DATE_RE.findall(fn)
    return date.fromisoformat(m[-1]) if m else None

# ---------- H81-1: competition consequence ----------
# resolved hooks whose verdict note cites a file-like artifact key
cite_re = re.compile(r"[\w./-]+\.(?:md|py|json|jsonl)\b")
cited_pairs = []   # (hook_key, cited_file, adjud_date)
for r in V["results"]:
    if r["status"] not in RESOLVED:
        continue
    note = r.get("note") or ""
    files = {f for f in cite_re.findall(note) if "." in f}
    cands = [date.fromisoformat(d) for d in DATE_RE.findall(note)]
    reg = fname_date(r["file"])
    cands = [c for c in cands if reg and c >= reg] or cands
    adj = max(cands) if cands else None
    for f in files:
        if adj:
            cited_pairs.append((r["key"], f, adj))

# do later proposals reference any of those cited artifacts?
prop_texts = {}
for fn in sorted(os.listdir(PROPOSALS)):
    if fn.endswith(".md"):
        try:
            prop_texts[fn] = open(os.path.join(PROPOSALS, fn), encoding="utf-8", errors="replace").read()
        except OSError:
            pass

riders = []   # (hook_key, artifact, proposal_file)
seen = set()
for key, f, adj in cited_pairs:
    base = os.path.basename(f)
    stem = base.rsplit(".", 1)[0]
    for fn, txt in prop_texts.items():
        pdate = fname_date(fn)
        if pdate and adj and pdate >= adj and (stem in txt or base in txt):
            pair = (key, f, fn)
            if pair not in seen:
                seen.add(pair)
                riders.append(pair)

h81_1 = {
    "cited_pairs": len(cited_pairs),
    "distinct_cited_artifacts": len({f for _, f, _ in cited_pairs}),
    "later_proposal_rides": len(riders),
    "examples": riders[:5],
}
h81_1["verdict"] = "SUPPORTED" if riders else "UNTESTED-DISCLOSED"

# ---------- H81-2: latency vs registration-cohort ----------
lat = []
for r in V["results"]:
    if r["status"] not in RESOLVED:
        continue
    reg = fname_date(r["file"])
    cands = [date.fromisoformat(d) for d in DATE_RE.findall(r.get("note") or "")]
    cands = [c for c in cands if reg and c >= reg] or cands
    if reg is None or not cands:
        continue
    lat.append((reg, max(cands), (max(cands) - reg).days))

# cohort split at median registration date
lat.sort(key=lambda x: x[0])
n = len(lat)
med = lat[n // 2][0] if n else None
early = [d for reg, _, d in lat if med and reg < med]
late = [d for reg, _, d in lat if med and reg >= med]

def mean(xs):
    return sum(xs) / len(xs) if xs else None

h81_2 = {
    "n": n, "cohort_split": med.isoformat() if med else None,
    "early_mean_days": round(mean(early), 3) if early is not None else None,
    "late_mean_days": round(mean(late), 3) if late is not None else None,
    "early_n": len(early), "late_n": len(late),
    "early_nonzero_share": round(sum(1 for d in early if d > 0) / len(early), 3) if early else None,
    "late_nonzero_share": round(sum(1 for d in late if d > 0) / len(late), 3) if late else None,
}
if early and late:
    flat = abs((mean(late) or 0) - (mean(early) or 0)) < 1.0
    h81_2["verdict"] = "SUPPORTED-MTM (flat cohorts)" if flat else "SCT-SIGNATURE (late slower)"
else:
    h81_2["verdict"] = "UNDER-POWERED"

# ---------- H81-3: barrenness ----------
terms = ["indexing theory", "multiple trace", "controversy",
         "storage vs indexing", "competing consolidation", "teyler"]
hits = {}
for t in terms:
    c = 0
    for fn, txt in prop_texts.items():
        if t.lower() in txt.lower():
            c += 1
    hits[t] = c
h81_3 = {"hits": hits}
h81_3["verdict"] = "BARREN-AXIS-UNCLAIMED" if sum(hits.values()) == 0 else "PARTIAL-OCCUPANCY-DISCLOSED"

out = {"probe": "h81-step2", "project": "mtm-sct-controversy-memo",
       "h81_1": h81_1, "h81_2": h81_2, "h81_3": h81_3}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(STATE, "memo81-step2-2027-01-02.json"), "w"), indent=1)