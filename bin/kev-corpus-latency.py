#!/usr/bin/env python3
"""kev-corpus-latency.py — corpus-side KEV join (project kev-corpus-latency, menu-a).

Complements cve-kev-crossref.py (membership/batch/alignment) and kev-cadence.py
(catalog-side cadence): this tool measures the TIME relationship between the
incident corpus and the KEV catalog:

  1. MEMBERSHIP  how many distinct corpus cve_ids appear in KEV.
  2. LAG         per-CVE interval: earliest corpus record date -> KEV dateAdded.
                 Negative lag = the CVE was already in KEV BEFORE the incident
                 was reported into the corpus (corpus is downstream of the
                 catalog); positive = corpus reported first.
  3. CADENCE     dateAdded histogram over a recent window (batch structure).

KEV source: newest existing local copy among known paths. Stdlib only, read-only.
Exit 0 = clean, 2 = findings present, 1 = error.
"""
import json, os, sys, datetime, collections

DS = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
KEV_CANDIDATES = [
    "~/.hermes/cache/kev-watch/kev_latest.json",
    "~/.hermes/cache/scratch/kev.json",
    "~/.hermes/cache/kev-watch/kev.json",
    "~/lab-recon/cache/kev.json",
]
CADENCE_WINDOW_DAYS = 60


def newest_kev():
    best, best_m = None, -1
    for p in KEV_CANDIDATES:
        pp = os.path.expanduser(p)
        if os.path.exists(pp):
            m = os.path.getmtime(pp)
            if m > best_m:
                best, best_m = pp, m
    return best


def main():
    kev_path = newest_kev()
    if not kev_path:
        print("ERROR: no local KEV copy found")
        return 1
    kev = json.load(open(kev_path))
    entries = kev.get("vulnerabilities", kev if isinstance(kev, list) else [])
    by_id = {}
    for e in entries:
        cid = e.get("cveID", "")
        if cid and cid not in by_id:
            by_id[cid] = e
    print("KEV copy: %s  entries=%d distinct=%d" % (kev_path, len(entries), len(by_id)))

    recs = [json.loads(l) for l in open(DS)]
    first_seen = {}
    for r in recs:
        c = r.get("cve_ids")
        if isinstance(c, str):
            c = [c]
        d = r.get("date", "")
        for x in (c or []):
            x = x.strip()
            if x and (x not in first_seen or d < first_seen[x]):
                first_seen[x] = d
    print("corpus: %d records, %d distinct CVEs" % (len(recs), len(first_seen)))

    in_kev = sorted(c for c in first_seen if c in by_id)
    absent = sorted(c for c in first_seen if c not in by_id)
    print("\n== MEMBERSHIP == %d/%d corpus CVEs in KEV" % (len(in_kev), len(first_seen)))
    if absent:
        print("absent (%d): %s" % (len(absent), ", ".join(absent)))

    print("\n== LAG (earliest record date -> KEV dateAdded, days; negative = KEV first) ==")
    lags, unparsed = [], []
    for c in in_kev:
        rd, da = first_seen[c], by_id[c].get("dateAdded", "")
        try:
            lag = (datetime.date.fromisoformat(da) - datetime.date.fromisoformat(rd)).days
        except ValueError:
            unparsed.append((c, rd, da))
            continue
        lags.append((c, rd, da, lag))
    if lags:
        vals = sorted(l for *_, l in lags)
        neg = sum(1 for l in vals if l < 0)
        zero = sum(1 for l in vals if l == 0)
        pos = sum(1 for l in vals if l > 0)
        print("  n=%d negative=%d same-day=%d positive=%d" % (len(vals), neg, zero, pos))
        print("  min=%d median=%d max=%d" % (vals[0], vals[len(vals) // 2], vals[-1]))
        for c, rd, da, l in sorted(lags, key=lambda t: t[3])[:8]:
            print("  %s: rec %s -> KEV %s  lag %+dd" % (c, rd, da, l))
    for c, rd, da in unparsed:
        print("  UNPARSED %s rd=%r da=%r" % (c, rd, da))

    today = datetime.date.today()
    cutoff = today - datetime.timedelta(days=CADENCE_WINDOW_DAYS)
    hist = collections.Counter()
    for e in by_id.values():
        try:
            d = datetime.date.fromisoformat(e.get("dateAdded", ""))
        except ValueError:
            continue
        if d >= cutoff:
            hist[d.isoformat()] += 1
    print("\n== CADENCE == dateAdded histogram, last %dd (to %s)" % (CADENCE_WINDOW_DAYS, today))
    print("  window total: %d additions" % sum(hist.values()))
    for d in sorted(hist):
        print("  %s %4d %s" % (d, hist[d], "#" * min(hist[d], 60)))

    # findings -> exit code
    findings = bool(absent or lags)
    return 2 if findings else 0


if __name__ == "__main__":
    sys.exit(main())