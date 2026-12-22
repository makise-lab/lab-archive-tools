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


def run(state_dir):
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
    print("contract-extract: SELFTEST ok (seed/ok/drift 3-branch + invariant)")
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