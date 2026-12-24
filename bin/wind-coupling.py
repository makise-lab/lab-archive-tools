#!/usr/bin/env python3
"""wind-coupling.py - reproducible monthly wind-share vs mFRR spread coupling.

Promotes the manual 2026-12-21 analysis (proposals/wind-coupling-test-
2026-12-21.md) to a standing tool. READ-ONLY; never writes. Stdlib only.
Built 2026-12-24 under wind-p1-rehearsal step 2 so the 2027-02-01 WIND-P1
registry check is single-command executable.

Input: data/aggregates.jsonl
  - wind share:   variable_code 'energy-charts/wind-share/se-national' (table
                  wind_monthly, monthly, unit %). Duplicate rows collapse
                  last-wins (the 2025-12 @60min variant; contents identical).
  - control load: variable_code 'energy-charts/load/se-national' (same table).
  - mFRR prices:  variable_code 'svk/mFRR-price/<zone>/<up|down>' (table
                  mfrr_capacity_market, monthly mean clearing price, EUR-MW).

Down-spread per zone-month = down price - up price (12-21 memo convention).
Default window = every month where BOTH the wind share AND all four zones'
up/down prices exist (the join is complete) - the window AUTO-EXTENDS as the
production fetchers add rows; --start/--end override.

Metrics per zone (mirroring the 12-21 memo table exactly):
  r level        Pearson r(wind, spread) over the window
  r first-diff   Pearson r(diff wind, diff spread), n-1 points
  r partial      partial r(wind, spread | load), load = national load GWh
  r detrended    Pearson r of least-squares-detrended series (month index)
t = r*sqrt(n-2)/sqrt(1-r^2); significance labelled against two-tailed critical
values (p<.05 / p<.01) for the exact df.

--p1 mode: evaluate the WIND-P1 threshold check once the operationalization
is pinned (step 3 of wind-p1-rehearsal). Flags (defaults = the memo's literal
reading, NOT yet stamped):
  --p1-months YYYY-MM[,YYYY-MM...]  months to test (default: the two months
                                    after the last complete month, i.e. the
                                    Dec-2026/Jan-2027 pair)
  --p1-zones   SE1,SE2            zones required (default SE1,SE2)
  --p1-ge     FLOAT               threshold, EUR-MW (default 10.0)
  --p1-require ALL|EITHER         zone combination rule (default ALL)
Reports per zone-month PASS/FAIL and a verdict line. Months with missing data
are reported as MISSING, never silently skipped.

Regression target: default window on the 12-24 corpus (2025-12..2026-11)
must reproduce ALL numbers in the 12-21 memo result table (4 zones x 4
transforms, incl. t-values and significance labels). Per the 2026-12-23
independent-machinery convention: reproducing the SAME numbers verifies the
tool, it is not an independent-machinery check.
"""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "aggregates.jsonl"

ZONES = ["SE1", "SE2", "SE3", "SE4"]

# two-tailed critical values for Pearson t, df 3..40 (p<.05, p<.01)
_CRIT = {
    3: (3.182, 5.841), 4: (2.776, 4.604), 5: (2.571, 4.032),
    6: (2.447, 3.707), 7: (2.365, 3.499), 8: (2.306, 3.355),
    9: (2.262, 3.250), 10: (2.228, 3.169), 11: (2.201, 3.106),
    12: (2.179, 3.055), 13: (2.160, 3.012), 14: (2.145, 2.977),
    15: (2.131, 2.947), 16: (2.120, 2.921), 17: (2.110, 2.898),
    18: (2.101, 2.878), 19: (2.093, 2.861), 20: (2.086, 2.845),
    25: (2.060, 2.787), 30: (2.042, 2.750), 35: (2.030, 2.724),
    40: (2.021, 2.704),
}


def crit(df):
    return _CRIT.get(df)


