#!/usr/bin/env python3
"""ci-aggregates-fetch.py - stdlib fetcher for Swedish CI aggregate statistics.

Project: ci-aggregate-ingestion (step 3). Ingests aggregate time-series into
lab-archive/data/aggregates.jsonl (SIDE dataset, append-only), per schema note
in proposals/ci-aggregate-ingestion-sources-2026-12-19.md:

  {source, table, variable_code, period_start, period_end, value, unit,
   frequency, retrieved_utc, url, record_type[, notes]}

record_type: "series"   - time-series observation (one value per period/variable)
             "catalog"  - source-surface metadata row (value/unit null)

Sources:
  1. SCB PX-API  EN0105/EN0105A/ElProdAr  (annual electricity supply, GWh, 1986-)
     Two query modes:
       a. default (Tid only): Prodslag collapses to 'Tot' (total supply);
          rows carry variable_code = bare ContentsCode (EN0105A1/A4/A5).
       b. prodslag split: explicit Prodslag x EN0105A1 (Brutto); rows carry
          variable_code = "<Prodslag>/<ContentsCode>" (e.g. "Vind/EN0105A1").
          The slash-encoded code keeps the dedup key distinct from mode (a).
  2. Svk data.svk.se CKAN package_search  (dataset catalog of the energy-market service)
  3. Svk datastore_search (client-side windowed aggregation; datastore_search_sql
     removed on this CKAN):
       a. net_cross_border_physical_flows -> DAILY per-zone mean net MW
          (variable_code "svk/net-flow/<zone>", rolling 3-day window,
          completed UTC days only, coverage n/96 in notes).
       b. afrr/mfrr_capacity_market -> MONTHLY per zone x direction mean
          clearing price + summed hourly capacity obs (variable_code
          "svk/aFRR-price/<zone>/<dir>" etc.; most-recent completed month
          only; volume_unit verified 'MW', not MWh).
  4. SCB PX-API  EN0105/EN0105A/ElAnvSNI2007Ar (annual electricity
     DEMAND by SNI2007-based usage area, GWh, 2008-; variable_code
     "<AnvOmrade>/EN0105B1"; 'Tot' = total consumption, 'Exp' = export).
  5. Energy-Charts v2 public_power (Fraunhofer ISE, CC BY 4.0): MONTHLY
     national wind-energy / load / wind-share-of-load GWh and % (15-min
     values summed * 0.25 h; ISE modeled reconstruction; 12 completed
     months + partial current month as record_type 'partial';
     variable_code "energy-charts/<wind-energy|load|wind-share>/se-national").

Idempotent: rows whose dedup key already exists are skipped; the file is
append-only and never rewritten. Stdlib only. Exit 0 = clean run + validation.

Revision refresh (2026-12-28, ec-recovery-backfill step2): the dedup key
carries a revision suffix (default 1; legacy rows carry no field). A
record_type 'partial' observation whose VALUE changed since the last
retrieval is APPENDED as revision 2, 3, ... instead of being dedup-skipped,
so the frozen stale value and the refresh both survive in the append-only
file. Consumers select by latest retrieved_utc (wind-coupling.load_series
already implements last-wins). Value-unchanged refreshes still dedup-skip:
coverage drift alone does not justify a new row.
"""
import datetime
import json
import os
import sys
import time
import urllib.request

BASE = os.path.expanduser("~/lab-archive")
OUT = os.path.join(BASE, "data", "aggregates.jsonl")
UA = "MakiseLab/1.0 (lab bot)"
SCB_URL = "https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0105/EN0105A/ElProdAr"
SCB_SECTOR_URL = ("https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0105/"
                  "EN0105A/ElAnvSNI2007Ar")
SCB_ANLINST_URL = ("https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/EN0105/"
                   "EN0105A/AnlInstEffBrProd")
SVK_URL = "https://data.svk.se/api/3/action/package_search?rows=50"
REQUIRED = ("source", "table", "record_type", "retrieved_utc", "url")


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get_json(url, payload=None, timeout=30, retries=2):
    data = json.dumps(payload).encode() if payload is not None else None
    last = None
    for _ in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data)
            req.add_header("User-Agent", UA)
            if data is not None:
                req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001 - retry on any transport error
            last = e
            time.sleep(3)
    raise last


