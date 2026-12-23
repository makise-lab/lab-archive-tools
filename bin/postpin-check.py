#!/usr/bin/env python3
"""postpin-check.py - mechanical post-pin slicing for the 12-23 falsification.

The SECTOR-PIN / CONTRACT-PIN checks are scoped to records appended AFTER
the 12-23 07:30 digest. The date field cannot identify post-pin records
(re-coverage appends carry the ORIGINAL event date), so the only reliable
slice boundary is the corpus line count at snapshot time.

Modes:
  --snapshot   Record current line count + prefix hash to
               state/postpin-baseline.json (atomic tmp+replace).
               Run BEFORE the 07:30 digest.
  --check      Slice records appended after the snapshot, run the
               validate-dataset per-record semantics on the slice, and
               print SECTOR-PIN / CONTRACT-PIN verdicts.
               NO GROWTH (slice empty) -> VACUOUS, per the
               holiday-vacuity clause (quiet digest day).
  --selftest   4 synthetic scenarios, no corpus needed.

Exit: 0 = PASS or NO-GROWTH, 1 = FALSIFIED, 2 = usage/state error.
Stdlib only. Imports validate-dataset.py constants so check semantics
cannot drift from the validator.
"""
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.dirname(HERE)
CORPUS = "/home/hermes/.hermes/cache/threat-dataset/incidents.jsonl"
STATE = os.path.join(ARCHIVE, "state", "postpin-baseline.json")


