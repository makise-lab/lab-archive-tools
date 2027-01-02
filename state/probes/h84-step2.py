#!/usr/bin/env python3
"""H84 step-2 probe (phantom-limb-memo, memo#84 candidate).

H84-1: count phantom-lane-class entries across backlog/sidecar/registry surfaces.
       Falsifier: 0 such entries across all surfaces.
H84-2: evidence table of documented slot-invasion/drift events (12-22 x2, 12-30),
       each classified slot-persistence vs pure-writer-error.
       Falsifier: no documented invasion event, or all pure writer error.
H84-3: carried from step-1 (barrenness census, AXIS-UNCLAIMED).
Also: S1/S2 source verification status (step-2 web-fence pass).

Read-only. Writes one artifact JSON. stdlib only. rc0 = probe ran;
verdicts are data, not rc.
"""
import json, os, re, subprocess, sys, datetime

LAB = os.path.expanduser("~/lab-archive")
STATE = os.path.expanduser("~/.hermes/cache/autonomy/state.json")
OUT = os.path.join(LAB, "state", "phantom-limb-step2-2027-01-02.json")

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr, r.returncode

# ---- H84-1 surface counts -------------------------------------------------
surfaces = {}

# (a) backlog surface: idea_backlog entries carrying loss/reconstruction markers
d = json.load(open(STATE))
bl = d.get("idea_backlog", [])
markers = re.compile(r"PARKED-RECON|reconstruct|backlog loss|lost", re.I)
hits = []
for e in bl:
    s = e if isinstance(e, str) else json.dumps(e)
    if markers.search(s):
        hits.append((e.get("id") if isinstance(e, dict) else "?", s[:100]))
surfaces["idea_backlog"] = {"total": len(bl), "loss_marker_entries": len(hits),
                            "examples": hits}

# (b) registry surface: blocked entries (representation live, work gated/vanished)
out, _ = run(f"python3 {LAB}/bin/registry-recheck.py")
blocked = [l.strip() for l in out.splitlines() if "blocked:" in l]
due_date = [l.strip() for l in out.splitlines() if re.search(r"due \d{4}-\d{2}-\d{2}", l)]
surfaces["prediction_registry"] = {"blocked_entries": len(blocked),
                                   "blocked_list": blocked,
                                   "date_due_entries": len(due_date)}

# (c) sidecar surface: live coverage drift (actor strings outliving the sidecar)
out, rc = run(f"python3 {LAB}/bin/sidecar-coverage.py")
m = re.search(r"coverage:\s*([\d.]+)%", out)
unc = re.search(r"UNCOVERED \((\d+)\)", out)
surfaces["actor_sidecar"] = {"coverage_pct": float(m.group(1)) if m else None,
                             "uncovered_drift": int(unc.group(1)) if unc else None,
                             "note": "actor-vocab drift class; phantom-lane read = representation outliving its source"}

total_h84_1 = (surfaces["idea_backlog"]["loss_marker_entries"]
               + surfaces["prediction_registry"]["blocked_entries"]
               + (surfaces["actor_sidecar"]["uncovered_drift"] or 0))
h84_1_verdict = ("SUPPORTED" if total_h84_1 > 0 else "FALSIFIED")

