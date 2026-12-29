#!/usr/bin/env python3
"""pin-gate-matrix.py - re-derive the memo#52 enforcement matrix from live sources.

Three sides, all read-only:
  1. PROMPT PINS  - parse the digest job's 'Fields:' spec (jobs.json f4e3df0 Step 2b)
                    and classify each field pin: closed-vocab / pattern / type-only.
  2. BUILD GATES  - detect per-field gates in validate-dataset.py check() source.
  3. LIVE DRIFT   - vocab-drift.py --json for actors/sector; inline corpus checks
                    for date/category/countries/cve_ids/sources/title/summary.

Modes:
  (default)      print the matrix; rc0 = derivable.
  --check        compare against the memo#52 EXPECTED matrix; rc1 on any
                 divergence (prompt edit, gate edit, or drift-state change).

stdlib only. Append-only consumer; writes nothing except stdout.
"""
import json, re, subprocess, sys, os

HOME = os.path.expanduser("~")
JOBS = f"{HOME}/.hermes/cron/jobs.json"
VALIDATE = f"{HOME}/lab-archive/bin/validate-dataset.py"
VOCAB_DRIFT = f"{HOME}/lab-archive/bin/vocab-drift.py"
CORPUS = f"{HOME}/.hermes/cache/threat-dataset/incidents.jsonl"
FIELDS = ["date", "category", "title", "actors", "sector",
          "countries", "cve_ids", "sources", "summary"]

# ---- memo#52 expected matrix (hand-adjudicated 2026-12-29 13:55 CET) ----
# pin class: closed | pattern | type-only ; gate: True/False ; drift: zero|present|n/a
EXPECTED = {
    "date":      ("pattern", True,  "zero"),     # ISO format pin + DATE_RE gate
    "category":  ("closed",  True,  "zero"),     # vocab pin + CATEGORY_VOCAB gate (shipped 14:0x)
    "title":     ("type",    True,  "zero"),     # string pin + non-empty gate
    "actors":    ("type",    True,  "present"),  # open array pin + list gate; drift instrumented
    "sector":    ("type",    True,  "present"),  # open array pin + list gate; drift instrumented
    "countries": ("type",    True,  "present"),  # open array pin + list gate; ISO/name mixture
    "cve_ids":   ("pattern", True,  "zero"),     # CVE-YYYY-NNNNN pin + CVE_RE gate
    "sources":   ("pattern", True,  "zero"),     # URL pin + http-prefix gate
    "summary":   ("type",    True,  "zero"),     # one-line pin + non-empty gate
}


def parse_prompt_pins():
    """Return {field: pin_descriptor} from the digest job prompt."""
    d = json.load(open(JOBS))
    prompt = None
    for j in d["jobs"]:
        if j["id"].startswith("f4e3df0"):
            prompt = j["prompt"]
            break
    if prompt is None:
        sys.exit("pin-gate-matrix: digest job f4e3df0 not found")
    m = re.search(r"Fields:\s*(.+?)\.\s*Append-only", prompt, re.S)
    if not m:
        sys.exit("pin-gate-matrix: 'Fields:' spec not found in prompt")
    spec = m.group(1)
    pins = {}
    # split on ', ' at top level: field descriptors are 'name (descriptor)'
    for fm in re.finditer(r"(\w+)\s*\(([^()]*(?:\([^()]*\))?[^()]*)\)", spec):
        pins[fm.group(1)] = fm.group(2).strip()
    return pins


def classify_pin(field, desc):
    """closed-vocab / pattern / type-only from the pin descriptor text."""
    dl = desc.lower()
    if "|" in desc and re.search(r"[a-z]+\|[a-z]+", dl):
        return "closed"
    if "cve-yyy" in dl or "url" in dl or "iso" in dl:
        return "pattern"
    return "type"


def detect_gates():
    """Per-field gate presence detected from validate-dataset.py source."""
    src = open(VALIDATE).read()
    gates = {}
    # date: DATE_RE + fromisoformat
    gates["date"] = bool(re.search(r"DATE_RE\.match\(str\(d\)\)", src))
    # title/summary/category non-empty string gate
    _str_gate = bool(re.search(r'for key in \("title", "summary", "category"\)', src))
    gates["title"] = gates["summary"] = gates["category"] = _str_gate
    # category closed-vocab gate
    gates["category"] = gates["category"] and bool(
        re.search(r"CATEGORY_VOCAB", src))
    # list-type gates per LIST_FIELDS member
    lf = re.search(r"LIST_FIELDS\s*=\s*\[([^\]]*)\]", src)
    members = re.findall(r'"(\w+)"', lf.group(1)) if lf else []
    for f in ("actors", "sector", "countries", "cve_ids", "sources"):
        gates[f] = f in members and bool(
            re.search(r"for key in LIST_FIELDS", src))
    return gates


