#!/usr/bin/env python3
"""Validate incidents.jsonl against the digest Step 2b schema.

Stdlib only. Checks: required fields, date format/validity, non-empty
title/summary/category, closed category vocabulary, list-of-string typing
for list fields, URL shape
for sources, CVE id shape, duplicate (date,title) pairs, and equality of
the canonical copy vs the site copy. Exit 0 = clean, 1 = issues found.
"""
import itertools
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date

# --links mode: source-URL liveness (advisory). Browser UA because several
# outlets (dagensjuridik, namiq) sit behind WAF/bot detection.
LINK_UA = ("Mozilla/5.0 (X11; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0")
LINK_TIMEOUT = 12

CANON = "/home/hermes/.hermes/cache/threat-dataset/incidents.jsonl"
SITE = "/home/hermes/lab-archive/site/data/incidents.jsonl"

REQUIRED = ["date", "category", "title", "actors", "sector",
            "countries", "cve_ids", "sources", "summary"]
LIST_FIELDS = ["actors", "sector", "countries", "cve_ids", "sources"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CVE_RE = re.compile(r"^CVE-\d{4}-\d+$")

# Closed category vocabulary (category-axis-census memo#50; enforcement-layer-
# audit memo#52 F4 latent gap): the digest prompt pins category as a closed
# choice and the field shows zero drift 0/175 WITHOUT a build gate. This gate
# is the optional-insurance layer - a category outside the closed vocab
# signals prompt regression before it becomes vocab drift. Alarm-nonfatal via
# the build-archive.py validate wiring (memo#52 F2 convention).
CATEGORY_VOCAB = {"vuln", "government", "sweden"}

# Advisory near-duplicate heuristic: catches the same event recorded twice
# from different sources (aggregator vs primary press release) where the
# exact (date,title) key above misses it because wording differs.
NEARDUP_STOP = set(
    "the a an of on in for to and or at by ongoing cyber incident security "
    "new adds reported second".split()
)


def _title_tokens(title):
    t = CVE_RE.sub(" ", str(title).lower())
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return {w for w in t.split() if len(w) > 2 and w not in NEARDUP_STOP}


def near_duplicates(recs, threshold=0.6):
    """Return advisory (score, titleA, titleB) for same-date title pairs
    whose distinctive-token containment >= threshold. Advisory only; does
    not affect exit status."""
    pairs = []
    for (la, a), (lb, b) in itertools.combinations(recs, 2):
        if "__parse_error__" in a or "__parse_error__" in b:
            continue
        if a.get("date") != b.get("date"):
            continue
        ta, tb = _title_tokens(a.get("title")), _title_tokens(b.get("title"))
        if not ta or not tb:
            continue
        c = len(ta & tb) / min(len(ta), len(tb))
        if c >= threshold:
            pairs.append((round(c, 2), a.get("title", ""), b.get("title", "")))
    pairs.sort(reverse=True)
    return pairs


def load(path):
    recs = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                recs.append((i, json.loads(line)))
            except json.JSONDecodeError as e:
                recs.append((i, {"__parse_error__": str(e)}))
    return recs


def check(path):
    issues = []
    recs = load(path)
    seen = {}
    for lineno, rec in recs:
        tag = f"{path.split('/')[-2]}/{path.split('/')[-1]}:{lineno}"
        if "__parse_error__" in rec:
            issues.append(f"{tag}: JSON parse error: {rec['__parse_error__']}")
            continue
        for key in REQUIRED:
            if key not in rec:
                issues.append(f"{tag}: missing field '{key}'")
        d = rec.get("date", "")
        if not DATE_RE.match(str(d)):
            issues.append(f"{tag}: bad date format {d!r}")
        else:
            try:
                date.fromisoformat(d)
            except ValueError:
                issues.append(f"{tag}: impossible date {d!r}")
        for key in ("title", "summary", "category"):
            v = rec.get(key)
            if not isinstance(v, str) or not v.strip():
                issues.append(f"{tag}: field '{key}' not a non-empty string")
        cat = rec.get("category")
        if isinstance(cat, str) and cat.strip() and cat not in CATEGORY_VOCAB:
            issues.append(f"{tag}: category outside closed vocab: {cat!r}")
        for key in LIST_FIELDS:
            v = rec.get(key)
            if not isinstance(v, list):
                issues.append(f"{tag}: field '{key}' not a list")
            elif any(not isinstance(x, str) or not x.strip() for x in v):
                issues.append(f"{tag}: field '{key}' has empty/non-string entries")
        for s in rec.get("sources", []) if isinstance(rec.get("sources"), list) else []:
            if not s.startswith("http"):
                issues.append(f"{tag}: source not a URL: {s!r}")
        for c in rec.get("cve_ids", []) if isinstance(rec.get("cve_ids"), list) else []:
            if not CVE_RE.match(c):
                issues.append(f"{tag}: bad CVE id shape: {c!r}")
        dupkey = (rec.get("date"), rec.get("title"))
        if dupkey in seen:
            issues.append(f"{tag}: duplicate (date,title) also at line {seen[dupkey]}")
        else:
            seen[dupkey] = lineno
    return recs, issues


def _probe(url):
    """One GET attempt. Returns (status_str, detail)."""
    req = urllib.request.Request(url, headers={"User-Agent": LINK_UA})
    try:
        with urllib.request.urlopen(req, timeout=LINK_TIMEOUT) as r:
            return ("LIVE", str(r.status))
    except urllib.error.HTTPError as e:
        return ("HTTP", str(e.code))
    except Exception as e:
        return ("ERR", type(e).__name__)


def check_links(recs):
    """Advisory source-URL liveness over all unique sources. WAF-403 is
    flagged separately from dead links (bot-detection artifact, not a
    broken citation). One retry on non-LIVE/403 outcomes. Advisory only;
    does not affect exit status."""
    urls = sorted({s for _, rec in recs if "__parse_error__" not in rec
                   for s in rec.get("sources", []) if isinstance(s, str)})
    results = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(_probe, u): u for u in urls}
        for f, u in futs.items():
            results[u] = f.result()
    final = {}
    for u, (kind, detail) in results.items():
        if kind == "LIVE":
            final[u] = "LIVE"
        elif kind == "HTTP" and detail == "403":
            final[u] = "WAF-403"  # likely bot detection; verify manually
        else:
            # one retry for timeouts / 5xx / other errors
            k2, d2 = _probe(u)
            if k2 == "LIVE":
                final[u] = "LIVE"
            elif k2 == "HTTP" and d2 == "403":
                final[u] = "WAF-403"
            elif k2 == "HTTP":
                final[u] = f"DEAD-{d2}"
            else:
                final[u] = f"UNREACHABLE-{d2}"
    return urls, final


