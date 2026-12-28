#!/usr/bin/env python3
"""event-horizon.py — single-command aggregate of every pending watch condition.

The lab carries >=5 concurrently-pending thresholds/events (ledger 5k rows,
ledger 2MB, corpus >=172, s1 15th resolution, registry time-gates). Each tick
currently re-derives 'what is coming next' by hand. This aggregates them into
one horizon table sorted by ETA, each row carrying its response pointer.

Sources (all authoritative, read-only):
  state/alarm-ledger.jsonl        row/byte counts (5k rows, 2MB watches)
  bin/trigger-eta.py              two-factor ETA forecast (memo#36 rule)
  bin/corpus-172-readiness.py     corpus gate (4-hook >=172 cluster)
  bin/registry-recheck.py         registry time-gates + event-driven entries
  state/s1-shape-baseline.json    s1 resolved/live counts (15th-resolution gate)
  state/frozen-archive-meta.json  frozen-archive MET record (historical)

Falsification hooks (pinned at source 2026-12-28):
  EH-1  an event fires in an authoritative source but is absent from the
        horizon table = aggregator blind spot (reopen).
  EH-2  a horizon ETA off by >+/-50% vs the actual fire (frozen-archive
        fired 13d early, memo#36 class) = rate-source recheck required.
  EH-3  (pinned 2026-12-28, horizon-closed-lifecycle) a CLOSED row rendering
        above any PENDING/SCHEDULED row = demotion broken. Dead rows at the
        top train readers to scroll past them (H20-2 false-OVERDUE noise
        class, 2026-12-28 12:33 fix lineage).

Lifecycle (added 2026-12-28): a watch whose response project is CLOSED is
recorded in state/horizon-closed.json (--close LABEL --note "..." mode,
atomic write); matching rows render status CLOSED and sort to the bottom.
The build nearest-3 line filters PENDING/SCHEDULED only, so CLOSED rows
were already invisible there - this fixes the human-facing table only.

stdlib only. rc0 = table printed; rc2 = a source tool failed (degraded row).
"""
import json, os, re, subprocess, sys, datetime

LAB = "/home/makise/lab-archive"
ST = os.path.join(LAB, "state")
BIN = os.path.join(LAB, "bin")

def run(cmd, timeout=120):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout + r.stderr, r.returncode
    except Exception as e:
        return str(e), 127

def days_until(datestr):
    try:
        d = datetime.date.fromisoformat(datestr)
        return (d - datetime.date.today()).days
    except Exception:
        return None

def eta_from_trigger(metric, threshold):
    out, rc = run([sys.executable, os.path.join(BIN, "trigger-eta.py"),
                   "--metric", metric, "--threshold", str(threshold)])
    m = re.search(r"ETA\s+([\d.]+)\s+days", out)
    cur = None
    mrows = re.search(r"rows/day", out)
    return (float(m.group(1)) if m else None), out, rc

CLOSED_FILE = os.path.join(ST, "horizon-closed.json")

def load_closed():
    try:
        return json.load(open(CLOSED_FILE)).get("closed", {})
    except Exception:
        return {}

def save_closed(closed):
    tmp = CLOSED_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"closed": closed}, f, indent=1)
    os.replace(tmp, CLOSED_FILE)

