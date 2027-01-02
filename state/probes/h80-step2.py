#!/usr/bin/env python3
"""h80-step2.py — stc-potential-commitment-memo step-2 probes (stdlib only).

H80-1: tag->capture latency non-zero and window-bounded.
  registration date = date embedded in the hook's memo filename (YYYY-MM-DD)
  adjudication date = latest explicit date inside the curated verdict note
  latency = days between. FALSIFIED if every resolved hook is same-day
  (tag/capture collapses to tautology, r1/r2 same-day-dominance lesson).
  Day granularity caveat: sub-day latency is invisible; a same-day verdict
  counts as latency 0 (the conservative direction for H80-1).

H80-2: persistence depends on prior activity, not only the inducing event.
  Mechanical proxy: count resolved-verdict notes that explicitly record a
  baseline refresh / re-derivation / stale-evidence correction (the lab's
  'prior activity changed the readout' precedents: r2 corpus-baseline-
  rederive, swedish-recount surviving dup-merge, stale-evidence-refresh
  series) vs resolved notes with no such reference. If refresh-referencing
  verdicts are a large share, prior-activity dependence is demonstrated on
  the record surface; if ~0, the frame is untested here (disclosed).

H80-3: barrenness — the potential-vs-commitment (tag/capture) axis is
  unclaimed by #56/#76/#57/#77. Grep the four memos + proposals for
  commitment/potency-axis vocabulary.
"""
import json, os, re, sys
from datetime import date

STATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = json.load(open(os.path.join(STATE, "hook-verdicts.json")))
RESOLVED = {"FIRED", "FIRED-PARTIAL", "FIRED-ADJACENT", "NOT-FIRED", "SUPERSEDED"}
DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")

def fname_date(fn):
    m = DATE_RE.findall(fn)
    return date.fromisoformat(m[-1]) if m else None

lat = []          # (key, reg, adjud, days)
no_reg = []
no_adjud = []
same_day = 0
for r in V["results"]:
    if r["status"] not in RESOLVED:
        continue
    reg = fname_date(r["file"])
    dates = DATE_RE.findall(r.get("note") or "")
    # adjudication date: latest date in note that is >= registration
    cands = [date.fromisoformat(d) for d in dates]
    cands = [c for c in cands if reg and c >= reg] or cands
    if reg is None:
        no_reg.append(r["key"]); continue
    if not cands:
        no_adjud.append(r["key"]); continue
    adj = max(cands)
    d = (adj - reg).days
    lat.append((r["key"], reg.isoformat(), adj.isoformat(), d))
    if d == 0:
        same_day += 1

lat.sort(key=lambda x: -x[3])
nonzero = [x for x in lat if x[3] > 0]
print("== H80-1 tag->capture latency (day granularity) ==")
print("resolved hooks:", sum(1 for r in V["results"] if r["status"] in RESOLVED))
print("measurable latencies:", len(lat), "| same-day (latency 0):", same_day,
      "| non-zero:", len(nonzero))
print("no-reg-date:", len(no_reg), "| no-adjud-date-in-note:", len(no_adjud))
if lat:
    ds = [x[3] for x in lat]
    ds_sorted = sorted(ds)
    med = ds_sorted[len(ds_sorted)//2]
    print("latency days: max %d, median %d, mean %.2f" % (max(ds), med, sum(ds)/len(ds)))
    print("top-5 slowest captures:")
    for k, a, b, d in lat[:5]:
        print("  %s reg %s adj %s = %dd" % (k, a, b, d))
h80_1_falsified = (len(nonzero) == 0)
print("H80-1:", "FALSIFIED (all same-day)" if h80_1_falsified
      else "SUPPORTED (non-zero latencies exist; %d/%d measurable)" % (len(nonzero), len(lat)))

print("\n== H80-2 prior-activity dependence (baseline-refresh precedents) ==")
REFRESH_RE = re.compile(
    r"re-?deriv|baseline refresh|refreshed baseline|stale[- ]evidence|"
    r"corpus-baseline-rederive|swedish-recount|re-derived|superseded figure|"
    r"figures? (?:stale|now)", re.I)
ref, noref = [], []
for r in V["results"]:
    if r["status"] not in RESOLVED:
        continue
    (ref if REFRESH_RE.search(r.get("note") or "") else noref).append(r["key"])
print("resolved notes citing a baseline refresh/re-derivation: %d" % len(ref))
print("resolved notes without: %d" % len(noref))
for k in ref[:10]:
    print("  refresh-cited:", k)
h80_2 = ("SUPPORTED" if len(ref) >= 3 else
         "WEAK (%d precedents)" % len(ref)) if ref else "UNTESTED-HERE"
print("H80-2:", h80_2)

print("\n== H80-3 barrenness vs #56/#76/#57/#77 ==")
PROP = os.path.join(STATE, "..", "proposals")
terms = ["commitment to", "potential for a lasting", "tagging and capture",
         "capture window", "potential-vs-commitment", "synaptic tag"]
hits = {}
for fn in sorted(os.listdir(PROP)):
    if not fn.endswith(".md"):
        continue
    txt = open(os.path.join(PROP, fn), errors="replace").read().lower()
    for t in terms:
        if t in txt:
            hits.setdefault(t, []).append(fn)
for t, fns in hits.items():
    print("  %-28s %s" % (t, fns))
# which of the four ancestor memos claim the axis?
ancestors = [f for f in os.listdir(PROP) if re.match(
    r"(consolidation|replay|reactivation|synthesis-presence|green)", f)]
claimed = []
for a in ancestors:
    txt = open(os.path.join(PROP, a), errors="replace").read().lower()
    if "commitment" in txt and ("potential" in txt or "tag" in txt):
        claimed.append(a)
print("  ancestor memos mentioning commitment+potential/tag:", claimed or "none")
h80_3 = "NOT-BARREN" if any(t in hits for t in
        ["potential-vs-commitment", "tagging and capture"]) else "BARREN-AXIS-UNCLAIMED"
print("H80-3:", h80_3)

out = {
    "probe": "h80-step2", "project": "stc-potential-commitment-memo",
    "h80_1": {"verdict": "FALSIFIED" if h80_1_falsified else "SUPPORTED",
              "measurable": len(lat), "same_day": same_day,
              "nonzero": len(nonzero),
              "top": [{"key": k, "reg": a, "adj": b, "days": d} for k, a, b, d in lat[:5]],
              "caveat": "day granularity; sub-day latency invisible; same-day counts as 0 (conservative)"},
    "h80_2": {"verdict": h80_2, "refresh_cited": len(ref), "no_ref": len(noref),
              "examples": ref[:10]},
    "h80_3": {"verdict": h80_3, "hits": {k: v for k, v in hits.items()}},
}
p = os.path.join(STATE, "stc-step2-2027-01-02.json")
tmp = p + ".tmp"
json.dump(out, open(tmp, "w"), indent=1)
os.replace(tmp, p)
print("\nartifact:", p)
sys.exit(0)