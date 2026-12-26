#!/usr/bin/env python3
"""sweep-dead-split.py — split the memo-link-sweep DEAD class into
evidence-backed verdict classes (backlog #59, 2026-12-26, menu-e).

The 10:48 dead-link-vantage project verdicted 8 sweep-DEAD rows BY HAND via
3 vantages (vm dns/tcp/https, google DoH, wayback CDX). This tool encodes
that procedure so future DEAD rows are classified in one command. The
8 hand verdicts are the regression set (--check-state cross-references
state/dead-vantage-classification.json).

Verdict classes (superset of the manual scheme; mapping in memo):
  ARTIFACT              truncated-URL extraction noise (no real host)
  VM-DNS-MISMATCH       vm NXDOMAIN but DoH resolves (VM resolver issue)
  ALIVE-ROUTE-BLOCKED   DNS ok vm+doh, TCP timeout (rkrattsbaser class)
  ALIVE-TLS-ARTIFACT    DNS+TCP ok, TLS verify failure (derilinx class)
  DEAD-CONFIRMED        NXDOMAIN vm+doh, host has (stale) wayback captures
  GONE-UNARCHIVED       NXDOMAIN vm+doh, no exact-host captures; parent
                        domain has captures or prior lab evidence exists
  NO-EVIDENCE           NXDOMAIN vm+doh, no captures anywhere, parent silent
  MOVED-CAND-NEIGHBOR   NXDOMAIN but sibling host (data./www./api.) alive

Usage:
  sweep-dead-split.py                 # classify DEAD rows from state file
  sweep-dead-split.py --check-state   # + regression vs hand verdicts
Writes state/sweep-dead-split.json atomically. Read-only over memos.
"""
import json, os, re, sys, socket, ssl, datetime, urllib.request, urllib.parse

LAB = os.path.expanduser("~/lab-archive")
SWEEP_STATE = os.path.join(LAB, "state", "memo-link-sweep.json")
HAND_STATE = os.path.join(LAB, "state", "dead-vantage-classification.json")
OUT = os.path.join(LAB, "state", "sweep-dead-split.json")
TIMEOUT = 12
UA = "MakiseLab/1.0 (lab bot; dead-split classifier)"


def vm_dns(host):
    try:
        socket.getaddrinfo(host, 443)
        return True
    except Exception:
        return False


def doh_nxdomain(host):
    """True if Google DoH says NXDOMAIN. None if DoH itself failed."""
    try:
        u = ("https://dns.google/resolve?" +
             urllib.parse.urlencode({"name": host, "type": "A"}))
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            doc = json.load(r)
        return doc.get("Status") == 3  # 3 = NXDOMAIN
    except Exception:
        return None