def live_drift():
    """Drift state per field from vocab-drift json + inline corpus checks."""
    drift = {}
    recs = [json.loads(l) for l in open(CORPUS) if l.strip()]
    n = len(recs)
    # vocab-drift instrument: actors + sector
    try:
        out = subprocess.run([sys.executable, VOCAB_DRIFT, CORPUS, "--json"],
                             capture_output=True, text=True, timeout=60)
        vd = json.loads(out.stdout)
        drift["actors"] = "present" if vd["summary"]["actor_drift"] else "zero"
        drift["sector"] = "present" if (vd["summary"]["sector_variants"]
                                        or vd["summary"]["sector_unmapped"]) else "zero"
    except Exception as e:
        drift["actors"] = drift["sector"] = f"error:{type(e).__name__}"
    # date: format violations
    date_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    drift["date"] = "present" if any(not date_re.match(str(r.get("date", "")))
                                     for r in recs) else "zero"
    # category: closed-vocab violations
    drift["category"] = "present" if any(
        r.get("category") not in {"vuln", "government", "sweden"}
        for r in recs if r.get("category")) else "zero"
    # countries: ISO-2 vs full-name mixture (the documented drift axis)
    iso = re.compile(r"^[A-Z]{2}$")
    coded = sum(1 for r in recs for c in (r.get("countries") or [])
                if isinstance(c, str) and iso.match(c))
    named = sum(1 for r in recs for c in (r.get("countries") or [])
                if isinstance(c, str) and not iso.match(c))
    drift["countries"] = "present" if (coded and named) else "zero"
    # cve_ids / sources / title / summary: gate-violation counts inline
    cve_re = re.compile(r"^CVE-\d{4}-\d+$")
    drift["cve_ids"] = "present" if any(
        not cve_re.match(c) for r in recs
        for c in (r.get("cve_ids") or []) if isinstance(c, str)) else "zero"
    drift["sources"] = "present" if any(
        not str(s).startswith("http") for r in recs
        for s in (r.get("sources") or []) if isinstance(s, str)) else "zero"
    drift["title"] = "present" if any(
        not isinstance(r.get("title"), str) or not r.get("title").strip()
        for r in recs) else "zero"
    drift["summary"] = "present" if any(
        not isinstance(r.get("summary"), str) or not r.get("summary").strip()
        for r in recs) else "zero"
    return drift, n


def main():
    check_mode = "--check" in sys.argv
    pins = parse_prompt_pins()
    gates = detect_gates()
    drift, n = live_drift()
    missing = [f for f in FIELDS if f not in pins]
    if missing:
        print(f"pin-gate-matrix: WARNING prompt spec missing fields: {missing}")
    rows = []
    divergences = []
    for f in FIELDS:
        pin_cls = classify_pin(f, pins.get(f, ""))
        gate = gates.get(f, False)
        dr = drift.get(f, "?")
        rows.append((f, pins.get(f, "?"), pin_cls, gate, dr))
        if check_mode:
            exp = EXPECTED[f]
            got = (pin_cls, gate, dr)
            if got != exp:
                divergences.append(f"{f}: expected {exp} got {got}")
    w = max(len(r[1]) for r in rows) + 2
    print(f"pin-gate-matrix @ n={n} ({'CHECK' if check_mode else 'report'})")
    print(f"{'field':<10} {'pin':<{w}} {'class':<8} {'gate':<6} drift")
    for f, p, c, g, d in rows:
        print(f"{f:<10} {p:<{w}} {c:<8} {str(g):<6} {d}")
    if check_mode:
        if divergences:
            print(f"\nDIVERGENCES ({len(divergences)}):")
            for dv in divergences:
                print(f"  {dv}")
            return 1
        print("\nMATRIX MATCHES memo#52 EXPECTED")
    return 0


if __name__ == "__main__":
    sys.exit(main())