#!/usr/bin/env python3
"""corpus-172-hooks.py — executable C/D executors for the >=172-record recheck cluster.

Pre-build discipline (frozen-archive pattern): the corpus-172-readiness tool
recorded checks C and D as AD-HOC-REQUIRED with their methods in the state
files; this tool converts both into one command so the MET tick is pure
execution.

Check C (H22-1 / H-ITS-1, hook-verdicts.py :617 / incident-temporal-structure
  step2 method): source-domain classifier over every burst day; each burst day
  must classify as ADD (KEV/letter source present) or REPLAY (recap markers or
  same-day fuzzy-dup pairs dominant); a burst day that is NEITHER falsifies the
  reporting-clock thesis for that burst.
Check D (H23-1, hook-verdicts.py :630 / supplier-clock-coupling step1 method):
  day-type re-derivation (>=2 KEV/letter recs => ADD; >=2 recap markers =>
  REPLAY; else OTHER) + event-level fuzzy-title dedup (SequenceMatcher>=0.72,
  keep-first) + supplier-share comparison ADD vs OTHER; falsified if ADD share
  sits >15pp BELOW OTHER share.

Supplier classification is HEURISTIC here (vendor-token list from the
actor-role sidecar + memo#21 mechanism vocabulary); flagged per-event so the
MET tick can confirm rather than re-derive. Verdicts are PROVISIONAL below
172 records (the hooks arm at >=172).

Usage:
  python3 bin/corpus-172-hooks.py            # dry-run at current corpus size
  python3 bin/corpus-172-hooks.py --json     # machine-readable
"""
import json, os, re, sys
from difflib import SequenceMatcher
from urllib.parse import urlparse

LAB = os.path.expanduser("~/lab-archive")
CORPUS = os.path.join(LAB, "site", "data", "incidents.jsonl")
SIDECAR = os.path.join(LAB, "proposals", "actor-roles-draft-2026-12-23.json")
THRESHOLD = 172
BURST_MIN = 10          # a day with >= BURST_MIN records counts as a burst day
DUP_RATIO = 0.5         # same-day dup pairs >= 50% of a day's recs => dup-dominant

RECAP_RE = re.compile(r"recap|weekly|veckobrev|this week|uken", re.I)
SUPPLIER_RE = re.compile(r"supplier|subcontractor|leverant|underentrep", re.I)
NEWS_DOMAINS = ("bleepingcomputer", "thehackernews", "securityweek",
                "therecord", "zdnet", "cybersecuritynews", "govinfosecurity")


def load_corpus():
    recs = []
    with open(CORPUS) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


def load_vendor_tokens():
    """Vendor-role actor names from the sidecar, lowercased."""
    try:
        with open(SIDECAR) as f:
            d = json.load(f)
        recs = d if isinstance(d, list) else d.get("actors", d.get("records", []))
        toks = set()
        for r in recs:
            if isinstance(r, dict) and "vendor" in str(r.get("role", "")).lower():
                name = str(r.get("actor", r.get("name", ""))).lower().strip()
                if name:
                    toks.add(name)
        return toks
    except Exception:
        return set()


def domain_class(rec):
    """Classify one record by its source URLs (step2 method vocabulary)."""
    srcs = [s for s in rec.get("sources", []) if isinstance(s, str)]
    hosts = " ".join(urlparse(s).netloc.lower() for s in srcs)
    urls = " ".join(s.lower() for s in srcs)
    title = rec.get("title", "") + " " + rec.get("summary", "")
    if "cisa.gov" in hosts:
        return "KEV_CLOCK"
    if "cert.se" in hosts:
        return "CERT_SE_LETTER"
    if any(d in hosts for d in NEWS_DOMAINS):
        return "NEWS"
    if RECAP_RE.search(title) or "weekly/" in urls:
        return "AGG_REPLAY"
    return "OTHER"


def fuzzy_dups(titles):
    """Count same-day fuzzy-duplicate pairs (SequenceMatcher>=0.72, keep-first)."""
    pairs = 0
    used = [False] * len(titles)
    for i in range(len(titles)):
        for j in range(i + 1, len(titles)):
            if not used[j] and SequenceMatcher(None, titles[i].lower(),
                                               titles[j].lower()).ratio() >= 0.72:
                pairs += 1
                used[j] = True
    return pairs


def dedup_events(recs):
    """Fuzzy-title dedup keep-first (memo#21/#22 method); returns kept recs."""
    kept = []
    for r in recs:
        t = r.get("title", "").lower()
        if any(SequenceMatcher(None, t, k.get("title", "").lower()).ratio() >= 0.72
               for k in kept):
            continue
        kept.append(r)
    return kept


def is_supplier_event(rec, vendor_tokens):
    text = rec.get("title", "") + " " + rec.get("summary", "")
    if SUPPLIER_RE.search(text):
        return True, "mechanism-vocab"
    tl = text.lower()
    for v in vendor_tokens:
        if v and v in tl:
            return True, "vendor-token:" + v
    return False, ""


