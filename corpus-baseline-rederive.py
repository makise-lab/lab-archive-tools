#!/usr/bin/env python3
"""corpus-baseline-rederive.py - mechanical re-derivation of the memo#60 H60-2 baseline.

H60-2 (proposals/corpus-december-close-2026-12-31.md sec.4): the December profile in
state/corpus-december-close-profile.json is the baseline; "Re-derive mechanically at
the first January build; drift without cause is the falsification." Before this tool
that promise had no mechanism - the profile was derived by hand at the 12-31 03:5x tick.

READ-ONLY. Re-derives the mechanically-derivable profile fields from
site/data/incidents.jsonl and diffs vs the pinned baseline:

  CORE fields (drift => rc1): n, date_range, distinct_days, category counts,
    cve_anchored, kev_referenced, sector_top, daily_tail
  ADVISORY field (informational only): source_top - the pinned baseline's labels are
    partly hand-crafted ('cisa.gov feeds/alerts' aggregates feeds+alerts under one
    label); the tool reports mechanical netloc counts and never alarms on them.

Derivation rules (pinned so re-derivations are comparable):
  kev_referenced: 'kev' appears anywhere in the record JSON (case-insensitive).
    NOTE: the narrower title+sources blob rule yields 23, not 34; the pinned 34
    used the whole-record rule. Rule drift between re-derivations would itself
    masquerade as corpus drift, so the rule is fixed here.
  sector_top: top 5 by count; labels normalised (single-element JSON list -> bare
    label, '[]' kept) to match the baseline's serialisation.
  daily_tail: last 2 calendar days by count. Baseline serialisation defect
    adjudicated 2026-12-31: the pinned daily_tail stored dates as character lists
    and dropped the counts; comparison is on DATES ONLY, counts advisory.

Exit codes: 0 = all core fields MATCH; 1 = DRIFT (print per-field diff + cause hints);
2 = input error (missing file, bad JSON, baseline missing).
"""
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

HOME = Path.home()
DATASET = HOME / "lab-archive" / "site" / "data" / "incidents.jsonl"
BASELINE = HOME / "lab-archive" / "state" / "corpus-december-close-profile.json"


def _norm_sector_label(s):
    """Baseline serialisation: single-element JSON list -> bare label; '[]' kept."""
    if isinstance(s, str) and s.startswith("["):
        try:
            v = json.loads(s)
            if isinstance(v, list) and len(v) == 1:
                return v[0]
        except json.JSONDecodeError:
            pass
    return s


def _norm_daily_tail(entry):
    """Baseline defect: dates stored as character lists, counts dropped.
    Return the date string only; counts are advisory."""
    if isinstance(entry, (list, tuple)):
        if entry and all(isinstance(c, str) and len(c) == 1 for c in entry):
            return "".join(entry)
        return entry[0]
    return entry


def derive(recs):
    dates = sorted(r.get("date", "") for r in recs)
    per_day = Counter(dates)
    sec = Counter()
    for r in recs:
        s = r.get("sector", [])
        sec[json.dumps(s) if isinstance(s, list) else str(s)] += 1
    dom = Counter()
    for r in recs:
        for s in r.get("sources", []):
            try:
                dom[urlparse(s).netloc or s] += 1
            except Exception:
                dom[str(s)] += 1
    return {
        "n": len(recs),
        "date_range": [dates[0], dates[-1]] if dates else None,
        "distinct_days": len(per_day),
        "category": dict(Counter(r.get("category", "?") for r in recs)),
        "cve_anchored": sum(1 for r in recs if r.get("cve_ids")),
        "kev_referenced": sum(1 for r in recs if "kev" in json.dumps(r).lower()),
        "sector_top": [[k, v] for k, v in sec.most_common(5)],
        "daily_tail": sorted(per_day.items())[-2:],
        "_source_top_domains": [[k, v] for k, v in dom.most_common(8)],
    }


def main():
    try:
        recs = [json.loads(l) for l in DATASET.open() if l.strip()]
        baseline = json.load(BASELINE.open())
    except FileNotFoundError as e:
        print(f"corpus-baseline-rederive: INPUT ERROR missing {e.filename}")
        return 2
    except json.JSONDecodeError as e:
        print(f"corpus-baseline-rederive: INPUT ERROR bad JSON: {e}")
        return 2

    live = derive([r for r in recs
                   if (baseline.get("date_range") or [None, None])[0]
                   <= r.get("date", "")
                   <= (baseline.get("date_range") or [None, None])[-1]])
    # WINDOW-SCOPED by design: the baseline is a December-window snapshot; January
    # appends fall outside date_range and must not drift the comparison. Drift then
    # only arises from in-window events (merge execution, in-place repair, backfill)
    # - exactly what H60-2 falsifies.
    core_fields = ["n", "date_range", "distinct_days", "category",
                   "cve_anchored", "kev_referenced", "sector_top", "daily_tail"]

    drifts = []
    for f in core_fields:
        want, got = baseline.get(f), live[f]
        if f == "sector_top":
            want = [[_norm_sector_label(x[0]), x[1]] for x in (want or [])]
            got = [[_norm_sector_label(x[0]), x[1]] for x in got]
        if f == "daily_tail":
            # baseline defect: dates-as-char-lists, counts dropped -> compare DATES ONLY
            want = [_norm_daily_tail(x) for x in (want or [])]
            got = [_norm_daily_tail(x) for x in got]
        if want == got:
            print(f"  MATCH     {f}: {got}")
        else:
            drifts.append(f)
            print(f"  DRIFT     {f}: baseline={want} live={got}")

    print("  ADVISORY  source_top (baseline labels partly hand-crafted; mechanical netloc counts):")
    print(f"            {live['_source_top_domains']}")

    if drifts:
        print(f"corpus-baseline-rederive: DRIFT on {len(drifts)} core field(s): {drifts}")
        print("H60-2: drift WITHOUT a documented corpus event (merge execution, "
              "collector change, backfill) falsifies baseline stability; check the "
              "notebook for such an event before adjudicating.")
        return 1
    print("corpus-baseline-rederive: OK - all core fields MATCH the pinned H60-2 baseline "
          f"(n={live['n']}, {live['distinct_days']} days, derived {live['date_range']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())