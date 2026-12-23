#!/usr/bin/env python3
"""corpus-temporal.py - temporal archaeology on incidents.jsonl (menu-a, stdlib only).

All prior corpus analyses were CROSS-SECTIONAL (coverage, vocab, dup-pairs,
link-rot). This tool answers the temporal questions:

  T1 daily histogram   - events per event-date, gap days inside the window
  T2 inter-arrival     - gaps between consecutive event dates (mean/median/max)
  T3 same-day fan-out  - days where ONE source supplies >=3 events (burst
                         signature; cf supplier-breach-clustering fan-out)
  T4 recurrence         - actors/countries/sectors on >=2 DISTINCT days
                         (persistence vs one-shot signal)
  T5 position-vs-date   - append order vs event date (backfill structure;
                         RE-COVERAGE class appends late-dated events)

Writes state/corpus-temporal.json (atomic) for future-tick trend comparison.
Read-only on the corpus. Exit 0 always (analysis tool, not a gate).
"""
import json, os, sys, collections, datetime, statistics

LAB = os.path.expanduser("~/lab-archive")
CORPUS = os.path.expanduser("~/.hermes/cache/threat-dataset/incidents.jsonl")
STATE = os.path.join(LAB, "state", "corpus-temporal.json")


def load():
    recs = []
    with open(CORPUS) as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            r["_idx"] = i
            recs.append(r)
    return recs


def d(s):
    return datetime.date.fromisoformat(s)


def main():
    recs = load()
    n = len(recs)
    dated = [r for r in recs if r.get("date")]
    dates = sorted(d(r["date"]) for r in dated)
    span_lo, span_hi = dates[0], dates[-1]
    span_days = (span_hi - span_lo).days + 1

    # T1 daily histogram + gap days
    per_day = collections.Counter(r["date"] for r in dated)
    all_days = [span_lo + datetime.timedelta(days=k) for k in range(span_days)]
    gap_days = [x.isoformat() for x in all_days if x.isoformat() not in per_day]

    # T2 inter-arrival (between consecutive DISTINCT event dates)
    distinct = sorted(per_day)
    gaps = [(d(distinct[i + 1]) - d(distinct[i])).days for i in range(len(distinct) - 1)]
    inter = {
        "n_distinct_days": len(distinct),
        "mean_gap": round(statistics.mean(gaps), 2) if gaps else None,
        "median_gap": statistics.median(gaps) if gaps else None,
        "max_gap": max(gaps) if gaps else None,
        "max_gap_between": (distinct[gaps.index(max(gaps))], distinct[gaps.index(max(gaps)) + 1]) if gaps else None,
    }

    # T3 same-day single-source fan-out (>=3 events from one source on one day)
    fanout = []
    by_day_src = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in dated:
        for s in r.get("sources", []):
            by_day_src[r["date"]][s].append(r["_idx"])
    for day, srcs in sorted(by_day_src.items()):
        for s, idxs in srcs.items():
            if len(idxs) >= 3:
                fanout.append({"date": day, "source": s, "n": len(idxs), "idx": idxs})

    # T4 recurrence across distinct days
    def recur(field):
        m = collections.defaultdict(set)
        for r in dated:
            v = r.get(field)
            vals = v if isinstance(v, list) else ([v] if v else [])
            for x in vals:
                if x:
                    m[str(x)].add(r["date"])
        return {k: sorted(v) for k, v in m.items() if len(v) >= 2}

    recurrence = {
        "actors": recur("actors"),
        "countries": recur("countries"),
        "sectors": recur("sector"),
    }

    # T5 position vs date: how often is an appended record dated EARLIER than
    # the previous record? (backfill / late-append signature)
    backfills = 0
    order = sorted(recs, key=lambda r: r["_idx"])
    prev = None
    for r in order:
        if r.get("date") and prev and r["date"] < prev:
            backfills += 1
        if r.get("date"):
            prev = r["date"] if prev is None or r["date"] >= prev else prev
    # simpler robust metric: count records whose date < max date seen so far
    backfill2 = 0
    seen_max = ""
    for r in order:
        dt = r.get("date")
        if dt:
            if dt < seen_max:
                backfill2 += 1
            seen_max = max(seen_max, dt)

    out = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "n_records": n,
        "n_dated": len(dated),
        "window": [span_lo.isoformat(), span_hi.isoformat()],
        "window_days": span_days,
        "t1_per_day": dict(sorted(per_day.items())),
        "t1_gap_days": gap_days,
        "t2_inter_arrival": inter,
        "t3_same_day_fanout": fanout,
        "t4_recurrence": recurrence,
        "t5_backfill_records": backfill2,
    }

    # persist for trend comparison (atomic)
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, STATE)

    # human report
    print(f"corpus-temporal: {n} recs ({len(dated)} dated), window {span_lo}..{span_hi} ({span_days}d)")
    print(f"T1 per-day: {dict(sorted(per_day.items()))}")
    print(f"T1 gap days ({len(gap_days)}): {gap_days}")
    print(f"T2 inter-arrival: {inter}")
    print(f"T3 same-day fan-out (>=3 per source/day): {len(fanout)}")
    for fo in fanout:
        print(f"   {fo['date']} {fo['source']} n={fo['n']} idx={fo['idx']}")
    for k, v in recurrence.items():
        print(f"T4 recurrence {k} (>=2 distinct days): {len(v)}")
        for name, days in sorted(v.items(), key=lambda x: -len(x[1]))[:8]:
            print(f"   {name}: {len(days)} days {days}")
    print(f"T5 records appended with earlier date (backfill/late-append): {backfill2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())