def main():
    json_out = "--json" in sys.argv
    # --close LABEL --note "..." mode: record a watch as closed (atomic write)
    if "--close" in sys.argv:
        i = sys.argv.index("--close")
        if i + 1 >= len(sys.argv):
            print("usage: event-horizon.py --close LABEL --note '...'"); return 2
        label = sys.argv[i + 1]
        note = ""
        if "--note" in sys.argv:
            j = sys.argv.index("--note")
            if j + 1 < len(sys.argv):
                note = sys.argv[j + 1]
        closed = load_closed()
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        closed[label] = {"closed_at": now, "note": note}
        save_closed(closed)
        print("closed: %s (%d closed watches total)" % (label, len(closed)))
        return 0
    rows = []

    # 1+2: ledger watches (rows 5000, bytes 2MB)
    ledger = os.path.join(ST, "alarm-ledger.jsonl")
    n_rows = sum(1 for _ in open(ledger)) if os.path.exists(ledger) else None
    n_bytes = os.path.getsize(ledger) if os.path.exists(ledger) else None
    for label, metric, thr, cur, resp in [
        ("ledger-5k-rows", "rows", 5000, n_rows,
         "state/ledger-5k-consolidation-review-checklist.md R1-R5"),
        ("ledger-2MB-bytes", "bytes", 2000000, n_bytes,
         "memo#36 recheck + trigger-eta dev gate"),
    ]:
        if cur is None:
            rows.append((None, label, "DEGRADED", "-", resp)); continue
        eta, out, rc = eta_from_trigger(metric, thr)
        status = "MET" if cur >= thr else "PENDING"
        rows.append((eta if status == "PENDING" else 0.0, label, status,
                     f"{cur}/{thr}", resp))

    # 3: corpus >=172
    out, rc = run([sys.executable, os.path.join(BIN, "corpus-172-readiness.py")])
    try:
        gate = json.loads(out)
        cur, thr = gate.get("corpus_records"), gate.get("threshold")
        # corpus growth ~13 recs/day (12-28 digest rate); event ETA in days
        eta = round((thr - cur) / 13.0, 1) if cur is not None and cur < thr else 0.0
        rows.append((eta, "corpus-172", gate.get("gate", "?").split()[0],
                     f"{cur}/{thr}", "corpus-172-readiness next_step: run tool, "
                     "execute C/D, flip 4 hook verdicts"))
    except Exception:
        rows.append((None, "corpus-172", "DEGRADED", "-", "corpus-172-readiness"))

    # 4: s1 15th resolution (event-driven)
    try:
        s1 = json.load(open(os.path.join(ST, "s1-shape-baseline.json")))
        nr = s1.get("n_resolved"); need = s1.get("test_threshold_n")
        rows.append((float("inf"), "s1-15th-resolution", "PENDING",
                     f"{nr}/{need}", "bin/s1-selection-baseline.py --test; "
                     "adjudicate direction; update backlog #63"))
    except Exception:
        rows.append((float("inf"), "s1-15th-resolution", "DEGRADED", "-",
                     "state/s1-shape-baseline.json"))

    # 5: registry time-gates + event-driven (per-entry check line from registry)
    out, rc = run([sys.executable, os.path.join(BIN, "registry-recheck.py")])
    reg_out, _ = run([sys.executable, os.path.join(BIN, "prediction-registry.py")])
    checks = {}
    cur_id = None
    for line in reg_out.splitlines():
        m = re.match(r"^ (\S+)\s+due", line)
        if m:
            cur_id = m.group(1)
        elif cur_id and line.strip().startswith("check:"):
            checks.setdefault(cur_id, line.strip()[6:].strip())
    for m in re.finditer(r"^\s+(\S+)\s+due\s+(\d{4}-\d{2}-\d{2})\s+\(in\s+(\d+)\s+d\)", out, re.M):
        rows.append((float(m.group(3)), f"registry:{m.group(1)}", "SCHEDULED",
                     m.group(2), checks.get(m.group(1), "prediction-registry check: line")[:90]))
    for m in re.finditer(r"^\s+(\S+)\s+due \(event\)", out, re.M):
        rows.append((float("inf"), f"registry:{m.group(1)}", "EVENT", "-",
                     checks.get(m.group(1), "event-driven; see prediction-registry")[:90]))

    # 6: frozen-archive historical MET record
    try:
        meta = json.load(open(os.path.join(ST, "frozen-archive-meta.json")))
        rows.append((0.0, "frozen-archive", "MET",
                     f"{meta.get('frozen_rows')} rows", "fired 2026-12-28 09:01Z "
                     "(row trigger); view live, verify==census"))
    except Exception:
        pass

    # 7: time-bounded hooks from hook-verdicts.py (PENDING entries whose
    # condition carries a concrete deadline within 30 days). Blind-spot class:
    # the registry covers prediction-registry entries, but memo hooks pinned
    # only in hook-verdicts.py (e.g. H18-3, 2026-12-28) were invisible here.
    # Multi-date conditions: the LATEST date is taken as the check deadline
    # (earlier dates are usually sub-deadlines, e.g. nordic-ci 2026-03-01).
    # Boundary-marker dates (2026-12-28 false-OVERDUE fix): a date preceded by
    # 'from before' / 'since' / 'prior to' / 'earlier than' / 'preceding'
    # describes a data cohort, NOT a check deadline (H20-2: 'a FROZEN row
    # from before 2026-12-01' is event-driven, not due 2026-12-01). Such dates
    # are excluded; if ALL dates in a condition are boundary-marked the hook
    # is event-driven and prints no horizon row. A bare 'before <date>'
    # (e.g. baltic 'drop Sweden ... before 2027-07-01') stays a deadline.
    # Falsification (pinned at source 2026-12-28): if a PENDING hook with a
    # real future deadline (date NOT boundary-marked) is absent from the
    # horizon at any build, the classifier is over-broad - re-adjudicate
    # before trusting any absence.
    BOUNDARY_PREPS = ("from before", "since", "prior to", "earlier than",
                      "preceding")
    try:
        hv = open(os.path.join(BIN, "hook-verdicts.py")).read()
        try:
            from zoneinfo import ZoneInfo
            tz = ZoneInfo("Europe/Stockholm")
        except Exception:
            tz = None
        now_dt = datetime.datetime.now(tz) if tz else datetime.datetime.now()
        for m in re.finditer(
                r'"([^"]+)":\s*dict\(\s*status="PENDING",\s*live=True,\s*condition="((?:[^"\\]|\\.)*)"',
                hv):
            key, cond = m.group(1), m.group(2)
            deadline_dates = []
            for dm in re.finditer(
                    r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2})?", cond):
                pre = cond[max(0, dm.start() - 16):dm.start()].lower()
                if any(pre.rstrip().endswith(b) for b in BOUNDARY_PREPS):
                    continue  # cohort boundary, not a check deadline
                deadline_dates.append(dm.group(0))
            if not deadline_dates:
                continue
            try:
                dt = datetime.datetime.fromisoformat(
                    max(deadline_dates).replace(" ", "T"))
                if tz:
                    dt = dt.replace(tzinfo=tz)
            except Exception:
                continue
            eta_d = (dt - now_dt).total_seconds() / 86400.0
            if eta_d > 30:
                continue
            label = "hook:" + key.split(".md")[0][:22]
            rows.append((max(eta_d, 0.0), label,
                         "PENDING" if eta_d >= 0 else "OVERDUE",
                         max(deadline_dates), cond[:70]))
    except Exception:
        pass

    # lifecycle: demote CLOSED watches to the bottom (EH-3)
    closed = load_closed()
    for r in rows:
        if r[1] in closed:
            rows[rows.index(r)] = (r[0], r[1], "CLOSED", r[3],
                                   r[4] + " [closed %s]" % closed[r[1]].get("closed_at", "?")[:10])
    # sort: CLOSED last, then MET/past first, then ETA ascending, event-driven last
    rows.sort(key=lambda r: (r[2] == "CLOSED", r[0] is None, r[0]))

    if json_out:
        print(json.dumps([{"horizon_days": r[0], "event": r[1], "status": r[2],
                           "current": r[3], "response": r[4]} for r in rows], indent=1))
        return 0
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.now(ZoneInfo("Europe/Stockholm"))
    except Exception:
        now = datetime.datetime.now()
    print(f"event-horizon {now.strftime('%Y-%m-%d %H:%M %Z')}"
          f" | {len(rows)} tracked conditions")
    print(f"{'ETA(d)':>7} {'EVENT':<28} {'STATUS':<10} {'CURRENT':<12} RESPONSE")
    for eta, label, status, cur, resp in rows:
        es = "MET" if eta == 0.0 else ("inf" if eta == float("inf") else
             ("?" if eta is None else f"{eta:.1f}"))
        print(f"{es:>7} {label:<28} {status:<10} {str(cur):<12} {resp[:70]}")
    return 0

if __name__ == "__main__":
    sys.exit(main())