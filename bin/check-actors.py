#!/usr/bin/env python3
"""check-actors.py - permanent actor-string hygiene checker (stdlib only).

Classifies every actor string in incidents.jsonl against the actors.json
alias table (canonical + variants), flags unmapped strings with a token-match
family suggestion, compares declared n_records against observed counts, and
checks the internal consistency of the kev_coverage cross-reference against
the dataset's CVE set. Read-only; informational; exit 0 unless a hard error.

Usage: python3 check-actors.py
"""
import json
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "site" / "data"
CVE_RE = re.compile(r"CVE-\d{4}-\d{4,}")


def load():
    incidents = [json.loads(l) for l in (DATA / "incidents.jsonl").read_text().splitlines() if l.strip()]
    actors = json.loads((DATA / "actors.json").read_text())
    return incidents, actors


def main():
    incidents, actors = load()
    alias = {}
    for a in actors.get("actors", []):
        canon = a.get("canonical", "?")
        alias[canon] = canon
        for v in a.get("variants", []):
            alias[v] = canon

    strings = {}
    for rec in incidents:
        for s in rec.get("actors") or []:
            s = str(s)
            strings[s] = strings.get(s, 0) + 1

    print("check-actors.py - actor string hygiene (read-only)")
    print(f"dataset: {len(incidents)} records, {sum(strings.values())} actor strings, {len(strings)} distinct spellings")

    # token sets per canonical (canonical name + all its variants)
    canon_tokens = {}
    for a in actors.get("actors", []):
        c = a.get("canonical", "?")
        words = set(re.findall(r"[a-z]{4,}", (c + " " + " ".join(a.get("variants", []))).lower()))
        canon_tokens[c] = words

    unmapped = []
    for s, n in sorted(strings.items()):
        if s in alias:
            print(f"MAPPED    {s!r} -> {alias[s]}  x{n}")
        else:
            toks = set(re.findall(r"[a-z]{4,}", s.lower()))
            fam = next((c for c, w in canon_tokens.items() if toks & w), None)
            unmapped.append((s, n, fam))
            print(f"UNMAPPED  {s!r} x{n}" + (f"  -> likely '{fam}' family (token match)" if fam else "  -> distinct/unrecognized"))

    # declared n_records vs observed (strict) per canonical
    for a in actors.get("actors", []):
        canon = a.get("canonical", "?")
        strict = sum(n for s, n in strings.items() if alias.get(s) == canon)
        declared = a.get("n_records")
        flag = "" if declared == strict else f"  <-- declared {declared}, strict observed {strict}"
        print(f"n_records    {canon!r}{flag}")

    # loose family counts (informational: unmapped strings sharing tokens)
    for s, n, fam in unmapped:
        if fam:
            strict = sum(nn for ss, nn in strings.items() if alias.get(ss) == fam)
            print(f"family-loose {fam!r}: strict {strict} + unmapped '{s}' x{n} = {strict + n} records touch this family")

    # kev_coverage internal consistency vs dataset CVEs
    kev = actors.get("kev_coverage", {})
    covered = {e.get("cve_id") for e in kev.get("actor_cve_map", [])} | set(kev.get("unattributed_kev_cves", []))
    ds_cves = set()
    for rec in incidents:
        ds_cves |= set(CVE_RE.findall(json.dumps(rec)))
    missing = sorted(ds_cves - covered)
    print(f"kev_coverage    updated={actors.get('updated')!r}; dataset CVEs {len(ds_cves)}, cross-ref covers {len(covered & ds_cves)}")
    if missing:
        print(f"  GAP: dataset CVEs absent from cross-ref: {', '.join(missing)}")

    gaps = len(unmapped) + len(missing)
    print(f"RESULT: {len(unmapped)} unmapped string(s), {len(missing)} KEV cross-ref gap(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())