def load_series():
    """Return (wind {month: pct}, load {month: gwh},
    price {(zone, direction): {month: eur}}, partial {month: bool}) from
    aggregates.jsonl.

    Dedup convention (matches the 12-21 analysis): for wind-share and load,
    duplicate rows for the same month collapse LAST-WINS BY retrieved_utc -
    the corrected '@60min' variants (retrieved minutes after the base rows
    on 2026-12-21) supersede the base rows. This is what reproduces the
    12-21 memo's load-controlled partial correlations exactly (the memo's
    2025-12 row 'uses the corrected @60min variant').

    partial[month] = True when the surviving wind/price row for that month
    was retrieved DURING its own period month (fetched before month end,
    e.g. the 2026-12 wind row retrieved 2026-12-21 = partial month).
    A re-fetch after month end clears the flag.
    """
    wind, load = {}, {}
    wind_ts, load_ts = {}, {}
    price = {(z, d): {} for z in ZONES for d in ("up", "down")}
    price_ts = {}
    with open(DATA, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            vc = r.get("variable_code") or ""
            mo = r.get("period_start") or ""
            val = r.get("value")
            ts = r.get("retrieved_utc") or ""
            if not isinstance(val, (int, float)):
                continue
            base = vc.split("@")[0]  # '@60min' corrected variants fold in
            if base == "energy-charts/wind-share/se-national":
                if mo not in wind_ts or ts >= wind_ts[mo]:
                    wind_ts[mo] = ts
                    wind[mo] = float(val)
            elif base == "energy-charts/load/se-national":
                if mo not in load_ts or ts >= load_ts[mo]:
                    load_ts[mo] = ts
                    load[mo] = float(val)
            elif vc.startswith("svk/mFRR-price/"):
                parts = vc.split("/")
                if len(parts) == 4 and parts[2] in ZONES and parts[3] in ("up", "down"):
                    key = (parts[2], parts[3], mo)
                    if key not in price_ts or ts >= price_ts[key]:
                        price_ts[key] = ts
                        price[(parts[2], parts[3])][mo] = float(val)
    partial = set()
    for mo, ts in wind_ts.items():
        if ts[:7] == mo:
            partial.add(mo)
    for (z, d, mo), ts in price_ts.items():
        if ts[:7] == mo:
            partial.add(mo)
    return wind, load, price, {m: (m in partial) for m in wind}


def complete_window(wind, price, start=None, end=None):
    """Sorted months where wind AND all 4 zones x up/down exist."""
    months = set(wind)
    for cell in price.values():
        months &= set(cell)
    months = sorted(months)
    if start:
        months = [m for m in months if m >= start]
    if end:
        months = [m for m in months if m <= end]
    return months


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None, None, n
    mx = sum(xs) / n
    my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return None, None, n
    r = sxy / math.sqrt(sxx * syy)
    r = max(-1.0, min(1.0, r))
    if abs(r) >= 1.0 or n <= 2:
        return r, None, n
    t = r * math.sqrt(n - 2) / math.sqrt(1.0 - r * r)
    return r, t, n


def t_label(r, t, n):
    if t is None:
        return "n/a"
    c = crit(n - 2)
    if c is None:
        return "t=%.2f" % t
    if abs(t) >= c[1]:
        return "t=%.2f, p<.01" % t
    if abs(t) >= c[0]:
        return "t=%.2f, p<.05" % t
    return "t=%.2f, n.s." % t


def diff(xs):
    return [b - a for a, b in zip(xs, xs[1:])]


def detrend(ys):
    n = len(ys)
    if n < 3:
        return ys
    ts = list(range(n))
    mt = sum(ts) / n
    my = sum(ys) / n
    sxx = sum((t - mt) ** 2 for t in ts)
    b = sum((t - mt) * (y - my) for t, y in zip(ts, ys)) / sxx if sxx else 0.0
    return [y - (my + b * (t - mt)) for t, y in zip(ts, ys)]


def partial_pearson(x, y, z):
    """r(x,y|z) via first-order partial correlation."""
    rxy, _, n = pearson(x, y)
    rxz, _, _ = pearson(x, z)
    ryz, _, _ = pearson(y, z)
    if rxy is None or rxz is None or ryz is None:
        return None, None, n
    den = math.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))
    if den == 0:
        return None, None, n
    r = (rxy - rxz * ryz) / den
    r = max(-1.0, min(1.0, r))
    if n <= 2 or abs(r) >= 1.0:
        return r, None, n
    # NOTE: df=n-2 t convention, matching the 12-21 memo's recorded
    # partial-correlation t-values exactly (textbook convention is n-3;
    # verified against all four memo t-values: SE1 2.03, SE2 1.54,
    # SE3 5.38, SE4 -2.75 all reproduce only with n-2).
    t = r * math.sqrt(n - 2) / math.sqrt(1.0 - r * r)
    return r, t, n


def partial_label(r, t, n):
    if t is None:
        return "n/a"
    c = crit(n - 2)  # df convention matches the t above (12-21 memo)
    if c is None:
        return "t=%.2f" % t
    if abs(t) >= c[1]:
        return "t=%.2f, p<.01" % t
    if abs(t) >= c[0]:
        return "t=%.2f, p<.05" % t
    return "t=%.2f, n.s." % t


def fmt(r, label):
    if r is None:
        return "n/a"
    return "%+.3f (%s)" % (r, label)


def run_coupling(months, wind, load, price):
    rows = []
    for z in ZONES:
        spread = [price[(z, "down")][m] - price[(z, "up")][m] for m in months]
        w = [wind[m] for m in months]
        # level
        r, t, n = pearson(w, spread)
        lvl = fmt(r, t_label(r, t, n)) if r is not None else "n/a"
        # first-diff
        dw, ds = diff(w), diff(spread)
        r2, t2, n2 = pearson(dw, ds)
        fd = fmt(r2, t_label(r2, t2, n2)) if r2 is not None else "n/a"
        # partial, load-controlled (only months where load exists)
        lm = [m for m in months if m in load]
        if len(lm) == len(months):
            lz = [load[m] for m in months]
            r3, t3, n3 = partial_pearson(w, spread, lz)
            pt = fmt(r3, partial_label(r3, t3, n3)) if r3 is not None else "n/a"
        else:
            pt = "n/a (load gap %d)" % (len(months) - len(lm))
        # linear detrended
        r4, t4, n4 = pearson(detrend(w), detrend(spread))
        dt = fmt(r4, t_label(r4, t4, n4)) if r4 is not None else "n/a"
        rows.append((z, lvl, fd, pt, dt))
    return rows


