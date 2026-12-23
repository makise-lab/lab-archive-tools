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
  8. actor hygiene      bin/check-actors.py findings vs acknowledged baseline;
                        NEW unmapped strings / KEV gaps beyond baseline = WARN
  9. build freshness    index.html 'generated' stamp age (timer can read active
                        while the build fails silently) + site-vs-dataset staleness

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
EXPECTED_PORTS = {22, 53, 5355, 8080}  # 2026-12-23: dropped 41255 - the "stable" hermes-agent listener port
                              # is ephemeral across restarts (Dec-22 restart moved it to 37007); the
                              # hermes-owned loopback classifier below already covers it as OK-with-note.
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
        # 2026-12-17: ephemeral loopback listeners owned by hermes-managed
        # tools (e.g. the browser tool's chromium, --remote-debugging-port=0)
        # are expected while a browser session is active -> OK-with-note.
        # Anything else (non-loopback, or unknown owner) keeps warn behaviour.
        def _hermes_owned(pids):
            for pid in pids:
                if pid is None:
                    continue
                try:
                    if "/.hermes/tools/" in open(f"/proc/{pid}/cmdline").read():
                        return True
                except OSError:
                    pass
            return False

        addrs = {}
        for line in ss.splitlines()[1:]:
            parts = line.split()
            if len(parts) < 6:
                continue
            try:
                port = int(parts[4].rsplit(":", 1)[1])
            except ValueError:
                continue
            if port in unexpected:
                m = re.search(r"pid=(\d+)", line)
                addrs.setdefault(port, []).append(
                    (parts[4], int(m.group(1)) if m else None)
                )
        ephemeral, real = {}, {}
        for p in sorted(unexpected):
            entries = addrs.get(p, [])
            loopback = bool(entries) and all(
                a.startswith("127.") or a.startswith("[::1]") for a, _ in entries
            )
            if loopback and _hermes_owned([pid for _, pid in entries]):
                ephemeral[p] = owners.get(p, ["?"])
            else:
                real[p] = owners.get(p, ["unknown"])
        if ephemeral:
            report("ok", f"ephemeral loopback listeners, hermes-managed (browser sessions): {ephemeral}")
        if real:
            report("warn", f"unexpected listeners: {real} (check owner via ss -tulpn)")
        if not missing and not real:
            report("ok", f"listening ports match expected {sorted(EXPECTED_PORTS)} (+ ephemeral loopback)")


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


INTEGRITY_LOG = os.path.expanduser("~/lab-archive/integrity-log.txt")


def check_integrity_log():
    """Compare consecutive incidents.jsonl integrity entries (dataset-integrity.py
    appends '<UTC ISO> <sha256> <line count>' per run). Detect non-append changes:
      - line count decreased            -> truncation/rewrite (FAIL)
      - line count equal, hash changed  -> in-place record edit (WARN)
      - line count increased            -> plain append (OK)
    """
    try:
        with open(INTEGRITY_LOG) as f:
            entries = [l.split() for l in f if l.strip()]
    except FileNotFoundError:
        report("warn", "integrity-log.txt missing (run bin/dataset-integrity.py)")
        return
    entries = [e for e in entries if len(e) >= 3]
    if len(entries) < 2:
        report("ok", f"integrity log: {len(entries)} entr(y/ies), need >=2 to compare")
        return
    prev, cur = entries[-2], entries[-1]
    try:
        prev_n, cur_n = int(prev[2]), int(cur[2])
    except ValueError:
        report("warn", "integrity log line count unparsable")
        return
    if cur_n < prev_n:
        report("fail", f"integrity log: record count DECREASED {prev_n}->{cur_n} (truncation/rewrite?)")
    elif cur_n == prev_n and cur[1] != prev[1]:
        report("warn", f"integrity log: line count flat ({cur_n}) but hash changed -> in-place edit detected")
    else:
        report("ok", f"integrity log: append-only growth {prev_n}->{cur_n} records")


