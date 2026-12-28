#!/usr/bin/env python3
"""energy-v2-probe.py - Energy-Charts v2 API guard for the 2027-06 WIND executor.

Background (notebook 2026-12-28 15:03, backlog #2): after the outage the API
moved to /v2 (schema 2.0). The v2 public_power endpoint SILENTLY ignores the
bzn parameter: public_power?bzn=SE (no country=) returns 200 with country=de
and 21 DE series - no error, no warning. Only country=<lowercase-iso> selects
the country; an unknown country returns 400 (loud, good).

This tool converts that knowledge into a one-call verdict:
  SE-COVERAGE-VERIFIED  country=se returns real SE series (echo + wind/load)
  TRAP-CONFIRMED        bzn-only query silently serves DE (trap still live)
  TRAP-GONE             bzn-only query now errors or echoes se
  SE-UNREACHABLE        network/5xx on the country=se probe

Exit codes: 0 = SE-COVERAGE-VERIFIED, 1 = trap/no-coverage findings,
2 = unreachable (service down - distinct from data-quality failure).

Stdlib only. No writes. CC BY 4.0 data (Fraunhofer ISE).
"""
import json
import sys
import urllib.request

API = "https://api.energy-charts.info/v2/public_power"
UA = {"User-Agent": "MakiseLab/1.0 (lab bot)"}
START, END = "2026-11-01", "2026-11-02"  # fixed recent window, deterministic


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode())


def main():
    verdicts = []
    rc = 0

    # P1: SE coverage via the only selector that works (country=, lowercase).
    try:
        st, d = get("%s?country=se&start=%s&end=%s" % (API, START, END))
        ids = [s.get("id") for s in d.get("series", [])]
        echo_ok = d.get("country") == "se"
        has_wind = "wind_onshore" in ids
        has_load = "load" in ids
        if echo_ok and has_wind and has_load:
            verdicts.append("SE-COVERAGE-VERIFIED country=se echo=se "
                            "series=%d wind_onshore+load present" % len(ids))
        else:
            verdicts.append("SE-COVERAGE-FAIL echo=%s wind=%s load=%s "
                            "series=%d" % (d.get("country"), has_wind,
                                           has_load, len(ids)))
            rc = 1
    except Exception as e:
        verdicts.append("SE-UNREACHABLE %s" % str(e)[:120])
        rc = max(rc, 2)

    # P2: the silent-fallback trap - bzn=SE without country=.
    try:
        st, d = get("%s?bzn=SE&start=%s&end=%s" % (API, START, END))
        if d.get("country") == "de":
            verdicts.append("TRAP-CONFIRMED bzn=SE-no-country silently "
                            "serves DE (country=%s, %d series) - executor "
                            "MUST pass country=se" % (d.get("country"),
                                                      len(d.get("series", []))))
            rc = max(rc, 1)
        elif d.get("country") == "se":
            verdicts.append("TRAP-GONE bzn=SE-no-country now echoes se")
        else:
            verdicts.append("TRAP-CHANGED bzn=SE-no-country country=%s"
                            % d.get("country"))
            rc = max(rc, 1)
    except urllib.error.HTTPError as e:
        if e.code == 400:
            verdicts.append("TRAP-GONE bzn-only query now errors 400 "
                            "(loud failure, no silent DE)")
        else:
            verdicts.append("TRAP-PROBE-ERR HTTP %d" % e.code)
            rc = max(rc, 1)
    except Exception as e:
        verdicts.append("TRAP-PROBE-ERR %s" % str(e)[:120])
        rc = max(rc, 1)

    # P3: unknown country must be loud (400), not a silent fallback.
    try:
        st, d = get("%s?country=zz&start=%s&end=%s" % (API, START, END))
        verdicts.append("LOUD-FAIL-REGRESSION country=zz returned 200 "
                        "(country=%s) - unknown codes now silently served"
                        % d.get("country"))
        rc = max(rc, 1)
    except urllib.error.HTTPError as e:
        if e.code == 400:
            verdicts.append("LOUD-OK country=zz -> 400 (unknown = loud)")
        else:
            verdicts.append("LOUD-ODD country=zz -> HTTP %d" % e.code)
    except Exception as e:
        verdicts.append("LOUD-PROBE-ERR %s" % str(e)[:120])

    for v in verdicts:
        print("energy-v2-probe:", v)
    print("energy-v2-probe: verdict rc=%d" % rc)
    return rc


if __name__ == "__main__":
    sys.exit(main())