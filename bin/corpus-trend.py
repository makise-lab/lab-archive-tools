#!/usr/bin/env python3
"""corpus-trend.py - window-aware trend instrument for the lab corpus (menu-a).

Re-runnable replacement for the one-shot year-end-corpus-retro (2026-12-30).
Reports: per-day record counts with weekday labels, ramp detection for the
sparse early period, category/sector/country composition, KEV-mention count,
top source domains, weekend/weekday split.

Window awareness: the corpus effective window starts at the first record date;
the first RAMP_DAYS days are flagged (retro finding 1: early period carries
~5 recs vs ~10/day after). Trend claims MUST be window-aware.

Usage: corpus-trend.py [--json] [--data PATH]
Exit codes: 0 = OK, 2 = input error. Stdlib only.
"""
import json, sys, os, argparse, statistics
from collections import Counter, defaultdict
from datetime import datetime, date

DEFAULT = os.path.expanduser("~/lab-archive/site/data/incidents.jsonl")
RAMP_DAYS = 6          # retro finding 1: first 6 days of effective window are sparse
RAMP_RATIO = 0.5       # a day below RAMP_RATIO * window median is flagged LOW/RAMP

def load(path):
    recs = []
    try:
        fh = open(path)
    except OSError as e:
        print(f"corpus-trend: INPUT ERROR: {e}", file=sys.stderr)
        sys.exit(2)
    with fh as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"corpus-trend: INPUT ERROR line {i}: {e}", file=sys.stderr)
                sys.exit(2)
    if not recs:
        print("corpus-trend: INPUT ERROR: no records", file=sys.stderr)
        sys.exit(2)
    return recs

def parse_date(r):
    try:
        return date.fromisoformat(r["date"])
    except Exception:
        return None

def analyze(recs):
    per_day = Counter()
    bad_dates = 0
    cat = Counter(); sec = Counter(); cty = Counter()
    kev = 0; kev_ids = 0
    domains = Counter()
    for r in recs:
        d = parse_date(r)
        if d is None:
            bad_dates += 1
            continue
        per_day[d] += 1
        cat[r.get("category", "?")] += 1
        for s in r.get("sector") or ["(none)"]:
            sec[s] += 1
        for c in r.get("countries") or ["(none)"]:
            cty[c] += 1
        blob = " ".join([r.get("title", ""), r.get("summary", "")]).lower()
        if "kev" in blob or "known exploited" in blob:
            kev += 1
        if r.get("cve_ids"):
            kev_ids += 1
        for src in r.get("sources") or []:
            try:
                host = src.split("//", 1)[-1].split("/", 1)[0]
                if host:
                    domains[host] += 1
            except Exception:
                pass
    days = sorted(per_day)
    return per_day, days, cat, sec, cty, kev, kev_ids, domains, bad_dates

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--data", default=DEFAULT)
    a = ap.parse_args()
    recs = load(a.data)
    per_day, days, cat, sec, cty, kev, kev_ids, domains, bad = analyze(recs)
    counts = [per_day[d] for d in days]
    median = statistics.median(counts) if counts else 0
    # date-based, not index-based: gap days (e.g. 12-09) would shift an index window
    from datetime import timedelta
    ramp_end = days[0] + timedelta(days=RAMP_DAYS - 1) if days else None
    # Convention alignment with weekday-presence-gate: today is excluded
    # (03:00 build precedes 07:30 digest -> today is incomplete by design);
    # weekend days are informational (retro finding 3: weekend ingestion shift).
    today = datetime.now().date()
    flags = []
    for d in days:
        if d == today:
            continue
        n = per_day[d]
        if ramp_end and d <= ramp_end:
            flags.append((d.isoformat(), n, "RAMP"))
        elif d.weekday() >= 5:
            if median and n < RAMP_RATIO * median:
                flags.append((d.isoformat(), n, "WKND-INFO"))
        elif median and n < RAMP_RATIO * median:
            flags.append((d.isoformat(), n, "LOW"))
    wk_days = [d for d in days if d.weekday() < 5]
    we_days = [d for d in days if d.weekday() >= 5]
    wk_mean = sum(per_day[d] for d in wk_days) / len(wk_days) if wk_days else 0
    we_mean = sum(per_day[d] for d in we_days) / len(we_days) if we_days else 0
    out = {
        "n_records": len(recs), "n_days": len(days),
        "window": [days[0].isoformat(), days[-1].isoformat()] if days else None,
        "median_daily": median,
        "weekday_mean": round(wk_mean, 2), "weekend_mean": round(we_mean, 2),
        "bad_dates": bad,
        "low_or_ramp_days": flags,
        "composition": {"category": dict(cat), "sector_top": dict(sec.most_common(10)),
                         "country_top": dict(cty.most_common(10))},
        "kev_mentions": kev, "records_with_cve_ids": kev_ids,
        "top_domains": dict(domains.most_common(10)),
    }
    if a.json:
        print(json.dumps(out, indent=1))
        return 0
    print(f"corpus-trend: n={out['n_records']} days={out['n_days']} window={out['window']}")
    print(f"median/day={median}  weekday-mean={out['weekday_mean']}  weekend-mean={out['weekend_mean']}  bad_dates={bad}")
    if flags:
        print("LOW/RAMP days:")
        for d, n, k in flags:
            print(f"  {d} {k} n={n}")
    else:
        print("LOW/RAMP days: none")
    print(f"KEV-mention recs={kev}  recs with cve_ids={kev_ids}")
    print("top domains:", ", ".join(f"{k}={v}" for k, v in out["top_domains"].items()))
    print("category:", ", ".join(f"{k}={v}" for k, v in sorted(cat.items(), key=lambda x: -x[1])))
    return 0

if __name__ == "__main__":
    sys.exit(main())