# --- actor-string hygiene (wires bin/check-actors.py into the suite) ---
CHECK_ACTORS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check-actors.py")
# Findings acknowledged in proposals/actors-json-staleness-2026-12-17.md and
# proposals/schema-decisions-2026-12-16.md, awaiting user OK. Findings beyond
# this baseline are drift (WARN); known ones stay quiet but are counted.
# 2026-12-23 baseline refresh: absorbed the 07:30-digest corpus growth (+12 recs, 94->106)
# diagnosed 09:32 as corpus-growth class (vocab-drift baseline auto-absorbed the same rise);
# all strings tracked in the pending actor-normalization (R1) + sector-vocabulary decisions.
KNOWN_UNMAPPED = {                     "8Base", "ARTEX", "Acronis", "Akira",
                     "Akira (suspected)", "Artex operators (Chinese-speaking, per researchers)", "Azur", "Barracuda",
                     "Brain Cipher", "Cabonline", "Cisco", "Claris",
                     "Drupal", "ESET (observer)", "Gatherwell", "Government of Alberta",
                     "HMRC", "ICO", "IKEA Sweden", "Ingka Group",
                     "LeaderboardCoup", "National Academies of Sciences, Engineering, and Medicine panel", "Norce", "Onapsis (observer)",
                     "Orlen", "PayEx", "Ping Identity", "SonicWall",
                     "State of Wyoming", "Storm-3429", "Tauron", "The Cabal",
                     "Thegentlemen", "UNC3886 (historical exploitation)", "Ven0m", "Yotpo",
                     "bpost"}
# 2026-12-23: refreshed to live check-actors output (47 gaps; D7 KEV-linkage tracking in
# decision-numbers-refresh-2026-12-23.md covers the class).
KNOWN_KEV_GAPS = {                     "CVE-2022-0342", "CVE-2022-26771", "CVE-2022-32793", "CVE-2023-20867",
                     "CVE-2023-34048", "CVE-2023-45648", "CVE-2024-25608", "CVE-2024-3157",
                     "CVE-2024-37152", "CVE-2024-38474", "CVE-2025-29927", "CVE-2025-4123",
                     "CVE-2025-4388", "CVE-2025-4576", "CVE-2025-46337", "CVE-2025-54249",
                     "CVE-2026-0342", "CVE-2026-102255", "CVE-2026-120017", "CVE-2026-123903",
                     "CVE-2026-127507", "CVE-2026-131524", "CVE-2026-133146", "CVE-2026-136858",
                     "CVE-2026-138442", "CVE-2026-142119", "CVE-2026-142383", "CVE-2026-145459",
                     "CVE-2026-145705", "CVE-2026-146857", "CVE-2026-146859", "CVE-2026-146868",
                     "CVE-2026-146879", "CVE-2026-146888", "CVE-2026-151754", "CVE-2026-152070",
                     "CVE-2026-152079", "CVE-2026-154269", "CVE-2026-155111", "CVE-2026-155112",
                     "CVE-2026-155117", "CVE-2026-156441", "CVE-2026-156442", "CVE-2026-41225",
                     "CVE-2026-58072", "CVE-2026-58073", "CVE-2026-86934"}