def main():
    args = sys.argv[1:]
    as_json = "--json" in args
    recs = load_corpus()
    n = len(recs)
    vendor_tokens = load_vendor_tokens()

    by_day = {}
    for r in recs:
        by_day.setdefault(r.get("date", "?"), []).append(r)

    # ---- per-day classification (shared by C and D) ----
    days = {}
    for day, rs in sorted(by_day.items()):
        classes = [domain_class(r) for r in rs]
        titles = [r.get("title", "") for r in rs]
        dups = fuzzy_dups(titles)
        kev_letter = sum(1 for c in classes if c in ("KEV_CLOCK", "CERT_SE_LETTER"))
        recap = sum(1 for c in classes if c == "AGG_REPLAY") + \
            sum(1 for r in rs if RECAP_RE.search(r.get("title", "") + " " + r.get("summary", "")))
        burst = len(rs) >= BURST_MIN
        # Check C verdict per burst day
        if burst:
            if kev_letter >= 1:
                c_verdict = "ADD"
            elif recap >= 2 or dups >= DUP_RATIO * len(rs):
                c_verdict = "REPLAY"
            else:
                c_verdict = "NEITHER"
        else:
            c_verdict = None
        # Check D day-type (recorded method)
        if kev_letter >= 2:
            daytype = "ADD"
        elif recap >= 2:
            daytype = "REPLAY"
        else:
            daytype = "OTHER"
        days[day] = {"n": len(rs), "classes": {c: classes.count(c) for c in set(classes)},
                     "dups": dups, "burst": burst, "c_verdict": c_verdict,
                     "daytype": daytype}

    # ---- Check C aggregate ----
    bursts = {d: v for d, v in days.items() if v["burst"]}
    c_neither = {d: v for d, v in bursts.items() if v["c_verdict"] == "NEITHER"}
    c_verdict = ("FALSIFIED-FOR-BURST " + ",".join(sorted(c_neither)) if c_neither
                 else "SURVIVES (all %d burst days ADD/REPLAY)" % len(bursts)) if bursts else "NO-BURST-DAY"

    # ---- Check D aggregate: event-level supplier share by daytype ----
    events = dedup_events(recs)
    share = {"ADD": [0, 0], "OTHER": [0, 0], "REPLAY": [0, 0]}  # [supplier, total]
    heuristic_flags = []
    for e in events:
        dt = days.get(e.get("date", "?"), {}).get("daytype", "OTHER")
        if dt not in share:
            dt = "OTHER"
        sup, why = is_supplier_event(e, vendor_tokens)
        share[dt][1] += 1
        if sup:
            share[dt][0] += 1
            heuristic_flags.append((e.get("date"), e.get("title", "")[:60], why))
    add_sh = share["ADD"][0] / share["ADD"][1] if share["ADD"][1] else None
    oth_sh = share["OTHER"][0] / share["OTHER"][1] if share["OTHER"][1] else None
    if add_sh is not None and oth_sh is not None:
        gap_pp = (add_sh - oth_sh) * 100
        d_verdict = ("FALSIFIED (ADD %.1f%% >15pp below OTHER %.1f%%)" % (add_sh * 100, oth_sh * 100)
                     if gap_pp < -15 else
                     "SURVIVES (ADD %.1f%% vs OTHER %.1f%%, gap %+.1fpp)" % (add_sh * 100, oth_sh * 100, gap_pp))
    else:
        gap_pp, d_verdict = None, "INSUFFICIENT-SAMPLE"

    provisional = n < THRESHOLD
    out = {
        "tool": "corpus-172-hooks", "corpus_records": n, "threshold": THRESHOLD,
        "gate": "MET" if not provisional else "PENDING (%d short)" % (THRESHOLD - n),
        "provisional": provisional,
        "events_after_dedup": len(events),
        "burst_days": {d: {"n": v["n"], "c_verdict": v["c_verdict"],
                           "classes": v["classes"]} for d, v in bursts.items()},
        "check_C_H22-1_H-ITS-1": c_verdict,
        "check_D_H23-1": {"add_share": add_sh, "other_share": oth_sh,
                          "gap_pp": gap_pp, "verdict": d_verdict,
                          "supplier_heuristic_flags": len(heuristic_flags)},
    }
    if as_json:
        print(json.dumps(out, indent=1))
    else:
        print("corpus-172-hooks | %d recs | gate %s%s" %
              (n, out["gate"], " PROVISIONAL" if provisional else ""))
        print("events after fuzzy-dedup: %d" % len(events))
        print("burst days (>= %d recs): %s" % (BURST_MIN, ", ".join(sorted(bursts)) or "none"))
        for d, v in sorted(bursts.items()):
            print("  %s n=%d c_verdict=%s classes=%s" % (d, v["n"], v["c_verdict"], v["classes"]))
        print("CHECK C (H22-1/H-ITS-1): %s" % c_verdict)
        print("CHECK D (H23-1): %s" % d_verdict)
        if heuristic_flags:
            print("supplier heuristic flags (%d):" % len(heuristic_flags))
            for f in heuristic_flags[:10]:
                print("  %s | %s | %s" % f)
        if provisional:
            print("NOTE: verdicts PROVISIONAL until corpus >= %d (tomorrow 07:30 digest expected to cross)." % THRESHOLD)
    return 0


if __name__ == "__main__":
    sys.exit(main())