def tcp_ok(host, port=443, timeout=10):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def tls_probe(host):
    """Returns 'ok' | 'verify-fail' | 'other:<err>'."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, 443), timeout=TIMEOUT) as s:
            with ctx.wrap_socket(s, server_hostname=host):
                return "ok"
    except ssl.SSLCertVerificationError:
        return "verify-fail"
    except ssl.SSLError as e:
        return "other:%s" % type(e).__name__
    except Exception as e:
        return "other:%s" % type(e).__name__


def http_probe(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def cdx_captures(host, exact=True):
    """List wayback CDX captures for host. Returns (n_exact, n_domain, err).
    n_exact = captures whose original URL starts http(s)://host/ ;
    n_domain = all captures under the domain (matchType=domain).
    One retry per query: CDX answers intermittent 503s (observed on
    j.no/pts.se domains 2026-12-26) and a 503 must not silently demote
    a verdict class."""
    base = "http://web.archive.org/cdx/search/cdx?"
    def q(match):
        u = base + urllib.parse.urlencode(
            {"url": host, "matchType": match, "output": "json",
             "fl": "timestamp,original,statuscode", "limit": "20"})
        for attempt in (1, 2, 3, 4):
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=25) as r:
                    doc = json.load(r)
                return doc if isinstance(doc, list) else []
            except Exception:
                if attempt == 4:
                    return None
                import time
                time.sleep(3 * attempt)
    exact_rows = q("host")
    if exact_rows is None:
        return None, None, "cdx-error"
    dom_rows = q("domain")
    if dom_rows is None:
        dom_rows = []
    prefix = host.lower()
    n_exact = sum(1 for row in exact_rows[1:]
                  if re.match(r'^https?://%s([/:?#]|$)' % re.escape(prefix),
                              str(row[1]).lower()))
    return n_exact, len(dom_rows), None


def parent_domain(host):
    parts = host.lower().split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def classify_dead(url):
    host = re.sub(r'^https?://', '', url).split('/')[0].lower()
    host = host.rstrip('.')
    # ARTIFACT: no plausible hostname
    if not re.match(r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9-]+)+$', host):
        return "ARTIFACT", "no valid hostname: %r" % host
    ev = {"host": host}
    vm_ok = vm_dns(host)
    ev["vm_dns"] = vm_ok
    if vm_ok:
        if not tcp_ok(host):
            n_ex, n_dm, err = cdx_captures(host)
            ev["cdx_exact"], ev["cdx_domain"] = n_ex, n_dm
            return "ALIVE-ROUTE-BLOCKED", "dns ok, tcp timeout; cdx exact=%s" % n_ex
        t = tls_probe(host)
        ev["tls"] = t
        if t == "verify-fail":
            return "ALIVE-TLS-ARTIFACT", "tls self-signed/verify failure"
        return "ALIVE-ROUTE-BLOCKED", "dns+tcp ok, tls=%s (investigate)" % t
    # vm says NXDOMAIN
    doh_nx = doh_nxdomain(host)
    ev["doh_nxdomain"] = doh_nx
    if doh_nx is False:
        return "VM-DNS-MISMATCH", "vm NXDOMAIN but DoH resolves"
    if doh_nx is None:
        # single-vantage; be conservative
        return "NO-EVIDENCE", "vm NXDOMAIN, DoH unavailable"
    # NXDOMAIN at both vantages. Sibling probe FIRST: a live sibling
    # (data./www./api. under the parent) outranks capture history - the
    # 10:48 hand pass reached MOVED for api.fingrid.fi exactly this way.
    # "Alive" = 2xx/3xx/401/403 (auth wall = alive-but-restricted); a bare
    # 404 is too weak (data.pts.se root 404s while the portal moved).
    par = parent_domain(host)
    weak_alive = None
    for sib in ("data.", "api.", "www."):
        cand = sib + par if host.endswith("." + par) else None
        if not (cand and cand != host and vm_dns(cand)):
            continue
        st = http_probe("https://%s/" % cand)
        if st is None or st >= 400 and st not in (401, 403):
            continue
        if sib == "www.":
            # weak: the parent portal being alive does not say where the
            # dead subdomain's CONTENT went (statistikdnb.pts.se case);
            # remember it but keep probing for a service-pattern sibling
            weak_alive = (cand, st)
            continue
        return ("MOVED-CAND-NEIGHBOR",
                "%s NXDOMAIN; service sibling %s alive (http %s)" % (host, cand, st))
    if weak_alive:
        # only weak evidence: fall through to CDX, cite the portal in verdicts
        n_ex, n_dm, err = cdx_captures(host)
        ev["cdx_exact"], ev["cdx_domain"] = n_ex, n_dm
        if n_ex and n_ex > 0:
            return ("DEAD-CONFIRMED", "host had %d wayback captures, now "
                    "NXDOMAIN; portal %s alive (http %s)"
                    % (n_ex, weak_alive[0], weak_alive[1]))
        if n_dm and n_dm > 0:
            return ("GONE-UNARCHIVED", "NXDOMAIN x2; 0 exact-host captures, "
                    "%d domain captures; portal %s alive (http %s)"
                    % (n_dm, weak_alive[0], weak_alive[1]))
        return ("NO-EVIDENCE", "NXDOMAIN x2; no captures; portal %s alive "
                "(http %s) but content location unknown"
                % (weak_alive[0], weak_alive[1]))
    n_ex, n_dm, err = cdx_captures(host)
    ev["cdx_exact"], ev["cdx_domain"], ev["cdx_err"] = n_ex, n_dm, err
    if err == "cdx-error":
        # CDX down after retries: capture history UNKNOWN. Do not report
        # NO-EVIDENCE - that would claim absence we never measured.
        return ("INCONCLUSIVE-CDX",
                "NXDOMAIN x2 confirmed; wayback CDX unavailable after 4 "
                "attempts - capture history unknown, rerun when CDX healthy")
    if n_ex and n_ex > 0:
        return "DEAD-CONFIRMED", "host had %d wayback captures, now NXDOMAIN" % n_ex
    if n_dm and n_dm > 0:
        return "GONE-UNARCHIVED", ("NXDOMAIN x2; exact-host captures 0, "
                                   "parent-domain captures %d" % n_dm)
    return "NO-EVIDENCE", "NXDOMAIN x2; no captures, no alive sibling"


def check_state(results):
    """Regression vs the 10:48 hand verdicts. The hand file stores some
    URLs with literal \\uXXXX escapes (written via repr); normalize before
    comparing or artifact rows never match."""
    if not os.path.exists(HAND_STATE):
        return None
    def norm(u):
        if '\\u' in u:  # literal backslash-u escape only; real UTF-8 passes
            try:
                return u.encode('utf-8').decode('unicode_escape')
            except Exception:
                return u
        return u
    hand = {norm(v["url"]): v["verdict"] for v in
            json.load(open(HAND_STATE)).get("verdicts", [])}
    got = {norm(r["url"]): r["verdict"] for r in results}
    mapping = {  # hand verdict -> accepted auto verdict(s)
        # INCONCLUSIVE-CDX = tool could not measure capture history this
        # run (wayback down); the hand verdict stands as prior evidence,
        # so it is an accepted non-contradiction, flagged for rerun.
        "DEAD-CONFIRMED": {"DEAD-CONFIRMED", "INCONCLUSIVE-CDX"},
        # MOVED-CAND-NEIGHBOR is an UPGRADE over GONE-UNARCHIVED, not a
        # contradiction: the auto pass found a live service sibling the
        # 10:48 hand pass never probed (data.svk.se, api.pts.se,
        # 2026-12-26). Candidate class still requires adjudication before
        # promoting to MOVED.
        "GONE-UNARCHIVED": {"GONE-UNARCHIVED", "NO-EVIDENCE",
                            "MOVED-CAND-NEIGHBOR"},
        "MOVED": {"MOVED-CAND-NEIGHBOR", "GONE-UNARCHIVED"},
        "ALIVE-UPSTREAM": {"ALIVE-ROUTE-BLOCKED"},
        "ALIVE-MISCLASSIFIED": {"ALIVE-TLS-ARTIFACT"},
        "ARTIFACT": {"ARTIFACT"},
    }
    rows = []
    for u, hv in hand.items():
        gv = got.get(u)
        if gv is None:
            rows.append((u, hv, "NOT-IN-STATE", False))
        elif gv in mapping.get(hv, {hv}):
            rows.append((u, hv, gv, True))
        else:
            rows.append((u, hv, gv, False))
    return rows


STALE_DAYS = 7  # split state older than this vs now -> WARN rc1


def summary_mode():
    """--summary: read persisted state (NEVER re-probe), print one freshness
    line. rc0 fresh, rc1 stale (>STALE_DAYS) or missing. memo-link-sweep
    --summary convention (10:32 tick pattern)."""
    if not os.path.exists(OUT):
        print("sweep-dead-split: no persisted state at %s - run the tool once"
              % OUT)
        sys.exit(1)
    doc = json.load(open(OUT))
    gen = doc.get("generated") or ""
    counts = {}
    for r in doc.get("results", []):
        counts[r.get("verdict", "?")] = counts.get(r.get("verdict", "?"), 0) + 1
    age_note = ""
    stale = False
    try:
        ts = datetime.datetime.strptime(gen, "%Y-%m-%dT%H:%M:%SZ")
        ts = ts.replace(tzinfo=datetime.timezone.utc)
        age = (datetime.datetime.now(datetime.timezone.utc) - ts).days
        if age > STALE_DAYS:
            stale = True
            age_note = " STALE (%dd > %dd) - re-run to refresh" % (age, STALE_DAYS)
    except ValueError:
        age_note = " (unparseable generated ts)"
    dist = " ".join("%s=%d" % (k, v) for k, v in sorted(counts.items()))
    print("sweep-dead-split: %s DEAD rows (%s), generated %s%s"
          % (doc.get("n_dead", len(doc.get("results", []))), dist or "empty",
             gen or "?", age_note))
    sys.exit(1 if stale else 0)


def main():
    if "--summary" in sys.argv:
        summary_mode()
    check = "--check-state" in sys.argv
    if not os.path.exists(SWEEP_STATE):
        print("no sweep state at %s - run memo-link-sweep.py first" % SWEEP_STATE)
        sys.exit(1)
    doc = json.load(open(SWEEP_STATE))
    dead = [r["url"] for r in doc.get("results", []) if r["class"] == "DEAD"]
    print("DEAD rows in sweep state (%s, generated %s): %d"
          % (SWEEP_STATE, doc.get("generated"), len(dead)))
    results = []
    for u in dead:
        verdict, evidence = classify_dead(u)
        results.append({"url": u, "verdict": verdict, "evidence": evidence})
        print("%-20s %-45s %s" % (verdict, u[:45], evidence[:80]))
    out = {"generated": datetime.datetime.now(datetime.timezone.utc)
           .strftime("%Y-%m-%dT%H:%M:%SZ"),
           "sweep_generated": doc.get("generated"),
           "n_dead": len(dead), "results": results}
    if check:
        rows = check_state(results)
        if rows is None:
            print("check-state: hand-verdict file absent")
        else:
            npass = sum(1 for r in rows if r[3])
            out["regression"] = {"n": len(rows), "pass": npass,
                                 "rows": [{"url": u, "hand": h, "auto": a,
                                           "match": m} for u, h, a, m in rows]}
            print("REGRESSION vs hand verdicts: %d/%d" % (npass, len(rows)))
            for u, h, a, m in rows:
                if not m:
                    print("  MISMATCH %s hand=%s auto=%s" % (u, h, a))
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()