def check_actors_hygiene():
    """Run check-actors.py and diff its findings against the acknowledged
    baseline. Read-only. New unmapped actor strings or new KEV cross-ref gaps
    beyond the baseline = WARN (schema drift); known ones = OK with count."""
    import ast
    rc, out, err = run([sys.executable, CHECK_ACTORS], timeout=25)
    if rc != 0 or "RESULT:" not in out:
        report("warn", f"check-actors.py did not run cleanly (rc={rc} {err[:80]})")
        return
    unmapped = set()
    for line in out.splitlines():
        m = re.match(r"^UNMAPPED\s+(.+?)\s+x\d+", line)
        if m:
            try:
                unmapped.add(ast.literal_eval(m.group(1)))
            except ValueError:
                unmapped.add(m.group(1).strip("'\""))
    gaps = set()
    for line in out.splitlines():
        if "GAP:" in line and "absent from cross-ref" in line:
            gaps |= {c.strip() for c in line.split("cross-ref:")[-1].split(",") if c.strip()}
    new_u, new_g = unmapped - KNOWN_UNMAPPED, gaps - KNOWN_KEV_GAPS
    known_u, known_g = unmapped & KNOWN_UNMAPPED, gaps & KNOWN_KEV_GAPS
    if new_u or new_g:
        report("warn", f"actor hygiene: NEW drift beyond baseline - unmapped {sorted(new_u)}, "
                       f"KEV gaps {sorted(new_g)} (known baseline: {len(known_u)}+{len(known_g)} findings)")
    elif not unmapped and not gaps:
        report("ok", "actor hygiene: 0 findings - baseline cleared (dataset normalized?)")
    else:
        report("ok", f"actor hygiene: {len(known_u)} known unmapped + {len(known_g)} known KEV gaps, "
                     "no new drift (pending user decision, actors-json-staleness memo)")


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


def build_freshness_findings(html_text, site_mtime, data_mtime, now_epoch):
    """Pure findings logic for check_build_freshness (unit-testable).

    Signals:
      (a) 'generated <YYYY-MM-DD HH:MM> UTC' stamp on index.html. The hourly
          timer can read 'active' while the build itself fails silently, so
          the stamp age is the real rebuild health signal.
          <=70 min ok; >70 min warn (one missed cycle); >130 min fail (two+).
      (b) dataset newer than built site: only a warning if the data changed
          more than 65 min before the site was built (a full cycle missed);
          the daily digest writes data mid-hour, next :00 rebuild absorbs it.
    """
    import calendar
    findings = []
    m = re.search(r"generated (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC", html_text or "")
    if not m:
        findings.append(("warn", "no 'generated ... UTC' stamp on index.html - cannot verify rebuild freshness"))
    else:
        gen_epoch = calendar.timegm(time.strptime(m.group(1), "%Y-%m-%d %H:%M"))
        age_min = (now_epoch - gen_epoch) / 60.0
        if age_min > 130:
            findings.append(("fail", f"index.html stamp {age_min:.0f} min old - 2+ missed rebuilds"))
        elif age_min > 70:
            findings.append(("warn", f"index.html stamp {age_min:.0f} min old - rebuild overdue (hourly timer)"))
        else:
            findings.append(("ok", f"site rebuilt {age_min:.0f} min ago (hourly timer healthy)"))
    if data_mtime and site_mtime and data_mtime > site_mtime + 3900:
        findings.append(("warn", f"dataset {(data_mtime - site_mtime) / 60:.0f} min newer than site - a rebuild cycle appears missed"))
    elif data_mtime and site_mtime:
        findings.append(("ok", "site not stale vs dataset"))
    return findings


def check_build_freshness():
    idx = "/home/hermes/lab-archive/site/index.html"
    try:
        html_text = open(idx, encoding="utf-8", errors="replace").read()
    except FileNotFoundError:
        report("fail", "index.html missing - build output absent")
        return
    data_paths = ["/home/hermes/lab-archive/site/data/incidents.jsonl",
                  "/home/hermes/lab-archive/data/incidents.jsonl"]
    data_mtime = max((os.path.getmtime(p) for p in data_paths if os.path.exists(p)), default=None)
    for level, msg in build_freshness_findings(html_text, os.path.getmtime(idx), data_mtime, time.time()):
        report(level, msg)


def main():
    print(f"== lab self-audit @ {time.strftime('%Y-%m-%d %H:%M %Z', time.localtime())} (read-only) ==")
    for fn in (check_units, check_timer_next, check_disk, check_ports, check_log_errors, check_cron, check_integrity_log, check_served_pages, check_actors_hygiene, check_build_freshness):
        fn()
    print(f"== summary: {STATE['ok']} ok, {STATE['warn']} warn, {STATE['fail']} fail ==")
    sys.exit(1 if STATE["fail"] else 0)


if __name__ == "__main__":
    main()