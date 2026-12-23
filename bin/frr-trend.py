#!/usr/bin/env python3
"""frr-trend.py - reproducible SvK FRR reserve-market trend analysis.

Promotes the manual 2026-12-19 analysis (proposals/reserve-market-trend-test-
2026-12-19.md, results 1-3) to a standing tool. READ-ONLY; never writes.
Stdlib only. Built 2026-12-23 under trio-check-rehearsal step 2 so the
2027-01-01 FRR-RERUN registry check is single-command executable.

Input: data/aggregates.jsonl rows with table afrr_capacity_market /
mfrr_capacity_market; variable_code 'svk/<aFRR|mFRR>-<price|volume>/<zone>/
<direction>'; monthly rows (period_start 'YYYY-MM'). Duplicate rows (same
variable_code + period) collapse last-wins (the backfill and hourly fetcher
both wrote Nov-2026; contents were identical).

Results (mirroring the 12-19 memo exactly):
  R1 premium table - per zone x direction, monthly (aFRR mean price - mFRR
     mean price) where BOTH prices exist: positive-month count, least-squares
     slope EUR-MW/month (claimed only when n >= --min-points, memo default 6),
     first->last premium.
  R2 down-asymmetry - per zone, monthly mFRR (down price - up price) spread;
     mean over the window's FIRST half vs SECOND half of months; delta =
     H2mean - H1mean. (Odd month counts: first half gets floor(n/2).)
  R3 volume slopes - per cell, least-squares slope (MW/month) of the summed
     hourly capacity observations; claimed when n >= 3.

Default window = every month present in the data (so the window AUTO-EXTENDS
when the production fetcher adds 2026-12 - that is the FRR-RERUN re-test).
--start/--end override. --json emits a compact dict.

Regression target: default window on the 12-23 corpus (2025-12..2026-11)
must reproduce the memo's recorded numbers (see trio-check-rehearsal memo).
Per the 2026-12-23 independent-machinery convention: reproducing the SAME
numbers verifies the tool, it is not an independent-machinery check.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "aggregates.jsonl"


def load_cells():
    """Return {(market, zone, direction): {'price': {month: val},
    'volume': {month: val}}} from svk FRR monthly rows."""
    cells = {}
    with open(DATA, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("table") not in ("afrr_capacity_market",
                                      "mfrr_capacity_market"):
                continue
            vc = r.get("variable_code") or ""
            parts = vc.split("/")
            if len(parts) != 4 or not parts[0] == "svk":
                continue
            kind_metric, zone, direction = parts[1], parts[2], parts[3]
            # kind_metric like 'aFRR-price' or 'mFRR-volume'
            try:
                market, metric = kind_metric.split("-")
            except ValueError:
                continue
            if metric not in ("price", "volume"):
                continue
            month = r.get("period_start")
            val = r.get("value")
            if not month or val is None:
                continue
            cell = cells.setdefault((market, zone, direction),
                                    {"price": {}, "volume": {}})
            cell[metric][month] = float(val)  # last-wins dedup
    return cells


def month_range(start, end):
    """Inclusive list of 'YYYY-MM' months from start to end."""
    y, m = int(start[:4]), int(start[5:7])
    out = []
    while True:
        tag = "%04d-%02d" % (y, m)
        out.append(tag)
        if tag == end:
            return out
        m += 1
        if m == 13:
            y, m = y + 1, 1


def slope(xs, ys):
    """Least-squares slope of ys over x-indices (0-based)."""
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--start", help="window start month YYYY-MM (default: "
                                    "earliest month in data)")
    ap.add_argument("--end", help="window end month YYYY-MM (default: latest)")
    ap.add_argument("--min-points", type=int, default=6,
                    help="min months for an R1 slope claim (memo: 6)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    cells = load_cells()
    if not cells:
        print("ERROR: no svk FRR monthly rows found in %s" % DATA)
        return 1

    all_months = sorted({m for c in cells.values()
                         for mm in (c["price"], c["volume"])
                         for m in mm})
    start = args.start or all_months[0]
    end = args.end or all_months[-1]
    if start > end:
        print("ERROR: start %s after end %s" % (start, end))
        return 1
    months = [m for m in month_range(start, end)]
    present = [m for m in months if m in all_months]

    zones = sorted({z for (_, z, _) in cells})
    result = {"window": {"start": start, "end": end,
                         "months_present": len(present)},
              "r1_premium": {}, "r2_asymmetry": {}, "r3_volume": {}}

    def midx(mo):
        # window-month index (gaps at months with no data): the x convention
        # of the 12-19 memo. Consecutive indexing shifts sparse-cell slopes
        # (SE1/up +1.28 vs memo +1.10; verified 2026-12-23 regression).
        y, m = int(mo[:4]), int(mo[5:7])
        y0, m0 = int(start[:4]), int(start[5:7])
        return (y - y0) * 12 + (m - m0)

    # ---- R1: premium tables (aFRR price - mFRR price) ----
    for zone in zones:
        for direction in ("down", "up"):
            a = cells.get(("aFRR", zone, direction), {}).get("price", {})
            m = cells.get(("mFRR", zone, direction), {}).get("price", {})
            prem = [(mo, a[mo] - m[mo]) for mo in present
                    if mo in a and mo in m]
            if not prem:
                continue
            prem.sort()
            ys = [v for _, v in prem]
            n_pos = sum(1 for v in ys if v > 0)
            sl = slope([midx(mo) for mo, _ in prem], ys) \
                if len(prem) >= args.min_points else None
            result["r1_premium"]["%s/%s" % (zone, direction)] = {
                "n_months": len(prem),
                "positive_months": n_pos,
                "slope_eur_mw_per_mo": round(sl, 2) if sl is not None else None,
                "first": round(ys[0], 2),
                "last": round(ys[-1], 2),
            }

    # ---- R2: mFRR down-minus-up spread, H1 vs H2 ----
    h = len(present) // 2
    h1_months, h2_months = set(present[:h]), set(present[h:])
    for zone in zones:
        d = cells.get(("mFRR", zone, "down"), {}).get("price", {})
        u = cells.get(("mFRR", zone, "up"), {}).get("price", {})
        spread = {mo: d[mo] - u[mo] for mo in present if mo in d and mo in u}
        if not spread:
            continue
        s1 = [v for mo, v in spread.items() if mo in h1_months]
        s2 = [v for mo, v in spread.items() if mo in h2_months]
        if not s1 or not s2:
            continue
        m1, m2 = sum(s1) / len(s1), sum(s2) / len(s2)
        result["r2_asymmetry"][zone] = {
            "h1_mean": round(m1, 2), "h2_mean": round(m2, 2),
            "delta": round(m2 - m1, 2),
            "n_h1": len(s1), "n_h2": len(s2),
        }

    # ---- R3: volume slopes ----
    for (market, zone, direction), c in sorted(cells.items()):
        vol = {mo: v for mo, v in c["volume"].items() if mo in set(present)}
        if len(vol) < 3:
            continue
        mos = sorted(vol)
        sl = slope([midx(mo) for mo in mos], [vol[mo] for mo in mos])
        if sl is None:
            continue
        result["r3_volume"]["%s/%s/%s" % (market, zone, direction)] = {
            "n_months": len(mos),
            "slope_mw_per_mo": round(sl, 1),
        }

    if args.json:
        print(json.dumps(result))
        return 0

    w = result["window"]
    print("== frr-trend: SvK FRR reserve-market trend analysis ==")
    print("window %s .. %s (%d months present)\n" % (w["start"], w["end"],
                                                      w["months_present"]))
    print("-- R1 aFRR premium (aFRR price - mFRR price, EUR-MW) --")
    print("%-10s %10s %8s %10s %18s" % ("cell", "pos/n", "share", "slope",
                                        "first -> last"))
    for cell, r in sorted(result["r1_premium"].items()):
        sl = ("%+.2f/mo" % r["slope_eur_mw_per_mo"]
              if r["slope_eur_mw_per_mo"] is not None else "n/a")
        print("%-10s %4d/%-4d %6d%% %10s %8.2f -> %+.2f"
              % (cell, r["positive_months"], r["n_months"],
                 round(100.0 * r["positive_months"] / r["n_months"]),
                 sl, r["first"], r["last"]))
    print("\n-- R2 mFRR down-minus-up spread, H1 vs H2 means (EUR-MW) --")
    for zone, r in sorted(result["r2_asymmetry"].items()):
        print("%-4s H1 %+.2f (n=%d)  H2 %+.2f (n=%d)  delta %+.2f"
              % (zone, r["h1_mean"], r["n_h1"], r["h2_mean"], r["n_h2"],
                 r["delta"]))
    print("\n-- R3 volume slopes (summed hourly observations, MW/month) --")
    for cell, r in sorted(result["r3_volume"].items(),
                          key=lambda kv: -abs(kv[1]["slope_mw_per_mo"])):
        print("%-18s n=%-3d %+.1f" % (cell, r["n_months"],
                                      r["slope_mw_per_mo"]))
    print("\n(caveats per 12-19 memo: slopes weak evidence at n<=12; volume ="
          " sum of hourly observations not peak capacity; monthly means "
          "conflate price level with intra-month auction mix.)")
    return 0


if __name__ == "__main__":
    sys.exit(main())