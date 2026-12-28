#!/usr/bin/env python3
"""trigger-eta.py - two-factor trigger-ETA instrument (memo#36 rule made executable).

Given a threshold on an append-only log (alarm-ledger.jsonl by default), forecast
when it fires using the memo#36 model instead of naive calendar extrapolation:

    rows_per_day = N_builds_per_day x rows_per_build

Builds are decomposed timer (hourly :00/:01 UTC) vs ad-hoc (tick-driven);
the rate component is the recent median rows-per-build (inventory-aware,
since each newly wired gate adds ~1 row/build permanently - memo#36 F4).

Usage:
  trigger-eta.py [--metric rows|bytes] [--threshold N] [--file PATH]
                 [--lookback 7] [--quiet]

Backtest: prints per-day model-vs-observed deviation for observed days
(the memo#36 fit criterion: within +/-25% = model holds, else reopens).
"""
import argparse, json, os, sys, statistics
from datetime import datetime, timezone

STATE = os.path.expanduser("~/lab-archive/state")


def parse_build_ts(ts):
    # "2026-12-28 07:00 UTC"
    dt = datetime.strptime(ts.replace(" UTC", ""), "%Y-%m-%d %H:%M")
    return dt


def load_builds():
    rows = []
    p = os.path.join(STATE, "build-history.jsonl")
    with open(p) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                rows.append((parse_build_ts(r["ts"]), r.get("ts", "")))
            except Exception:
                continue
    return rows


def is_timer(dt):
    return dt.minute <= 1


def load_log_rows(path):
    """Return list of (datetime, bytes_len) per line of the log."""
    out = []
    with open(path, "rb") as f:
        for raw in f:
            if not raw.strip():
                continue
            # ledger rows carry an ISO ts field; generic fallback: end-of-line
            ts = None
            try:
                r = json.loads(raw)
                for k in ("ts", "retrieved_utc", "generated"):
                    if k in r and isinstance(r[k], str):
                        ts = r[k]
                        break
            except Exception:
                pass
            if ts:
                try:
                    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                except Exception:
                    dt = None
            else:
                dt = None
            out.append((dt, len(raw)))
    return out


def daily_counts(builds, log_rows, days_back):
    """Per-day (builds_timer, builds_adhoc, log_rows, log_bytes) for last days_back days."""
    today = max(b[0] for b in builds).date()
    from datetime import timedelta
    days = [today - timedelta(days=i) for i in range(days_back + 1)][::-1]
    bt = {d: 0 for d in days}; ba = {d: 0 for d in days}
    lr = {d: 0 for d in days}; lb = {d: 0 for d in days}
    for dt, _ in builds:
        d = dt.date()
        if d in bt:
            if is_timer(dt):
                bt[d] += 1
            else:
                ba[d] += 1
    for dt, n in log_rows:
        if dt is None:
            continue
        d = dt.date()
        if d in lr:
            lr[d] += 1
            lb[d] += n
    return days, bt, ba, lr, lb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metric", choices=["rows", "bytes"], default="rows")
    ap.add_argument("--threshold", type=int, default=None)
    ap.add_argument("--file", default=os.path.join(STATE, "alarm-ledger.jsonl"))
    ap.add_argument("--lookback", type=int, default=7)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    builds = load_builds()
    log_rows = load_log_rows(args.file)
    dated = [(dt, n) for dt, n in log_rows if dt is not None]
    if not dated:
        print("trigger-eta: no dated rows in", args.file); return 2
    days, bt, ba, lr, lb = daily_counts(builds, dated, args.lookback)

    # current value
    cur_val = len(dated) if args.metric == "rows" else sum(n for _, n in dated)
    cur_bytes = os.path.getsize(args.file)

    # thresholds: default to frozen-archive-style doubles of current
    thr = args.threshold
    if thr is None:
        thr = (300 if args.metric == "rows" else 1_000_000)

    # per-day observed rates; drop onset day (ledger may start mid-day -> contaminated rate)
    obs = []
    for d in days:
        b = bt[d] + ba[d]
        v = lr[d] if args.metric == "rows" else lb[d]
        if b > 0 and v > 0:
            obs.append((d, b, bt[d], ba[d], v, v / b))
    if len(obs) >= 2:
        obs = obs[1:]  # onset day excluded from both forecast basis and backtest priors

    # forecast components (recent-median, inventory-aware)
    recent = obs[-3:] if len(obs) >= 3 else obs
    rate_med = statistics.median([o[5] for o in recent]) if recent else 0
    # ad-hoc builds/day: median over recent 3 days (robust to stale burst days)
    recent_adhoc = [o[3] for o in recent] if recent else [0]
    adhoc_pd = statistics.median(recent_adhoc) if recent_adhoc else 0
    adhoc_mean = statistics.mean([o[3] for o in obs]) if obs else 0
    timer_pd = 24.0  # hourly timer is deterministic

    fut_rpd = (timer_pd + adhoc_pd) * rate_med
    # bounds: optimistic = timer-only; pessimistic = mean-adhoc (activity-driven upper)
    fut_opt = timer_pd * rate_med
    fut_pes = (timer_pd + max(adhoc_mean, adhoc_pd)) * rate_med

    remaining = thr - cur_val
    out = []
    out.append("trigger-eta: %s %s | current %d / threshold %d | remaining %d"
               % (os.path.basename(args.file), args.metric, cur_val, thr, remaining))
    out.append("rate components: rows_per_build median(recent 3d) %.1f | builds/day timer %.0f + adhoc %.1f (mean %dd)"
               % (rate_med, timer_pd, adhoc_pd, args.lookback))
    if remaining <= 0:
        out.append("VERDICT: THRESHOLD MET")
    elif fut_rpd <= 0:
        out.append("VERDICT: no forecast (no observed growth)")
    else:
        import math
        days_eta = remaining / fut_rpd
        out.append("FORECAST two-factor: %.0f %s/day -> ETA %.1f days (optimistic %.1f / pessimistic %.1f)"
                   % (fut_rpd, args.metric, days_eta, remaining / fut_opt, remaining / fut_pes))
        # calendar-naive comparison: overall mean rate x same build forecast
        allv = [o[4] for o in obs]
        naive_rate = statistics.mean(allv) / statistics.mean([o[1] for o in obs]) if obs else 0
        naive_rpd = naive_rate * (timer_pd + adhoc_pd)
        if naive_rpd > 0:
            out.append("  (calendar-naive mean-rate comparison: %.0f/day -> %.1f days)"
                       % (naive_rpd, remaining / naive_rpd))
    # backtest
    if not args.quiet and len(obs) >= 2:
        out.append("BACKTEST (model = trailing-median rate x that day's actual builds):")
        for i, (d, b, t_, a_, v, r_) in enumerate(obs):
            prior = obs[max(0, i - 3):i]
            if not prior:
                continue
            fm = statistics.median([o[5] for o in prior])
            dev = (v - b * fm) / (b * fm) * 100 if b * fm else 0
            flag = "OK " if abs(dev) <= 25 else "REOPEN"
            out.append("  %s builds=%2d (t%d/a%d) rows=%4d rate=%5.1f model=%5.1f dev=%+5.1f%% %s"
                       % (d, b, t_, a_, v, r_, b * fm, dev, flag))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())