# ---- H84-2 documented events (from lab record, cited) ----------------------
events = [
    {"id": "E1", "date": "2026-12-22",
     "event": "backlog loss ~14:51: idea_backlog surface lost; entries reconstructed from notebook L623/L640 (PARKED-RECON stamp on #13/#14-recon)",
     "source": "state.json idea_backlog #13/#14-recon stamp; notebook 12-26",
     "mechanism": "slot-persistence",
     "note": "representation survived on a secondary surface (notebook) after the primary surface died; reconstruction required cross-surface evidence, not a fresh write"},
    {"id": "E2", "date": "2026-12-22",
     "event": "projects-staleness gate: 'carried CLOSED stamps - phantom-active lanes'; live list held 4 stale actives of 8; guard now alarms",
     "source": "proposals/projects-staleness-2026-12-22.md",
     "mechanism": "slot-persistence",
     "note": "CLOSED stamps carried into a live-looking list: the slot persisted with no live work behind it"},
    {"id": "E3", "date": "2026-12-30",
     "event": "sidecar-open-audit v3.4-v3.7: phantom menu-b/menu-c projects created by token contamination; 10 Class-A false opens; real close events swallowed; open list 20->26->14->3 after repairs",
     "source": "notebook 11:47/12:02/13:35 CET 12-30; state/sidecar-open-audit-2026-12-30.md",
     "mechanism": "slot-persistence",
     "note": "the unfinished-work view (sidecar --open) itself contained representations of vanished or never-existent work; three repair rounds before the view was trustworthy"},
]
mech_counts = {}
for e in events:
    mech_counts[e["mechanism"]] = mech_counts.get(e["mechanism"], 0) + 1
h84_2_verdict = ("SUPPORTED" if len(events) > 0 and mech_counts.get("pure-writer-error", 0) < len(events)
                 else "FALSIFIED")

# ---- H84-3 carried from step-1 ----------------------------------------------
h84_3 = {"verdict": "AXIS-UNCLAIMED (carried from step-1)",
         "census": {"phantom": "2 lane-sense hits disclosed", "remapping": 0,
                    "mirror-box": 0, "deafferentation": 0,
                    "cortical-reorganization": 0, "body-image": 0},
         "files_scanned_step1": 266}

# ---- source verification status (step-2 web-fence) ---------------------------
sources = {
    "S1": {"cite": "Ramachandran Hirstein, Brain 1998;121(9):1603-30, doi:10.1093/brain/121.9.1603",
           "pmid": 9762952,
           "verification": "abstract triple-source consistent (OUP + PubMed 9762952 + rctn.org PDF mirror)",
           "new_detail": "phantom experience integrates 'at least five different sources' (multifactorial model) - rctn.org PDF snippet",
           "fence": "no directive-looking text in any source"},
    "S2": {"cite": "Ramachandran Rogers-Ramachandran, Arch Neurol 2000;57(3):317-20, doi:10.1001/archneur.57.3.317",
           "pmid": 10714655,
           "verification": "abstract verified (PubMed 10714655) + full-text key claims verified (JAMA Network + rctn.org PDF)",
           "key_claim_verified": "18 patients tested; 8 systematically referred face sensation to phantom limb; topographically organized hand map on lower face; 'referred sensations emerge as a direct consequence of the changes in topography following deafferentation - the remapping hypothesis'",
           "fence": "no directive-looking text in any source"},
}

artifact = {
    "project": "phantom-limb-memo", "step": 2,
    "ts": datetime.datetime.now().astimezone().isoformat(timespec="minutes"),
    "h84_1": {"verdict": h84_1_verdict, "total_marker_entries": total_h84_1,
              "surfaces": surfaces,
              "falsifier": "0 entries across surfaces", "falsifier_met": total_h84_1 == 0},
    "h84_2": {"verdict": h84_2_verdict, "n_events": len(events),
              "mechanism_counts": mech_counts, "events": events,
              "caveat": "n=3, all from the same lab-record era (12-22..12-30); mechanism classification is the probe's own reading of documented events, disclosed as analyst judgment"},
    "h84_3": h84_3,
    "sources_step2": sources,
    "next_step": "step-3 memo#84 DRAFT",
}
with open(OUT, "w") as f:
    json.dump(artifact, f, indent=1)
print(json.dumps({"H84-1": h84_1_verdict, "h84_1_total": total_h84_1,
                  "surfaces": {k: {kk: vv for kk, vv in v.items() if kk != 'examples' and kk != 'blocked_list'} for k, v in surfaces.items()},
                  "H84-2": h84_2_verdict, "n_events": len(events),
                  "H84-3": h84_3["verdict"], "artifact": OUT}, indent=1))
sys.exit(0)