def main():
    links_mode = "--links" in sys.argv[1:]
    canon_recs, canon_issues = check(CANON)
    site_recs, site_issues = check(SITE)
    all_issues = canon_issues + site_issues

    # copy parity
    canon_raw = open(CANON, encoding="utf-8").read().strip()
    site_raw = open(SITE, encoding="utf-8").read().strip()
    if canon_raw != site_raw:
        all_issues.append("PARITY: site copy differs from canonical copy")

    print(f"records: canonical={len(canon_recs)} site={len(site_recs)}")
    # advisory near-duplicates (same event, different wording/source)
    nd = near_duplicates(site_recs)
    if nd:
        print(f"near-duplicates (advisory, not a failure): {len(nd)}")
        for score, ta, tb in nd:
            print(f"  ~ {score}  {ta[:60]!r} <-> {tb[:60]!r}")
    if all_issues:
        print(f"issues: {len(all_issues)}")
        for i in all_issues:
            print("  -", i)
    else:
        print("schema: OK (all required fields, shapes, and copy parity clean)")

    if links_mode:
        import urllib.error  # noqa: F401  (ensures module bound)
        urls, final = check_links(site_recs)
        counts = {}
        for v in final.values():
            counts[v.split("-")[0]] = counts.get(v.split("-")[0], 0) + 1
        print(f"source links (advisory): {len(urls)} unique URLs -> "
              + ", ".join(f"{k}={c}" for k, c in sorted(counts.items())))
        for u, v in sorted(final.items()):
            if v != "LIVE":
                print(f"  {v}: {u}")
    return 1 if all_issues else 0


if __name__ == "__main__":
    sys.exit(main())