def load_existing():
    """Return (dedup_key_set, row_count). Dedup key = identity of an observation."""
    keys = set()
    rows = 0
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rows += 1
                try:
                    o = json.loads(line)
                except Exception:  # noqa: BLE001 - malformed legacy line: count, skip key
                    continue
                keys.add(dedup_key(o))
    return keys, rows


def dedup_key(o):
    # catalog rows share table/period/variable; identity is the resource url
    if o.get("record_type") == "catalog":
        return (o.get("source"), o.get("url"), o.get("record_type"))
    return (
        o.get("source"), o.get("table"), o.get("variable_code"),
        o.get("period_start"), o.get("record_type"),
        # revision suffix (2026-12-28): refreshed partial-month observations
        # append as rev 2, 3, ...; rows without the field -> 1, so keys are
        # backward-compatible with the pre-revision file.
        o.get("revision", 1),
    )


def load_latest_by_identity():
    """identity -> (value, revision, retrieved_utc) for non-catalog rows.

    identity = dedup key minus the revision suffix, i.e.
    (source, table, variable_code, period_start, record_type). Used by the
    partial-month refresh path in fetch_wind_monthly.
    """
    latest = {}
    if not os.path.exists(OUT):
        return latest
    with open(OUT, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except Exception:  # noqa: BLE001 - malformed legacy line: skip
                continue
            if o.get("record_type") == "catalog":
                continue
            k = dedup_key(o)
            ident, rev = k[:5], k[5]
            prev = latest.get(ident)
            if prev is None or rev >= prev[1]:
                latest[ident] = (o.get("value"), rev, o.get("retrieved_utc") or "")
    return latest


def fetch_scb(retrieved):
    payload = {
        "query": [{"code": "Tid", "selection": {"filter": "all", "values": ["*"]}}],
        "response": {"format": "json"},
    }
    j = get_json(SCB_URL, payload)
    cols = j.get("columns", [])
    codes = [(c.get("code") or c.get("text")) for c in cols]
    if not codes:
        raise RuntimeError("SCB response has no columns: " + json.dumps(j)[:200])
    out = []
    for row in j.get("data", []):
        # SCB json rows are {"key": [<period>], "values": [<v1>, <v2>, ...]}
        if isinstance(row, dict):
            period = str(row.get("key", ["?"])[0])
            vals = row.get("values", [])
        else:  # tolerate flat-list shape
            period = str(row[0])
            vals = row[1:]
        for vi in range(1, len(codes)):
            if vi - 1 >= len(vals):
                break
            val = vals[vi - 1]
            if val is None or val == "":
                continue
            try:
                v = float(val)
            except (TypeError, ValueError):
                v = val
            out.append({
                "source": "scb",
                "table": "EN0105/EN0105A/ElProdAr",
                "variable_code": codes[vi],
                "period_start": period,
                "period_end": period,
                "value": v,
                "unit": "GWh",
                "frequency": "annual",
                "retrieved_utc": retrieved,
                "url": SCB_URL,
                "record_type": "series",
            })
    return out


PRODSLAG_VALUES = ["Vattenkraft", "Pumpkraft", "Karnkraft", "Kraftvf", "Kraftvi",
                   "Vind", "sol", "Kondens", "Gast", "Imp"]


def fetch_scb_prodslag(retrieved):
    """Prodslag-split query: Brutto (EN0105A1) per production type, 1986-.

    Response shape: columns [Prodslag, Tid, EN0105A1]; each row key =
    [prodslag, year], values = [brutto]. variable_code encoded as
    "<Prodslag>/<ContentsCode>" so the dedup key stays distinct from the
    default Tot rows (bare ContentsCode).
    """
    payload = {
        "query": [
            {"code": "Prodslag", "selection": {"filter": "item",
                                               "values": PRODSLAG_VALUES}},
            {"code": "ContentsCode", "selection": {"filter": "item",
                                                   "values": ["EN0105A1"]}},
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    }
    j = get_json(SCB_URL, payload)
    cols = j.get("columns", [])
    codes = [(c.get("code") or c.get("text")) for c in cols]
    if "Prodslag" not in codes or "EN0105A1" not in codes:
        raise RuntimeError("prodslag query unexpected columns: "
                           + json.dumps(j)[:200])
    # Row keys cover only dimension columns (type d/t); measurement columns
    # (type c) map to the values list positionally.
    dims = [i for i, c in enumerate(cols) if c.get("type") != "c"]
    meas = [i for i, c in enumerate(cols) if c.get("type") == "c"]
    vi = meas.index(codes.index("EN0105A1"))
    out = []
    for row in j.get("data", []):
        key = row.get("key", [])
        vals = row.get("values", [])
        if len(key) != len(dims) or vi >= len(vals):
            continue
        prodslag, period = str(key[dims.index(0)]), str(key[dims.index(1)])
        val = vals[vi]
        if val is None or val == "" or val == "..":
            continue  # SCB missing-value marker: skip, never fabricate
        try:
            v = float(val)
        except (TypeError, ValueError):
            v = val
        out.append({
            "source": "scb",
            "table": "EN0105/EN0105A/ElProdAr",
            "variable_code": prodslag + "/EN0105A1",
            "period_start": period,
            "period_end": period,
            "value": v,
            "unit": "GWh",
            "frequency": "annual",
            "retrieved_utc": retrieved,
            "url": SCB_URL,
            "record_type": "series",
            "notes": "prodslag split; Tot rows carry bare code",
        })
    return out


def fetch_scb_anlinst_eff(retrieved):
    """Zone x kraftslag installed capacity + gross production, 2015-2025.

    AnlInstEffBrProd: Elomrade x Kraftslag x ContentsCode x Tid. Ingests
    HP (installed MW) and HR (gross production GWh) only; HQ (antal
    anläggningar) is skipped by design - SCB documents that small hydro
    plants below 100 kW aggregate threshold are undercounted there.
    variable_code encoded "<Elomrade>/<Kraftslag>/<ContentsCode>".
    Zone-sum identity (SE1..SE4 == 00/Riket) verified at 2015+ tick.
    """
    payload = {
        "query": [
            {"code": "Elomrade", "selection": {"filter": "all", "values": ["*"]}},
            {"code": "Kraftslag", "selection": {"filter": "all", "values": ["*"]}},
            {"code": "ContentsCode", "selection": {"filter": "item",
                                                   "values": ["000006HP",
                                                              "000006HR"]}},
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    }
    j = get_json(SCB_ANLINST_URL, payload)
    cols = j.get("columns", [])
    codes = [(c.get("code") or c.get("text")) for c in cols]
    for need in ("Elomrade", "Kraftslag", "Tid"):
        if need not in codes:
            raise RuntimeError("anlinst query unexpected columns: "
                               + json.dumps(j)[:200])
    dims = [i for i, c in enumerate(cols) if c.get("type") != "c"]
    meas = [i for i, c in enumerate(cols) if c.get("type") == "c"]
    units = {"000006HP": "MW", "000006HR": "GWh"}
    vi = {cc: meas.index(codes.index(cc)) for cc in units if cc in codes}
    out = []
    for row in j.get("data", []):
        key = row.get("key", [])
        vals = row.get("values", [])
        if len(key) != len(dims):
            continue
        zone, kraftslag, period = (str(key[0]), str(key[1]), str(key[2]))
        for cc, i in vi.items():
            if i >= len(vals):
                continue
            val = vals[i]
            if val is None or val == "" or val == "..":
                continue  # SCB missing-value marker: skip, never fabricate
            try:
                v = float(val)
            except (TypeError, ValueError):
                v = val
            out.append({
                "source": "scb",
                "table": "EN0105/EN0105A/AnlInstEffBrProd",
                "variable_code": zone + "/" + kraftslag + "/" + cc,
                "period_start": period,
                "period_end": period,
                "value": v,
                "unit": units[cc],
                "frequency": "annual",
                "retrieved_utc": retrieved,
                "url": SCB_ANLINST_URL,
                "record_type": "series",
                "notes": "zone capacity/production structure; HQ counts skipped",
            })
    return out


def fetch_scb_sector_demand(retrieved):
    """Sector-demand query: ElAnvSNI2007Ar, EN0105B1 by AnvOmrade x Tid.

    Response shape mirrors the prodslag query: dimension columns map
    positionally into the row key, the measurement column (EN0105B1)
    into the values list. Positions are resolved by column CODE (order
    is not assumed). variable_code encoded "<AnvOmrade>/EN0105B1" so the
    dedup key stays distinct from every other table/variable.
    """
    payload = {
        "query": [
            {"code": "AnvOmrade", "selection": {"filter": "all",
                                                 "values": ["*"]}},
            {"code": "ContentsCode", "selection": {"filter": "item",
                                                    "values": ["EN0105B1"]}},
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    }
    j = get_json(SCB_SECTOR_URL, payload)
    cols = j.get("columns", [])
    codes = [(c.get("code") or c.get("text")) for c in cols]
    if "AnvOmrade" not in codes or "EN0105B1" not in codes:
        raise RuntimeError("sector-demand unexpected columns: "
                           + json.dumps(j)[:200])
    dims = [i for i, c in enumerate(cols) if c.get("type") != "c"]
    meas = [i for i, c in enumerate(cols) if c.get("type") == "c"]
    key_pos = {codes[ci]: p for p, ci in enumerate(dims)}
    omrade_i = key_pos["AnvOmrade"]
    tid_i = key_pos.get("Tid")
    if tid_i is None:
        raise RuntimeError("sector-demand: no Tid dimension")
    vi = meas.index(codes.index("EN0105B1"))
    out = []
    for row in j.get("data", []):
        key = row.get("key", [])
        vals = row.get("values", [])
        if len(key) != len(dims) or vi >= len(vals):
            continue
        omrade = str(key[omrade_i])
        period = str(key[tid_i])
        val = vals[vi]
        if val is None or val == "" or val == "..":
            continue  # SCB missing-value marker: skip, never fabricate
        try:
            v = float(val)
        except (TypeError, ValueError):
            v = val
        out.append({
            "source": "scb",
            "table": "EN0105/EN0105A/ElAnvSNI2007Ar",
            "variable_code": omrade + "/EN0105B1",
            "period_start": period,
            "period_end": period,
            "value": v,
            "unit": "GWh",
            "frequency": "annual",
            "retrieved_utc": retrieved,
            "url": SCB_SECTOR_URL,
            "record_type": "series",
            "notes": "sector demand (AnvOmrade); Tot = total consumption",
        })
    return out


def fetch_svk(retrieved):
    j = get_json(SVK_URL)
    results = (j.get("result") or {}).get("results") or []
    out = []
    for pkg in results:
        name = pkg.get("name") or ""
        out.append({
            "source": "svk-data-service",
            "table": "ckan/package",
            "variable_code": None,
            "period_start": None,
            "period_end": None,
            "value": None,
            "unit": None,
            "frequency": None,
            "retrieved_utc": retrieved,
            "url": "https://data.svk.se/dataset/" + name,
            "record_type": "catalog",
            "notes": (pkg.get("title") or "")[:120],
        })
    return out


SVK_API = "https://data.svk.se/api/3/action/datastore_search"
SVK_DATASET_URL = "https://data.svk.se/dataset/"
SVK_RES = {
    "flows": ("4aa94b88-9f42-4f0a-a6a8-8e47aadc782a",
              "net_cross_border_physical_flows"),
    "afrr": ("6351d2cc-1657-43eb-b112-b8408c700529", "afrr_capacity_market"),
    "mfrr": ("0c56e30d-8fce-4c27-afc8-621c230ae34d", "mfrr_capacity_market"),
}


def datastore_query(resource_id, filters, timeout=30, max_pages=40):
    """Paginate a filtered datastore_search; return every record.
    Client-side only: datastore_search_sql is removed on this CKAN."""
    out, offset = [], 0
    for _ in range(max_pages):
        payload = {"resource_id": resource_id, "filters": filters,
                   "limit": 1000, "offset": offset}
        j = get_json(SVK_API, payload, timeout=timeout)
        res = j.get("result") or {}
        recs = res.get("records") or []
        out.extend(recs)
        if len(recs) < 1000:
            return out
        offset += 1000
    return out


def fetch_svk_flows_daily(retrieved):
    """Daily per-zone net cross-border flow, reported intervals only.

    Rolling 3-day window (guarantees yesterday complete); emits one row per
    completed UTC day per zone. value = sum of signed power / number of
    distinct observed 15-min timestamps for that zone-day (mean net MW over
    reported intervals; import positive). Reporting is intermittent, so
    coverage (n/96) is recorded in notes, never assumed complete.
    Skips rows whose power_unit != 'MW' (counted, never fabricated).
    """
    rid, table = SVK_RES["flows"]
    now = datetime.datetime.now(datetime.timezone.utc)
    win_start = (now - datetime.timedelta(days=2)).strftime("%Y-%m-%dT00:00:00")
    recs = datastore_query(rid, {"start_time_utc": {"gte": win_start}})
    agg = {}   # (day, zone) -> [net_sum, {timestamps}]
    unit_skip = 0
    today = now.strftime("%Y-%m-%d")
    for r in recs:
        if r.get("power_unit") != "MW":
            unit_skip += 1
            continue
        ts = (r.get("start_time_utc") or "")[:10]
        if len(ts) != 10:
            unit_skip += 1
            continue
        try:
            p = float(r.get("power"))
        except (TypeError, ValueError):
            unit_skip += 1
            continue
        for zone, signed in ((r.get("to_bidding_zone"), p),
                             (r.get("from_bidding_zone"), -p)):
            if not zone:
                continue
            slot = agg.setdefault((ts, zone), [0.0, set()])
            slot[0] += signed
            slot[1].add(r.get("start_time_utc"))
    out = []
    for (day, zone), (net, tset) in sorted(agg.items()):
        if day >= today:
            continue  # partial day: next run emits it complete
        n = len(tset)
        if n == 0:
            continue
        out.append({
            "source": "svk-data-service",
            "table": table,
            "variable_code": "svk/net-flow/" + zone,
            "period_start": day,
            "period_end": day,
            "value": round(net / n, 2),
            "unit": "MW",
            "frequency": "daily",
            "retrieved_utc": retrieved,
            "url": SVK_DATASET_URL + table,
            "record_type": "series",
            "notes": ("daily mean net MW over reported intervals; "
                      "coverage %d/96; import positive; intermittent "
                      "reporting - not a full exchange matrix" % n),
        })
    if unit_skip:
        print("svk-flows: skipped %d non-MW/unparseable rows" % unit_skip)
    return out


def fetch_svk_reserves_monthly(retrieved):
    """Monthly per zone x direction aFRR/mFRR capacity-market aggregates.

    Rolling most-recent COMPLETED month only (the in-progress month is
    deliberately skipped: dedup keys on period_start would otherwise freeze
    a partial row on first write). Emits two rows per (zone, direction):
    mean clearing price (EUR-MW) and summed hourly capacity observations
    (unit MW per notes - volume_unit verified 'MW' 2026-12-19, NOT MWh).
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    m_end = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    m_start = (m_end - datetime.timedelta(days=1)).replace(day=1)
    lo = m_start.strftime("%Y-%m-%dT00:00:00")
    hi = m_end.strftime("%Y-%m-%dT00:00:00")
    month_tag = m_start.strftime("%Y-%m")
    out = []
    for key in ("afrr", "mfrr"):
        rid, table = SVK_RES[key]
        tag = "aFRR" if key == "afrr" else "mFRR"
        recs = datastore_query(rid, {"start_time_utc": {"gte": lo, "lt": hi}})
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
                    "url": SVK_DATASET_URL + table,
                    "record_type": "series",
                    "notes": ("monthly mean clearing price, %d hourly "
                              "auctions" % pn),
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
                "url": SVK_DATASET_URL + table,
                "record_type": "series",
                "notes": ("sum of hourly capacity observations (MW); "
                          "volume_unit verified 'MW', not an energy total"),
            })
    return out


EC_URL = "https://api.energy-charts.info/v2/public_power"


def _month_add(year, month, delta):
    idx = (year * 12 + (month - 1)) + delta
    return idx // 12, idx % 12 + 1


def fetch_wind_monthly(retrieved):
    """Monthly NATIONAL wind/load aggregates from Energy-Charts v2 public_power.

    12 completed months matching the SvK FRR window (most-recent completed
    backwards 12) + the partial current month (record_type 'partial', so a
    completed-month row can be appended later without a dedup collision).
    Energy = sum(MW values) * interval_minutes/60 / 1000 -> GWh. Older
    months may be served downsampled (2025-12 observed at P1H while the
    envelope claims full coverage): the scale factor comes from the
    response, and downsampled months carry an "@<n>min" variable_code
    suffix so their rows cannot collide with the P15M dedup key. Values
    are ISE modeled reconstruction (not TSO metered), national only (no
    zone split); see proposals/monthly-wind-source-feasibility-2026-12-21.md.
    Throttled ~8 s between calls (429 observed on rapid consecutive calls);
    get_json retries transport errors incl. 429.
    """
    import calendar
    now = datetime.datetime.now(datetime.timezone.utc)
    y, m = now.year, now.month
    latest = load_latest_by_identity()  # for the partial-refresh path
    months = []
    for k in range(12, 0, -1):
        months.append(_month_add(y, m, -k) + ("series",))
    months.append((y, m, "partial"))
    out = []
    for i, (yy, mm, rtype) in enumerate(months):
        if i:
            time.sleep(8)
        full_days = calendar.monthrange(yy, mm)[1]
        end_day = full_days if rtype == "series" else max(now.day - 1, 1)
        start = "%04d-%02d-01" % (yy, mm)
        end = "%04d-%02d-%02d" % (yy, mm, end_day)
        o = get_json("%s?country=se&start=%s&end=%s" % (EC_URL, start, end),
                     timeout=90)
        rows = o.get("data") or []
        # Older months may be downsampled (observed: 2025-12 served at P1H,
        # 24 pts/day, while the envelope still claims full-month coverage).
        # Scale by the response's interval_minutes, NOT a fixed 0.25 h.
        im = o.get("interval_minutes") or 15
        res_suffix = "" if im == 15 else "@%dmin" % im
        wind_mw = load_mw = 0.0
        for p in rows:
            v = p.get("values") or {}
            for k in ("wind_onshore", "wind_offshore"):
                x = v.get(k)
                if isinstance(x, (int, float)):
                    wind_mw += x
            x = v.get("load")
            if isinstance(x, (int, float)):
                load_mw += x
        factor = im / 60.0 / 1000.0  # MW * h -> GWh
        wind_gwh = round(wind_mw * factor, 1)
        load_gwh = round(load_mw * factor, 1)
        share = round(wind_gwh / load_gwh * 100.0, 1) if load_gwh else None
        tag = "%04d-%02d" % (yy, mm)
        exp_pts = full_days * (1440 // im)  # pts/day = minutes-per-day / interval
        # (was 60 // im = points per HOUR mislabelled as per-day; caught by
        # rev-2 note '2583/124 pts' 2026-12-28, cf. 12-21 row '744/31')
        cov = " coverage %d/%d pts (P%dM)" % (len(rows), exp_pts, im)
        note = ("ISE modeled reconstruction, national only (no zone split);"
                + cov)
        if rtype == "partial":
            note = ("PARTIAL month through %s; ISE modeled, national only;"
                    % end) + cov
        base = {
            "source": "energy-charts",
            "table": "wind_monthly",
            "period_start": tag,
            "period_end": tag,
            "frequency": "monthly",
            "retrieved_utc": retrieved,
            "url": EC_URL,
            "record_type": rtype,
            "notes": note,
        }
        vc = "energy-charts/%s/se-national"
        rows_out = [
            dict(base, variable_code=vc % "wind-energy" + res_suffix,
                 value=wind_gwh, unit="GWh"),
            dict(base, variable_code=vc % "load" + res_suffix,
                 value=load_gwh, unit="GWh"),
        ]
        if share is not None:
            rows_out.append(dict(base,
                                 variable_code=vc % "wind-share" + res_suffix,
                                 value=share, unit="%"))
        if rtype == "partial":
            # Refresh path (2026-12-28): if the same-identity observation
            # already exists with a DIFFERENT value, append as rev N+1
            # instead of letting main()'s dedup skip freeze the stale value.
            # Value-unchanged -> no tag -> dedup skip as before.
            for r in rows_out:
                ident = (r["source"], r["table"], r["variable_code"],
                         r["period_start"], r["record_type"])
                prev = latest.get(ident)
                if prev is not None and prev[0] != r["value"]:
                    r["revision"] = prev[1] + 1
                    r["notes"] += ("; rev-%d refresh (prev value %s "
                                   "retrieved %s)"
                                   % (r["revision"], prev[0], prev[2][:10]))
        out.extend(rows_out)
    return out


SCB_EO_PRODURL = ("https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/"
                  "EN0108/EN0108A/Elprod")
SCB_EO_URL = ("https://api.scb.se/OV0104/v1/doris/sv/ssd/EN/"
              "EN0108/EN0108A/ElEO")


def _scb_month_to_tag(period):
    """'2026M10' -> '2026-10'; None if shape unexpected."""
    try:
        y, m = period.split("M")
        return "%04d-%02d" % (int(y), int(m))
    except Exception:  # noqa: BLE001
        return None


def fetch_wind_monthly_scb_fallback(retrieved):
    """SCB EN0108 fallback for the national wind/load lane (energy-charts
    outage branch; verified live 2026-12-26, see
    proposals/energy-data-fallback-2026-12-26.md).

    wind-energy: Elprod 'Vindkraft' GWh (ContentsCode 000004DF).
    load:        ElEO 'Användning' summed over SE1-SE4 (ContentsCode
                 00000023) - consumption, closest SCB analogue to EC 'load'.
    wind-share:  Vindkraft / (Användning sum) * 100, internally consistent.

    Rows reuse the energy-charts variable_code scheme with source
    'scb-fallback' + a distinct table, so (a) the dedup key keeps them
    separate from EC rows (append-only, never overwrites), and (b)
    wind-coupling.py consumes them unmodified (last-wins by retrieved_utc).
    SCB monthly lags ~2 months, so recent months are simply absent - never
    fabricated. Legacy DORIS filter shape (modern selection shape 400s).
    """
    wind = {}
    j = get_json(SCB_EO_PRODURL, {
        "query": [
            {"code": "Produktionsslag", "selection": {"filter": "item",
                                                      "values": ["Vindkraft"]}},
            {"code": "ContentsCode", "selection": {"filter": "item",
                                                   "values": ["000004DF"]}},
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    })
    for row in j.get("data", []):
        key = row.get("key", [])
        vals = row.get("values", [])
        if len(key) < 2 or not vals:
            continue
        tag = _scb_month_to_tag(str(key[1]))
        if tag is None:
            continue
        try:
            v = float(vals[0])
        except (TypeError, ValueError):
            continue
        wind[tag] = v
    load = {}
    j2 = get_json(SCB_EO_URL, {
        "query": [
            {"code": "ProdAnv", "selection": {"filter": "item",
                                              "values": ["Användning"]}},
            {"code": "Elomrade", "selection": {"filter": "all",
                                               "values": ["*"]}},
            {"code": "ContentsCode", "selection": {"filter": "item",
                                                   "values": ["00000023"]}},
            {"code": "Tid", "selection": {"filter": "all", "values": ["*"]}},
        ],
        "response": {"format": "json"},
    })
    for row in j2.get("data", []):
        key = row.get("key", [])
        vals = row.get("values", [])
        if len(key) < 3 or not vals:
            continue
        tag = _scb_month_to_tag(str(key[2]))
        if tag is None:
            continue
        try:
            v = float(vals[0])
        except (TypeError, ValueError):
            continue
        load[tag] = load.get(tag, 0.0) + v
    out = []
    note = ("SCB fallback (energy-charts outage): wind=EN0108A/Elprod "
            "Vindkraft, load=EN0108A/ElEO Anvandning SE1-4 sum; SCB "
            "metered statistics, ~2mo lag, recent months absent by design")
    base = {
        "source": "scb-fallback",
        "table": "EN0108/EN0108A",
        "frequency": "monthly",
        "retrieved_utc": retrieved,
        "record_type": "series",
        "notes": note,
    }
    for tag, wg in sorted(wind.items()):
        lg = round(load.get(tag, 0.0), 1)
        out.append(dict(base, variable_code="energy-charts/wind-energy/se-national",
                        period_start=tag, period_end=tag,
                        value=round(wg, 1), unit="GWh", url=SCB_EO_PRODURL))
        if lg:
            out.append(dict(base, variable_code="energy-charts/load/se-national",
                            period_start=tag, period_end=tag,
                            value=lg, unit="GWh", url=SCB_EO_URL))
            share = round(wg / lg * 100.0, 1)
            out.append(dict(base,
                            variable_code="energy-charts/wind-share/se-national",
                            period_start=tag, period_end=tag,
                            value=share, unit="%", url=SCB_EO_URL))
    return out


def fetch_wind_monthly_with_fallback(retrieved):
    """Primary energy-charts path; on failure, the SCB EN0108 fallback.
    Non-destructive: the fallback only APPENDS rows (distinct dedup keys);
    existing EC rows are never touched. Logged to stderr so a build ledger
    shows when the fallback fired."""
    try:
        return fetch_wind_monthly(retrieved)
    except Exception as e:  # noqa: BLE001
        sys.stderr.write("energy-charts primary failed (%s); "
                         "trying SCB EN0108 fallback\n" % e)
        return fetch_wind_monthly_scb_fallback(retrieved)


def validate():
    """Re-read OUT; every line must parse and carry REQUIRED fields."""
    problems = []
    n = 0
    with open(OUT, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            n += 1
            try:
                o = json.loads(line)
            except Exception as e:  # noqa: BLE001
                problems.append("line %d: bad JSON (%s)" % (i, e))
                continue
            for k in REQUIRED:
                if k not in o:
                    problems.append("line %d: missing field %s" % (i, k))
    return n, problems


def main():
    retrieved = now_utc()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    existing, before = load_existing()

    errors = []
    new_rows = []
    for name, fn in (("scb-ElProdAr", fetch_scb),
                     ("scb-ElProdAr-prodslag", fetch_scb_prodslag),
                     ("scb-AnlInstEffBrProd", fetch_scb_anlinst_eff),
                     ("scb-ElAnvSNI2007Ar", fetch_scb_sector_demand),
                     ("svk-ckan", fetch_svk),
                     ("svk-flows-daily", fetch_svk_flows_daily),
                     ("svk-reserves-monthly", fetch_svk_reserves_monthly),
                     ("energy-charts-wind-monthly",
                      fetch_wind_monthly_with_fallback)):
        try:
            rows = fn(retrieved)
            added = 0
            for o in rows:
                if dedup_key(o) in existing:
                    continue
                existing.add(dedup_key(o))
                new_rows.append(o)
                added += 1
            print("%s: fetched %d rows, %d new (dedup skip %d)"
                  % (name, len(rows), added, len(rows) - added))
        except Exception as e:  # noqa: BLE001
            errors.append("%s: %s" % (name, e))
            print("%s: ERROR %s" % (name, e))

    with open(OUT, "a", encoding="utf-8") as f:
        for o in new_rows:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")

    n, problems = validate()
    print("validate: %d total rows, %d problems" % (n, len(problems)))
    for p in problems[:10]:
        print("  " + p)

    if errors or problems:
        return 1
    print("rc0: fetch + validate clean (rows %d -> %d)" % (before, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())