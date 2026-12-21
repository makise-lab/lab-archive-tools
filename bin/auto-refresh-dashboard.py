#!/usr/bin/env python3
"""auto-refresh-dashboard.py — tier-2 item 5: cron-gated dashboard refresh.

Runs after lab-archive-build.timer (hourly :00 rebuilds the archive site).
Rebuilds site/dashboard.html and pushes to the sweden-vuln-map Pages repo
ONLY if the underlying data changed — the what-changed diff panel is the
human-visible gate; this script is its machine equivalent: it compares the
snapshot's incident keys, KEV set and asset set before/after the build
(timestamp-only churn, e.g. "Generated ..." lines, never triggers a push).

Exit codes: 0 = ok (refreshed or unchanged), 1 = build failed, 2 = push failed.
Stdlib only. Intended to run under systemd with
Environment=GIT_ASKPASS=/home/makise/github-staging/gh-askpass.sh
"""
import hashlib
import json
import os
import subprocess
import sys

HOME = os.path.expanduser("~")
DASH = os.path.join(HOME, "lab-archive", "site", "dashboard.html")
ACT = os.path.join(HOME, "lab-archive", "site", "activity.html")
ACR = os.path.join(HOME, "lab-archive", "site", "actors.html")
CHG = os.path.join(HOME, "lab-archive", "site", "changelog.html")
BUILDER = os.path.join(HOME, "lab-archive", "bin", "build-dashboard.py")
SNAP = os.path.join(HOME, "lab-archive", "state", "last-snapshot.json")
REPO = os.path.join(HOME, "github-staging", "sweden-vuln-map")
INDEX = os.path.join(REPO, "index.html")
ACT_OUT = os.path.join(REPO, "activity.html")
ACR_OUT = os.path.join(REPO, "actors.html")
CHG_OUT = os.path.join(REPO, "changelog.html")
# (generated page, Pages-repo target) pairs synced on every gated push
# (changelog pair added 2026-12-21, tier3-changelog-about step 3: rides the
# additions-only gate like the others; lags at most one gated push)
PAGES = [(DASH, INDEX), (ACT, ACT_OUT), (ACR, ACR_OUT), (CHG, CHG_OUT)]
ASKPASS = os.path.join(HOME, "github-staging", "gh-askpass.sh")
GIT_ID = ["-c", "user.name=makise", "-c", "user.email=makise@users.noreply.github.com"]


def sha256(path):
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def snap_data():
    """The diff-panel-relevant slice of the snapshot (timestamp excluded)."""
    try:
        with open(SNAP, encoding="utf-8") as f:
            s = json.load(f)
        return {
            "inc": sorted(x.get("k", "") for x in s.get("incidents", [])),
            "kev": sorted(s.get("kev", [])),
            "assets": sorted(s.get("assets", [])),
        }
    except (OSError, ValueError, AttributeError):
        return None


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def main():
    before = snap_data()
    # Refresh the EPSS cache before building (graceful: a network failure
    # here never fails the build — the builder falls back to the stale
    # cache). enrich-epss.py is TTL-gated, so hourly runs re-fetch ~daily.
    ep = run([sys.executable,
              os.path.join(HOME, "lab-archive", "bin", "enrich-epss.py")])
    if ep.returncode != 0:
        print("epss refresh non-fatal: %s"
              % ((ep.stderr or ep.stdout or "").strip()[-200:]))
    vr = run([sys.executable,
              os.path.join(HOME, "lab-archive", "bin", "enrich-vulnrichment.py")])
    if vr.returncode != 0:
        print("vulnrichment refresh non-fatal: %s"
              % ((vr.stderr or vr.stdout or "").strip()[-200:]))
    r = run([sys.executable, BUILDER])
    if r.returncode != 0:
        print("BUILD FAILED rc=%d\n%s" % (r.returncode, r.stderr[-500:]))
        return 1
    after = snap_data()
    print("build ok: %s" % (r.stdout or "").strip())
    # Watchlist change -> Discord (#lab-recaps). Non-fatal like the
    # enrichers: a notify failure never gates the build or the push.
    wn = run([sys.executable,
              os.path.join(HOME, "lab-archive", "bin",
                           "watchlist-notify.py")])
    if wn.returncode != 0:
        print("watchlist notify non-fatal: %s"
              % ((wn.stderr or wn.stdout or "").strip()[-200:]))
    if before is None:
        print("no prior snapshot — first gated run, deploying")
    else:
        # Addition-only gate, mirroring the what-changed panel: new incidents,
        # newly-registered KEV CVEs or new assets trigger a push; removals and
        # timestamp churn do not.
        added = (sorted(set(after["inc"]) - set(before["inc"]))
                 + sorted(set(after["kev"]) - set(before["kev"]))
                 + sorted(set(after["assets"]) - set(before["assets"])))
        if not added:
            print("no additions since prev build — no push")
            return 0
        print("additions detected (%d): %s" % (len(added), "; ".join(added[:5])))
    changed = []
    for src_path, dst_path in PAGES:
        if sha256(dst_path) != sha256(src_path):
            with open(src_path, "rb") as src, open(dst_path, "wb") as dst:
                dst.write(src.read())
            changed.append(os.path.basename(dst_path))
    if not changed:
        print("pages already current — no push")
        return 0
    print("syncing: %s" % ", ".join(changed))
    env = dict(os.environ, GIT_ASKPASS=ASKPASS)
    c = run(["git", "add"] + changed, cwd=REPO)
    if c.returncode != 0:
        print("git add failed: %s" % c.stderr[-300:])
        return 2
    c = run(["git", "diff", "--cached", "--quiet"], cwd=REPO)
    if c.returncode == 0:
        print("staged identical — no commit")
        return 0
    c = run(["git"] + GIT_ID + ["commit", "-q", "-m",
                                "auto: dashboard refresh (hourly timer)"],
            cwd=REPO, env=env)
    if c.returncode != 0:
        print("commit failed: %s" % c.stderr[-300:])
        return 2
    c = run(["git"] + GIT_ID + ["push", "-q", "origin", "main"],
            cwd=REPO, env=env)
    if c.returncode != 0:
        print("push failed: %s" % c.stderr[-300:])
        return 2
    print("pushed: %s" % run(["git", "log", "--oneline", "-1"],
                             cwd=REPO).stdout.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())