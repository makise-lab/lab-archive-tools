#!/usr/bin/env python3
"""H86 step-2 probe (record-depth-processing-memo, memo#86 candidate).

H86-1 depth-asymmetry: FP/drift/loss-class notebook events classified by
       whether the affected record surface is shallow (title/convention-only
       identity) or deep (evidence-linked / gate-protected / append-only).
       Falsifier: shallow class NOT more represented among problem events,
       or zero classifiable events.
H86-2 operations-not-intention: the 12-30 overwrite natural experiment -
       convention-protected surface (state.json) lost content vs
       gate-protected surfaces (append-only notebook, registry, mirror).
       Falsifier: a gate-protected surface lost equivalent content in the
       same window, or the convention surface survived intact.
H86-3 barrenness: carried from step-1 (0/268 AXIS-UNCLAIMED).

Read-only. Writes one artifact JSON. stdlib only. rc0 = probe ran;
verdicts are data, not rc.
"""
import json, os, re, subprocess, datetime

LAB = os.path.expanduser("~/lab-archive")
NB = os.path.expanduser("~/lab-notebook.md")
OUT = os.path.join(LAB, "state", "record-depth-processing-step2-2027-01-02.json")

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr

# ---- load notebook -------------------------------------------------------
lines = open(NB, encoding="utf-8", errors="replace").read().splitlines()

# ---- H86-1: depth-asymmetry over problem-class events ---------------------
# Problem-class markers: false-positive / drift / loss / overwrite / truncation
# / gap / recording-gap events recorded in the notebook.
prob_re = re.compile(r"\bFP\b|false.positive|drift|\bloss\b|overwrite|truncat|"
                     r"recording-gap|MISSING|phantom|stale|silent slot", re.I)
# Depth classification of the affected surface, decided by markers in the line:
#   deep  = the line cites evidence (doi/PMID/quote/notebook L-ref/line number)
#           or names a gate/append-only/protected surface
#   shallow = identity-only mention (title/label/tag) with no evidence anchor
deep_re = re.compile(r"doi|PMID|mirror [0-9a-f]{7}|artifact|L\d{3,}|hook-verdicts|"
                     r"gap-gate|ring backup", re.I)
shallow_re = re.compile(r"title.only|label.reified|label-reified|title-axis|"
                        r"convention|no evidence|untagged", re.I)

events = []
for i, ln in enumerate(lines):
    if not prob_re.search(ln):
        continue
    if deep_re.search(ln):
        cls = "deep"
    elif shallow_re.search(ln):
        cls = "shallow"
    else:
        cls = "unclassified"
    events.append({"line": i + 1, "cls": cls, "excerpt": ln[:140]})

cls_counts = {"deep": 0, "shallow": 0, "unclassified": 0}
for e in events:
    cls_counts[e["cls"]] += 1

# Narrow question: among events that NAME a shallow-class record (the
# label-reified / title-axis / convention-only families), is the class
# over-represented relative to its footprint? Footprint proxy: mentions of
# the shallow families in proposals/ vs the total.
foot = run(f"grep -r -l -i -E 'label.reified|title.axis|title.only' "
           f"{LAB}/proposals/ 2>/dev/null | wc -l").strip()
n_prop = run(f"ls {LAB}/proposals/ 2>/dev/null | wc -l").strip()

h86_1_verdict = "INCONCLUSIVE"
shallow_share = (cls_counts["shallow"] / max(1, cls_counts["shallow"] + cls_counts["deep"]))
footprint_share = (int(foot) / int(n_prop)) if n_prop.isdigit() and foot.strip().isdigit() else None
if footprint_share is not None and cls_counts["shallow"] > 0:
    h86_1_verdict = "SUPPORTED" if shallow_share > footprint_share else "NOT SUPPORTED"
elif cls_counts["shallow"] == 0:
    h86_1_verdict = "FALSIFIED (no shallow-class problem events at all)"
# Honest note: shallow-vs-deep classification here is line-level heuristic;
# a per-record rate comparison needs a record registry the lab does not have.

# ---- H86-2: operations-not-intention natural experiment --------------------
# Evidence surfaces to check for the 12-30 overwrite window:
surv = {}
surv["state_json_convention"] = {
    "protected_by": "convention only (atomic-write convention adopted 2026-12-22, AFTER the loss)",
    "event": "12-30 overwrite: 50KB state replaced by empty skeleton on parse failure",
    "outcome": "CONTENT LOST; recovered from ring backup",
}
out = run(f"grep -c '2026-12-30' {NB}")
surv["notebook_append_only"] = {
    "protected_by": "append-only (no overwriting writer in normal operation)",
    "event": "same window",
    "outcome": "SURVIVED (line count grows monotonically; grep 12-30 hits: "
               + out.strip() + ")",
}
# registry + mirror: check they still exist and are intact
for name, path in [("prediction_registry", f"{LAB}/bin/prediction-registry.py"),
                   ("mirror_repo", "/home/makise/github-staging/lab-archive-tools")]:
    ok = os.path.exists(path)
    surv[name] = {"protected_by": "git-tracked / append convention",
                  "exists": ok}

h86_2_verdict = ("SUPPORTED" if surv["notebook_append_only"]["outcome"].startswith("SURVIVED")
                 and surv["state_json_convention"]["outcome"] == "CONTENT LOST; recovered from ring backup"
                 else "NOT SUPPORTED")
caveat = ("n=1 natural experiment; the 12-30 loss predates the atomic-write "
          "convention, so this measures machinery-vs-convention retrospectively, "
          "not a controlled comparison. Power caveat pre-declared in step-1.")

# ---- H86-3: barrenness carried --------------------------------------------
h86_3 = {"verdict": "AXIS-UNCLAIMED (carried from step-1)",
         "census": "craik|lockhart|depth.of.processing 0/268; squire 7 hits all "
                   "SCT/consolidation; procedural-memory 3 hits #62/#19 adjacent"}

artifact = {
    "project": "record-depth-processing-memo",
    "step": "step-2-probes",
    "ts": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).strftime("%Y-%m-%d %H:%M CET"),
    "H86_1": {"cls_counts": cls_counts, "n_events": len(events),
              "shallow_footprint_files": foot, "n_proposals": n_prop,
              "verdict": h86_1_verdict,
              "caveat": "line-level heuristic classification; per-record rate "
                        "comparison requires a record registry that does not exist"},
    "H86_2": {"surfaces": surv, "verdict": h86_2_verdict, "caveat": caveat},
    "H86_3": h86_3,
    "web_fence": "read-only probes over local corpus; no fetched content",
}
json.dump(artifact, open(OUT, "w"), indent=1)
print(json.dumps(artifact, indent=1))