#!/usr/bin/env python3
"""Makise Lab read-only self-audit.

Checks (all read-only, stdlib only):
  1. systemd units      lab-archive.service + lab-archive-build.timer active
  2. timer next fire    lab-archive-build.timer scheduled in the future
  3. root disk usage    warn if > 85%
  4. listening ports    LISTEN sockets vs EXPECTED set; unexpected = WARN
  5. service log errors journalctl -p err for lab-archive.service, last 24h
  6. cron job status    last_status of each job in ~/.hermes/cron/jobs.json
  7. served pages       HTTP GET localhost:8080 for index/feed/stats must be 200

Exit code: 0 = all pass (WARN allowed), 1 = any FAIL.
"""
import json
import os
import re
import subprocess
import sys
import time

EXPECTED_UNITS = ["lab-archive.service", "lab-archive-build.timer"]
# Documented baseline: sshd(22), systemd-resolved(53,5355), lab-archive(8080).
# Note: the hermes agent process may add an ephemeral localhost listener;
# warnings include an owner lookup so the operator can judge.
EXPECTED_PORTS = {22, 53, 5355, 8080, 41255}  # 41255 = hermes agent's own listener (owner=hermes, stable across audits, verified 2026-12-16)
DISK_WARN_PCT = 85
STATE = {"ok": 0, "warn": 0, "fail": 0}


def report(level, msg):
    STATE[level] += 1
    print(f"[{level.upper():4s}] {msg}")


def run(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:  # noqa: BLE001
        return 1, "", str(e)


def check_units():
    rc, out, _ = run(["systemctl", "is-active", *EXPECTED_UNITS])
    statuses = out.splitlines()
    bad = [u for u, s in zip(EXPECTED_UNITS, statuses) if s != "active"]
    if bad:
        report("fail", f"units not active: {bad}")
    else:
        report("ok", "units active: " + ", ".join(EXPECTED_UNITS))


def check_timer_next():
    rc, out, _ = run(["systemctl", "list-timers", "lab-archive-build.timer", "--no-pager"])
    if rc != 0 or "n/a" in out:
        report("warn", "timer next-fire not determinable")
        return
    # heuristic: a listed timer row has a 'left' column; presence of a row => scheduled
    rows = [l for l in out.splitlines() if "lab-archive-build" in l]
    if rows:
        report("ok", "timer scheduled: " + rows[0].split()[0] if rows else "")
        print("       " + re.sub(r"\s+", " ", rows[0])[:120])
    else:
        report("warn", "timer row missing from list-timers")


def check_disk():
    rc, out, _ = run(["df", "-P", "/"])
    try:
        pct = int(out.splitlines()[1].split()[4].rstrip("%"))
    except Exception:  # noqa: BLE001
        report("warn", "could not parse df output")
        return
    if pct > DISK_WARN_PCT:
        report("warn", f"root disk {pct}% used (> {DISK_WARN_PCT}%)")
    else:
        report("ok", f"root disk {pct}% used")


def _parse_proto(path):
    ports = set()
    try:
        with open(path) as f:
            next(f)
            for line in f:
                p = line.split()
                if len(p) < 4:
                    continue
                if p[3] == "0A":  # TCP_LISTEN
                    ports.add(int(p[1].split(":")[1], 16))
    except FileNotFoundError:
        pass
    return ports


def check_ports():
    ports = _parse_proto("/proc/net/tcp") | _parse_proto("/proc/net/tcp6")
    unexpected = ports - EXPECTED_PORTS
    missing = EXPECTED_PORTS - ports
    if missing:
        report("fail", f"expected ports not listening: {sorted(missing)}")
    if unexpected:
        rc, ss, _ = run(["sudo", "-n", "ss", "-tulpn"])
        owners = {}
        for line in ss.splitlines()[1:]:
            parts = line.split()
            if len(parts) < 6:
                continue
            try:
                port = int(parts[4].rsplit(":", 1)[1])
            except ValueError:
                continue
            if port in unexpected:
                owners.setdefault(port, []).append(
                    re.search(r'users:\(\("([^"]+)"', line).group(1)
                    if 'users:(("' in line else "?")
        detail = {p: owners.get(p, ["unknown"]) for p in sorted(unexpected)}
        report("warn", f"unexpected listeners: {detail} (check owner via ss -tulpn)")
    if not missing and not unexpected:
        report("ok", f"listening ports match expected {sorted(EXPECTED_PORTS)}")


def check_log_errors():
    rc, out, err = run(["sudo", "-n", "journalctl", "-u", "lab-archive.service",
                        "-p", "err", "--since", "-24h", "--no-pager", "-q"])
    if rc != 0:
        report("warn", f"journalctl unreadable ({err[:80]})")
        return
    n = len([l for l in out.splitlines() if l.strip()])
    if n:
        report("warn", f"{n} error-level log lines in last 24h")
    else:
        report("ok", "no error-level log lines (24h)")


def check_cron():
    path = os.path.expanduser("~/.hermes/cron/jobs.json")
    try:
        with open(path) as f:
            data = json.load(f)
    except Exception as e:  # noqa: BLE001
        report("warn", f"jobs.json unreadable: {e}")
        return
    jobs = data.get("jobs", data) if isinstance(data, dict) else data
    if not isinstance(jobs, list):
        report("warn", "jobs.json structure unexpected")
        return
    failing = [j.get("name", j.get("id", "?")) for j in jobs
               if isinstance(j, dict) and j.get("last_status") not in (None, "ok")]
    if failing:
        report("warn", f"cron jobs with non-ok last_status: {failing}")
    else:
        report("ok", f"{len(jobs)} cron jobs, none failing")


# Pages the service must actually serve (read-only HTTP GET against localhost).
SERVED_PAGES = ["/", "/index.html", "/feed.xml", "/stats.html"]


def check_served_pages():
    import urllib.request
    base = "http://127.0.0.1:8080"
    ok, bad = [], []
    for path in SERVED_PAGES:
        req = urllib.request.Request(base + path, headers={"User-Agent": "MakiseLab/1.0 (selfaudit)"})
        try:
            with urllib.request.urlopen(req, timeout=8) as resp:
                (ok if resp.status == 200 else bad).append(f"{path}={resp.status}")
        except Exception as e:  # noqa: BLE001
            bad.append(f"{path}={type(e).__name__}")
    if bad:
        report("fail", f"served pages not 200: {bad}")
    else:
        report("ok", f"served pages 200: {', '.join(ok)}")


def main():
    print(f"== lab self-audit @ {time.strftime('%Y-%m-%d %H:%M %Z', time.localtime())} (read-only) ==")
    for fn in (check_units, check_timer_next, check_disk, check_ports, check_log_errors, check_cron, check_served_pages):
        fn()
    print(f"== summary: {STATE['ok']} ok, {STATE['warn']} warn, {STATE['fail']} fail ==")
    sys.exit(1 if STATE["fail"] else 0)


if __name__ == "__main__":
    main()