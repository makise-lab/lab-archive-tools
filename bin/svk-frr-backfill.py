#!/usr/bin/env python3
"""svk-frr-backfill.py - one-shot historical backfill of aFRR/mFRR monthly
aggregates into lab-archive/data/aggregates.jsonl (append-only, idempotent).

Project: reserve-market-snapshot, next step "12-month FRR window trend test".
The production fetcher (ci-aggregates-fetch.py) only emits the most-recent
completed month; this tool backfills the preceding completed months so a
12-month trend window exists in the side dataset.

Window: the N most recent COMPLETED calendar months (default 12), computed
from the current UTC date; the in-progress month is excluded. Months whose
dedup key already exists are skipped, so re-runs are safe.

Aggregation logic mirrors fetch_svk_reserves_monthly() exactly:
  - price row per (zone, direction): monthly mean clearing price, EUR-MW,
    notes "monthly mean clearing price, N hourly auctions" (only if N>0)
  - volume row per (zone, direction): summed hourly capacity observations,
    unit MW per volume_unit verification, always emitted
Stdlib only. Exit 0 = clean run + validate.
"""
import datetime
import importlib.util
import json
import os
import sys

BASE = os.path.expanduser("~/lab-archive")
HERE = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location(
    "cif", os.path.join(HERE, "ci-aggregates-fetch.py"))
cif = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cif)


def completed_months(n):
    """Return list of (month_tag, lo_iso, hi_iso) for the n most recent
    completed UTC months, oldest first."""
    now = datetime.datetime.now(datetime.timezone.utc)
    m_end = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    out = []
    cur = m_end
    for _ in range(n):
        cur = (cur - datetime.timedelta(days=1)).replace(day=1)
        lo = cur
        # first day of next month
        y, m = cur.year, cur.month
        hi = datetime.datetime(y + (m == 12), 1 if m == 12 else m + 1,
                               1, tzinfo=datetime.timezone.utc)
        out.append((cur.strftime("%Y-%m"),
                    lo.strftime("%Y-%m-%dT00:00:00"),
                    hi.strftime("%Y-%m-%dT00:00:00")))
    return list(reversed(out))


def fetch_month(retrieved, month_tag, lo, hi):
    out = []
    for key in ("afrr", "mfrr"):
        rid, table = cif.SVK_RES[key]
        tag = "aFRR" if key == "afrr" else "mFRR"
        recs = cif.datastore_query(rid, {"start_time_utc": {"gte": lo, "lt": hi}})
        agg = {}  # (zone, direction) -> [price_sum, price_n, vol_sum]
        for r in recs:
            z = r.get("bidding_zone")
            d = r.get("reserve_direction")
            if not z or not d:
                continue
            slot = agg.setdefault((z, d), [0.0, 0, 0.0])
            try:
                slot[0] += float(r.get("price")); slot[1] += 1
            except (TypeError, ValueError):
                pass
            try:
                slot[2] += float(r.get("volume"))
            except (TypeError, ValueError):
                pass
        print("  %s %s: %d raw records, %d cells" % (tag, month_tag, len(recs), len(agg)))
        for (z, d), (ps, pn, vs) in sorted(agg.items()):
            if pn:
                out.append({
                    "source": "svk-data-service",
                    "table": table,
                    "variable_code": "svk/%s-price/%s/%s" % (tag, z, d),
                    "period_start": month_tag,
                    "period_end": month_tag,
                    "value": round(ps / pn, 3),
                    "unit": "EUR-MW",
                    "frequency": "monthly",
                    "retrieved_utc": retrieved,
                    "url": cif.SVK_DATASET_URL + table,
                    "record_type": "series",
                    "notes": "monthly mean clearing price, %d hourly "
                             "auctions" % pn,
                })
            out.append({
                "source": "svk-data-service",
                "table": table,
                "variable_code": "svk/%s-volume/%s/%s" % (tag, z, d),
                "period_start": month_tag,
                "period_end": month_tag,
                "value": round(vs, 2),
                "unit": "MW",
                "frequency": "monthly",
                "retrieved_utc": retrieved,
                "url": cif.SVK_DATASET_URL + table,
                "record_type": "series",
                "notes": "sum of hourly capacity observations (MW); "
                         "volume_unit verified 'MW', not an energy total",
            })
    return out


def main():
    months = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    retrieved = cif.now_utc()
    existing, before = cif.load_existing()
    errors, new_rows, fetched_total = [], [], 0
    for month_tag, lo, hi in completed_months(months):
        try:
            rows = fetch_month(retrieved, month_tag, lo, hi)
            fetched_total += len(rows)
            added = 0
            for o in rows:
                k = cif.dedup_key(o)
                if k in existing:
                    continue
                existing.add(k)
                new_rows.append(o)
                added += 1
            print("%s: %d rows computed, %d new (dedup skip %d)"
                  % (month_tag, len(rows), added, len(rows) - added))
        except Exception as e:  # noqa: BLE001
            errors.append("%s: %s" % (month_tag, e))
            print("%s: ERROR %s" % (month_tag, e))

    with open(cif.OUT, "a", encoding="utf-8") as f:
        for o in new_rows:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")

    n, problems = cif.validate()
    print("validate: %d total rows, %d problems" % (n, len(problems)))
    for p in problems[:10]:
        print("  " + p)
    if errors or problems:
        return 1
    print("rc0: backfill %d months, %d rows computed, %d new (rows %d -> %d)"
          % (months, fetched_total, len(new_rows), before, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())