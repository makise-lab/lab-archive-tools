#!/usr/bin/env python3
"""Machine-readable prompt-validator contract source + drift gate.

Project prompt-validator-contract-audit step 4 (2026-12-22): the parked
contract gate needed a machine-readable contract source first. This tool IS
that source. It extracts the validator-side contract DIRECTLY from
validate-dataset.py (module import - the constants cannot drift from the
validator that enforces them), plus the rules embedded in check() logic,
encoded here as named constants with source references.

Baseline: state/prompt-validator-contract.json (atomic tmp+replace).
  - no baseline        -> SEEDED, rc0
  - hash unchanged     -> ok, rc0
  - hash changed       -> WARN DRIFT + baseline refreshed (reference signal
    advances with the asserted change - lint-gate pattern; rc0, non-fatal)

A drift WARN means validate-dataset.py changed; the producer prompt pins
(SECTOR-PIN / CONTRACT-PIN, due 2026-12-23) must be re-audited against the
new contract before they can be trusted.

Exit codes: 0 = ok/seeded/drift-warned, 2 = error.
Usage: contract-extract.py [--state-dir DIR] [--selftest]
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

def _find_home():
    for cand in (Path("/home/hermes"), Path.home()):
        if (cand / "lab-archive" / "bin" / "validate-dataset.py").exists():
            return cand
    return Path.home()


HOME = _find_home()
BIN = HOME / "lab-archive" / "bin"
VALIDATOR = BIN / "validate-dataset.py"

# --- rules embedded in validate-dataset.py check() logic (not constants) ---
# Source refs point at validate-dataset.py check() as of 2026-12-22.
NONEMPTY_STRING_FIELDS = ["title", "summary", "category"]   # check(): "not a non-empty string"
SOURCES_RULE = "every sources entry must start with 'http'"  # check(): "source not a URL"
UNIQUE_KEY = ["date", "title"]                              # check(): duplicate (date,title)
NEARDUP_THRESHOLD = 0.6                                     # near_duplicates() advisory

# Producer-side pin registry (prompt side of the contract; prompt side cannot
# be extracted - it lives in cron jobs.json f4e3df0aaee7 Step-2b text).
PROMPT_PINS = {
    "sector": {"type": "array", "pin": "2026-12-22 08:1x", "watch": "SECTOR-PIN due 2026-12-23"},
    "title": {"type": "string", "pin": "2026-12-22 09:0x", "watch": "CONTRACT-PIN due 2026-12-23"},
    "cve_ids": {"shape": "CVE-YYYY-NNNNN", "pin": "2026-12-22 09:0x", "watch": "CONTRACT-PIN due 2026-12-23"},
    "omit_clause": {"convention": "empty-array", "pin": "2026-12-22 09:0x", "watch": "CONTRACT-PIN due 2026-12-23"},
}

# --- step 4b (2026-12-22): matrix gate - the prompt side IS extractable as
# EVIDENCE. Each cell of the validator contract gets an evidence pattern that
# must appear verbatim in the live producer prompt (jobs.json f4e3df0aaee7
# Step-2b field spec). A pin that exists only in PROMPT_PINS but not in the
# live prompt is REGISTRY-DRIFT; a contract field with no prompt evidence is
# UNPINNED. Both alarm (non-fatal WARN, rc0 - build gate pattern).
JOBS_JSON = HOME / ".hermes" / "cron" / "jobs.json"
DIGEST_JOB_ID = "f4e3df0aaee7"

# field -> evidence substring (source: Step-2b prompt as of 2026-12-22 09:3x)
FIELD_EVIDENCE = {
    "date": "date (ISO",
    "category": "category (sweden|government|vuln)",
    "title": "title (string)",
    "actors": "actors (array",
    "sector": "sector (array",
    "countries": "countries (array",
    "cve_ids": "cve_ids (array of CVE-YYYY-NNNNN",
    "sources": "sources (array of URLs)",
    "summary": "summary (one line)",
}
# rule cells: name -> evidence substring (lowercased comparison)
RULE_EVIDENCE = {
    "append-only": "append-only",
    "empty-array-convention": "empty array rather than omitting",
    "pre-append-dup-check": "dedup-probe.py --check-title",
}
# registry keys that map to a rule cell rather than a field cell
_REGISTRY_RULE_KEYS = {"omit_clause": "empty-array-convention"}


def load_prompt():
    """Return the live digest-job prompt text, or None if unreadable."""
    try:
        jobs = json.loads(JOBS_JSON.read_text(encoding="utf-8"))["jobs"]
    except Exception:
        return None
    for j in jobs:
        if j.get("id") == DIGEST_JOB_ID:
            for key in ("prompt", "body", "message"):
                v = j.get(key)
                if isinstance(v, str) and len(v) > 200:
                    return v
    return None


def matrix_check(prompt_text=None):
    """Check every contract cell against live prompt evidence.

    Returns list of {cell, kind, status, evidence} where status is
    PINNED / UNPINNED / REGISTRY-DRIFT / NO-PROMPT.
    """
    contract = extract_contract()
    if prompt_text is None:
        prompt_text = load_prompt()
    cells = []
    low = (prompt_text or "").lower()
    for field in contract["required"]:
        ev = FIELD_EVIDENCE.get(field)
        if prompt_text is None:
            cells.append({"cell": field, "kind": "field", "status": "NO-PROMPT", "evidence": ev})
            continue
        if ev is None:  # contract field with no spec map entry -> generic check
            ev = field + " ("
            generic = True
        else:
            generic = False
        if ev.lower() in low:
            status = "PINNED"
        elif field in PROMPT_PINS:
            status = "REGISTRY-DRIFT"  # registry claims a pin the live prompt lacks
        else:
            status = "UNPINNED"
        cells.append({"cell": field, "kind": "field", "status": status,
                      "evidence": ev, "generic": generic})
    for name, ev in RULE_EVIDENCE.items():
        if prompt_text is None:
            cells.append({"cell": name, "kind": "rule", "status": "NO-PROMPT", "evidence": ev})
            continue
        status = "PINNED" if ev.lower() in low else "UNPINNED"
        if name in _REGISTRY_RULE_KEYS and any(
                k in PROMPT_PINS for k in _REGISTRY_RULE_KEYS if _REGISTRY_RULE_KEYS[k] == name):
            if status != "PINNED":
                status = "REGISTRY-DRIFT"
        cells.append({"cell": name, "kind": "rule", "status": status, "evidence": ev})
    return cells


def matrix_report(cells):
    bad = [c for c in cells if c["status"] != "PINNED"]
    if not cells or all(c["status"] == "NO-PROMPT" for c in cells):
        print("contract-matrix: WARN prompt surface unreadable (%s) - cells unchecked"
              % DIGEST_JOB_ID)
        return 0
    if not bad:
        print("contract-matrix: ok %d/%d cells pinned (live prompt evidence verified)"
              % (len(cells), len(cells)))
        return 0
    print("contract-matrix: WARN %s (%d/%d)"
          % (", ".join("%s=%s" % (c["cell"], c["status"]) for c in bad), len(bad), len(cells)))
    return 0


def load_validator_module():
    spec = importlib.util.spec_from_file_location("vd", str(VALIDATOR))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def extract_contract():
    mod = load_validator_module()
    contract = {
        "source_file": "bin/validate-dataset.py",
        "extracted_by": "bin/contract-extract.py",
        "required": list(mod.REQUIRED),
        "list_fields": list(mod.LIST_FIELDS),
        "date_pattern": mod.DATE_RE.pattern,
        "cve_pattern": mod.CVE_RE.pattern,
        "nonempty_string_fields": list(NONEMPTY_STRING_FIELDS),
        "sources_rule": SOURCES_RULE,
        "unique_key": list(UNIQUE_KEY),
        "neardup_threshold": NEARDUP_THRESHOLD,
        "prompt_pins": PROMPT_PINS,
    }
    canonical = json.dumps(contract, sort_keys=True)
    contract["_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return contract


def baseline_path(state_dir):
    return Path(state_dir) / "prompt-validator-contract.json"


def atomic_write(path, obj):
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, str(path))


def _contract_gate(state_dir):
    bp = baseline_path(state_dir)
    contract = extract_contract()
    sha = contract["_sha256"]
    if not bp.exists():
        atomic_write(bp, contract)
        print("contract-extract: SEEDED baseline %s" % sha[:12])
        return 0
    try:
        prev = json.loads(bp.read_text(encoding="utf-8"))
    except Exception as e:  # unreadable baseline -> treat as drift, refresh
        prev = {"_sha256": "unreadable:%s" % e}
    if prev.get("_sha256") == sha:
        print("contract-extract: ok %s (validator contract unchanged)" % sha[:12])
        return 0
    old = str(prev.get("_sha256", "?"))[:12]
    atomic_write(bp, contract)
    print("contract-extract: WARN DRIFT %s -> %s - validate-dataset.py changed; "
          "re-audit prompt pins (SECTOR-PIN/CONTRACT-PIN) before trusting them" % (old, sha[:12]))
    return 0


def run(state_dir):
    rc = _contract_gate(state_dir)
    matrix_report(matrix_check())
    return rc


def selftest():
    """Three-branch verification in a temp state dir."""
    with tempfile.TemporaryDirectory() as td:
        bp = baseline_path(td)
        # branch 1: seed
        rc = run(td)
        assert rc == 0 and bp.exists(), "seed branch failed"
        # branch 2: unchanged -> ok
        rc = run(td)
        assert rc == 0, "ok branch failed"
        # branch 3: force drift by mutating the stored hash
        obj = json.loads(bp.read_text(encoding="utf-8"))
        obj["_sha256"] = "0" * 64
        atomic_write(bp, obj)
        rc = run(td)
        assert rc == 0 and json.loads(bp.read_text(encoding="utf-8"))["_sha256"] != "0" * 64, \
            "drift branch failed"
        # invariant: prompt pins section survives every branch
        obj = json.loads(bp.read_text(encoding="utf-8"))
        assert set(obj["prompt_pins"]) == set(PROMPT_PINS), "prompt_pins lost"
    # matrix branches (step 4b): synthetic prompt texts
    # branch 4: live prompt -> all cells pinned (regression guard on the real prompt)
    live = matrix_check()
    live_bad = [c for c in live if c["status"] != "PINNED"]
    assert not live_bad, "live prompt matrix not all-PINNED: %s" % live_bad
    # branch 5: prompt missing a registry pin -> REGISTRY-DRIFT detected
    full = load_prompt()
    assert full, "live prompt unreadable"
    stripped = full.replace("sector (array)", "sector")
    cells = matrix_check(stripped)
    sec = [c for c in cells if c["cell"] == "sector"][0]
    assert sec["status"] == "REGISTRY-DRIFT", "registry-drift branch failed: %s" % sec
    # branch 6: prompt missing an unpinned field -> UNPINNED detected
    stripped2 = full.replace("countries (array)", "countries")
    cells2 = matrix_check(stripped2)
    con = [c for c in cells2 if c["cell"] == "countries"][0]
    assert con["status"] == "UNPINNED", "unpinned branch failed: %s" % con
    # branch 7: unreadable prompt -> NO-PROMPT everywhere, report warns
    cells3 = matrix_check("")
    assert all(c["status"] in ("UNPINNED", "REGISTRY-DRIFT") for c in cells3), \
        "empty-prompt branch failed"
    print("contract-extract: SELFTEST ok (seed/ok/drift 3-branch + invariant "
          "+ matrix live/drift/unpinned/empty 4-branch)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state-dir", default=str(HOME / "lab-archive" / "state"))
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    return run(args.state_dir)


if __name__ == "__main__":
    sys.exit(main())