def _validator():
    spec = importlib.util.spec_from_file_location(
        "vd", os.path.join(HERE, "validate-dataset.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def atomic_write(path, obj):
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def sha_lines(path, n=None):
    h = hashlib.sha256()
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if n is not None and i > n:
                break
            h.update(line.encode("utf-8"))
    return h.hexdigest()


def count_lines(path):
    n = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                n += 1
    return n


def do_snapshot():
    if not os.path.exists(CORPUS):
        print(f"ERROR: corpus missing: {CORPUS}")
        return 2
    n = count_lines(CORPUS)
    obj = {
        "count": n,
        "prefix_sha256": sha_lines(CORPUS, n),
        "snapshot_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": "slice boundary for 12-23 post-pin falsification (pre-digest)",
    }
    atomic_write(STATE, obj)
    print(f"SNAPSHOT: {n} records, prefix sha {obj['prefix_sha256'][:16]}...")
    print(f"written: {STATE}")
    return 0


def slice_records(mod, baseline_n):
    """Return (pre_recs, slice_recs, drift_flag). recs are (lineno, rec)."""
    all_recs = mod.load(CORPUS)
    if len(all_recs) <= baseline_n:
        return all_recs, [], False
    pre, post = all_recs[:baseline_n], all_recs[baseline_n:]
    # append-only guard: the first baseline_n lines must be unchanged
    drift = sha_lines(CORPUS, baseline_n) != _prefix_sha(STATE)
    return pre, post, drift


def _prefix_sha(state_path):
    try:
        with open(state_path, encoding="utf-8") as f:
            return json.load(f).get("prefix_sha256", "")
    except (json.JSONDecodeError, OSError):
        return ""


def check_record(mod, lineno, rec, seen_dup):
    """Mirror of validate-dataset.check() per-record logic. Returns issues."""
    issues = []
    tag = f"incidents.jsonl:{lineno}"
    if "__parse_error__" in rec:
        return [f"{tag}: JSON parse error: {rec['__parse_error__']}"]
    for key in mod.REQUIRED:
        if key not in rec:
            issues.append(f"{tag}: missing field '{key}'")
    d = rec.get("date", "")
    import re as _re
    from datetime import date as _date
    if not mod.DATE_RE.match(str(d)):
        issues.append(f"{tag}: bad date format {d!r}")
    else:
        try:
            _date.fromisoformat(d)
        except ValueError:
            issues.append(f"{tag}: impossible date {d!r}")
    for key in ("title", "summary", "category"):
        v = rec.get(key)
        if not isinstance(v, str) or not v.strip():
            issues.append(f"{tag}: field '{key}' not a non-empty string")
    for key in mod.LIST_FIELDS:
        v = rec.get(key)
        if not isinstance(v, list):
            issues.append(f"{tag}: field '{key}' not a list")
        elif any(not isinstance(x, str) or not x.strip() for x in v):
            issues.append(f"{tag}: field '{key}' has empty/non-string entries")
    for s in rec.get("sources", []) if isinstance(rec.get("sources"), list) else []:
        if not str(s).startswith("http"):
            issues.append(f"{tag}: source not a URL: {s!r}")
    for c in rec.get("cve_ids", []) if isinstance(rec.get("cve_ids"), list) else []:
        if not mod.CVE_RE.match(str(c)):
            issues.append(f"{tag}: bad CVE id shape: {c!r}")
    dupkey = (rec.get("date"), rec.get("title"))
    if dupkey in seen_dup:
        issues.append(f"{tag}: duplicate (date,title) also at line {seen_dup[dupkey]}")
    return issues


def do_check():
    if not os.path.exists(STATE):
        print("ERROR: no snapshot found. Run --snapshot BEFORE the 07:30 digest.")
        return 2
    mod = _validator()
    with open(STATE, encoding="utf-8") as f:
        base = json.load(f)
    baseline_n = base["count"]
    pre, post, drift = slice_records(mod, baseline_n)
    seen_dup = {}
    for lineno, rec in pre:
        if "__parse_error__" not in rec:
            seen_dup.setdefault((rec.get("date"), rec.get("title")), lineno)

    print(f"baseline: {baseline_n} records (snapshot {base['snapshot_utc']})")
    if drift:
        print("WARNING: prefix drift - first %d lines changed since snapshot "
              "(append-only convention violated?)" % baseline_n)
    if not post:
        print("NO GROWTH: 0 records appended since snapshot -> VACUOUS "
              "(holiday-vacuity clause: quiet digest day; do NOT flip to PASS "
              "without noting vacuity)")
        return 0

    sector_str = []
    contract_issues = []
    for lineno, rec in post:
        issues = check_record(mod, lineno, rec, seen_dup)
        seen_dup.setdefault((rec.get("date"), rec.get("title")), lineno)
        for iss in issues:
            if "field 'sector' not a list" in iss:
                sector_str.append(iss)
            else:
                contract_issues.append(iss)

    print(f"slice: {len(post)} records appended (lines {post[0][0]}..{post[-1][0]})")
    rc = 0
    # SECTOR-PIN
    if sector_str:
        print("SECTOR-PIN: FALSIFIED (%d sector:str post-pin records)" % len(sector_str))
        for i in sector_str:
            print("  -", i)
        rc = 1
    else:
        print("SECTOR-PIN: PASS (0 sector:str on post-pin records)")
    # CONTRACT-PIN
    if contract_issues:
        print("CONTRACT-PIN: FALSIFIED (%d issues)" % len(contract_issues))
        for i in contract_issues:
            print("  -", i)
        rc = 1
    else:
        print("CONTRACT-PIN: PASS (0 missing-field / 0 new type issues post-pin)")
    # advisory near-dups involving slice members (DEDUP-RECOV input)
    try:
        pairs = mod.near_duplicates([(ln, r) for ln, r in pre + post])
        slice_lines = {ln for ln, _ in post}
        title2lines = {}
        for ln, r in pre + post:
            title2lines.setdefault(r.get("title", ""), []).append(ln)
        involved = [p for p in pairs
                    if any(ln in slice_lines for t in (p[1], p[2])
                           for ln in title2lines.get(t, []))]
        if involved:
            print("DEDUP-RECOV advisory: %d near-dup pair(s) involve a post-pin record:"
                  % len(involved))
            for p in involved:
                print("  ~ %s  %r <-> %r" % p)
        else:
            print("DEDUP-RECOV advisory: no near-dup pair involves a post-pin record")
    except Exception as e:  # advisory only
        print(f"DEDUP-RECOV advisory: skipped ({type(e).__name__}: {e})")
    return rc


def selftest():
    mod = _validator()
    failures = 0

    def scenario(name, baseline_recs, new_recs, expect):
        """expect: ('NOGROWTH'|'PASS'|'FALSIFIED', must_contain_substrings)"""
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False,
                                         encoding="utf-8") as f:
            for r in baseline_recs + new_recs:
                f.write(json.dumps(r) + "\n")
            path = f.name
        # monkeypatch corpus path
        global CORPUS
        saved, CORPUS = CORPUS, path
        try:
            pre = [(i, r) for i, r in enumerate(baseline_recs, 1)]
            post = [(i, r) for i, r in enumerate(new_recs, len(baseline_recs) + 1)]
            seen = {}
            for ln, r in pre:
                seen.setdefault((r.get("date"), r.get("title")), ln)
            ss, ci = [], []
            for ln, r in post:
                for iss in check_record(mod, ln, r, seen):
                    seen.setdefault((r.get("date"), r.get("title")), ln)
                    (ss if "field 'sector' not a list" in iss else ci).append(iss)
            if not new_recs:
                got = "NOGROWTH"
            elif ss or ci:
                got = "FALSIFIED"
            else:
                got = "PASS"
            ok = got == expect[0] and all(
                any(s in i for i in ss + ci) for s in expect[1])
            print(("  ok  " if ok else "  FAIL") + f" {name} -> {got}")
            return ok
        finally:
            CORPUS = saved
            os.unlink(path)

    good = {"date": "2026-12-23", "category": "vuln", "title": "t1",
            "actors": [], "sector": ["government"], "countries": ["SE"],
            "cve_ids": [], "sources": ["https://x.example/a"], "summary": "s1"}
    bad_sector = dict(good, title="t2", sector="government")
    bad_missing = dict(good, title="t3")
    del bad_missing["summary"]
    bad_missing.pop("summary", None)

    r1 = scenario("clean slice -> PASS", [good], [dict(good, title="t2c")],
                  ("PASS", []))
    r2 = scenario("sector:str -> FALSIFIED", [good], [bad_sector],
                  ("FALSIFIED", ["sector"]))
    r3 = scenario("missing field -> FALSIFIED", [good],
                  [{k: v for k, v in good.items() if k != "summary"
                    } | {"title": "t4"}], ("FALSIFIED", ["summary"]))
    r4 = scenario("no growth -> NOGROWTH", [good], [], ("NOGROWTH", []))
    failures = sum(1 for r in (r1, r2, r3, r4) if not r)
    print(f"selftest: {4 - failures}/4 ok")
    return 0 if failures == 0 else 1


def main():
    args = sys.argv[1:]
    if "--snapshot" in args:
        sys.exit(do_snapshot())
    if "--check" in args:
        sys.exit(do_check())
    if "--selftest" in args:
        sys.exit(selftest())
    print(__doc__)
    sys.exit(2)


if __name__ == "__main__":
    main()