def run_p1(months_all, wind, price, p1_months, p1_zones, ge, require,
           partial):
    print("== WIND-P1 threshold check ==")
    print("months=%s zones=%s spread >= %+.1f EUR-MW required in %s zone(s)"
          % (",".join(p1_months), ",".join(p1_zones), ge, require))
    results = []
    for m in p1_months:
        wv = wind.get(m)
        if wv is None:
            print("  %s: MISSING wind share" % m)
            results.append((m, None, None))
            continue
        if partial.get(m):
            print("  %s: wind share %.1f%% but row is PARTIAL (retrieved"
                  " before month end) - re-fetch before trusting" % (m, wv))
        gate = wv > 35.0
        print("  %s: wind share %.1f%% %s 35%%" %
              (m, wv, ">" if gate else "<="))
        if not gate:
            print("    -> month does not qualify (<=35%): check not evaluated"
                  " (vacuous for this month)")
            continue
        for z in p1_zones:
            up = price[(z, "up")].get(m)
            dn = price[(z, "down")].get(m)
            if up is None or dn is None:
                print("    %s: MISSING mFRR price" % z)
                results.append((m, z, None))
                continue
            sp = dn - up
            ok = sp >= ge
            print("    %s: spread %+.2f EUR-MW -> %s" %
                  (z, sp, "PASS" if ok else "FAIL"))
            results.append((m, z, ok))
    # verdict: MISSING/PARTIAL cells make the result inconclusive, never PASS
    checks = [(m, z, ok) for (m, z, ok) in results if z is not None]
    missing = [1 for (m, z, ok) in results if ok is None]
    if not checks:
        print("VERDICT: INCONCLUSIVE (no evaluable zone-month)")
        return 2
    per_month = {}
    for m, z, ok in checks:
        per_month.setdefault(m, []).append(ok)
    all_pass = all(all(v) for v in per_month.values())
    any_pass = all(any(v) for v in per_month.values())
    if require == "ALL":
        verdict = all_pass
        rule = "ALL zones in ALL qualifying months"
    else:
        verdict = any_pass
        rule = "EITHER zone in ANY qualifying month"
    if missing:
        print("VERDICT: INCONCLUSIVE (%d cell(s) missing/partial; evaluated"
              " cells would %s under rule: %s)"
              % (len(missing), "PASS" if (all_pass if require == "ALL"
                                          else any_pass) else "FAIL", rule))
        return 2
    print("VERDICT: %s (rule: %s)" % ("PASS" if verdict else "FAIL", rule))
    return 0 if verdict else 1


def main():
    ap = argparse.ArgumentParser(
        description=__doc__.splitlines()[1])
    ap.add_argument("--start", help="window start month YYYY-MM")
    ap.add_argument("--end", help="window end month YYYY-MM")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--p1", action="store_true",
                    help="run the WIND-P1 threshold check instead")
    ap.add_argument("--p1-months",
                    help="comma-separated months (default: the two months "
                         "after the last complete month)")
    ap.add_argument("--p1-zones", default="SE1,SE2")
    ap.add_argument("--p1-ge", type=float, default=10.0)
    ap.add_argument("--p1-require", choices=["ALL", "EITHER"], default="ALL")
    args = ap.parse_args()

    wind, load, price, partial = load_series()
    months = complete_window(wind, price, args.start, args.end)
    if not months:
        print("ERROR: empty window", file=sys.stderr)
        return 2

    if args.p1:
        if args.p1_months:
            p1_months = [m.strip() for m in args.p1_months.split(",") if m.strip()]
        else:
            last = months[-1]
            y, mo = int(last[:4]), int(last[5:7])
            mo += 1
            y += (mo - 1) // 12
            mo = (mo - 1) % 12 + 1
            p1_months = ["%04d-%02d" % (y, mo), "%04d-%02d" % (
                y + (1 if mo == 12 else 0), 1 if mo == 12 else mo + 1)]
        return run_p1(months, wind, price, p1_months,
                      [z.strip() for z in args.p1_zones.split(",") if z.strip()],
                      args.p1_ge, args.p1_require, partial)

    print("window %s .. %s (n=%d complete months)" %
          (months[0], months[-1], len(months)))
    part_months = [m for m in months if partial.get(m)]
    if part_months:
        print("WARNING: partial-month rows in window: %s (retrieved before"
              " month end; re-fetch before trusting)" % ",".join(part_months))
    if args.json:
        out = {"window": [months[0], months[-1]], "n": len(months), "zones": {}}
    for z, lvl, fd, pt, dt in run_coupling(months, wind, load, price):
        print("%s  level %-28s first-diff %-28s partial %-28s detrended %s"
              % (z, lvl, fd, pt, dt))
        if args.json:
            out["zones"][z] = {"level": lvl, "first_diff": fd,
                               "partial": pt, "detrended": dt}
    if args.json:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())