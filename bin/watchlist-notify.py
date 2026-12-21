#!/usr/bin/env python3
"""watchlist-notify.py — tier-3 t3-4: watchlist change -> Discord.

Runs AFTER a dashboard build (wired into auto-refresh-dashboard.py as a
non-fatal gate step). Recomputes each saved watch in state/watchlist.json
against the live threat dataset (exact parity with the dashboard's
watchlist counts), compares with state/watchlist-last.json, and posts one
Discord message per watch that gained new matches. First run seeds
silently — a notification on day one would be noise, not signal.

State: state/watchlist-last.json = {"watches": {name: {"ids": [...],
"updated": iso}}, "version": 1}. State advances only after a successful
post, so a failed notification retries on the next hourly run; a 4xx
Discord rejection (bad payload) advances anyway to avoid an infinite loop.

Discord: bot token from DISCORD_BOT_TOKEN in ~/.hermes/.env (never
echoed), 'Bot ' auth scheme, channel overridable via
WATCH_NOTIFY_CHANNEL (default 1583076996919861268 = #lab-recaps).

Exit codes: 0 = ok (seeded, no change, or posted); 1 = failure worth a
non-fatal warning from the caller. Stdlib only.
"""
import datetime
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.request

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, "lab-archive", "state")
WATCHLIST_PATH = os.path.join(STATE, "watchlist.json")
SNAPSHOT_PATH = os.path.join(STATE, "last-snapshot.json")
NOTIFY_STATE = os.path.join(STATE, "watchlist-last.json")
BUILDER_PATH = os.path.join(HOME, "lab-archive", "bin", "build-dashboard.py")
ENV_PATH = os.path.join(HOME, ".hermes", ".env")
CHANNEL = os.environ.get("WATCH_NOTIFY_CHANNEL", "1583076996919861268")
DASH_URL = "https://makise-lab.github.io/sweden-vuln-map/"
MAX_LINES = 8          # per-watch bullet cap before "+N more"
DISCORD_MSG_CAP = 1900  # leave headroom under the 2000-char limit


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def bot_token():
    """DISCORD_BOT_TOKEN from ~/.hermes/.env; None if absent."""
    try:
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DISCORD_BOT_TOKEN="):
                    return line.split("=", 1)[1].strip().strip("'\"")
    except OSError:
        pass
    return None


def import_builder():
    """Load build-dashboard.py for its watch_matches()/flat_txt() mirror."""
    spec = importlib.util.spec_from_file_location("bd", BUILDER_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def to_rec(x):
    """Snapshot incident -> record shape expected by watch_matches()."""
    return {"date": x.get("date", ""), "title": x.get("title", ""),
            "category": x.get("cat", ""), "summary": "",
            "countries": [], "countries_norm": x.get("cn") or [],
            "cve_ids": x.get("cve") or [],
            "actors": x.get("act") or [],
            "actors_canon": x.get("act") or [], "sector": []}


def compute_matches(w, keyed, kev_set, bd):
    """{incident_key: (date, title)} for one watch.

    `keyed` is a list of (key, record) pairs; record must be in the
    dataset's full shape (watch_matches reads category/countries/summary).
    """
    out = {}
    for k, r in keyed:
        try:
            if bd.watch_matches(w, r, frozenset(kev_set)):
                out[k] = (r.get("date", ""), r.get("title", ""))
        except Exception:                     # a bad record never kills the gate
            continue
    return out


def format_msg(name, new_items):
    """One Discord message for a watch that gained matches."""
    items = sorted(new_items.items())          # by incident key (date-ish)
    lines = ["\U0001F441 **Watchlist — %s** gained %d new match%s:"
             % (name, len(items), "" if len(items) == 1 else "es")]
    for k, (date, title) in items[:MAX_LINES]:
        lines.append("\u2022 %s — %s" % (date or "?", title or k))
    if len(items) > MAX_LINES:
        lines.append("\u2026 +%d more" % (len(items) - MAX_LINES))
    lines.append(DASH_URL)
    msg = "\n".join(lines)
    return msg[:DISCORD_MSG_CAP]


def post_discord(msg):
    """POST to Discord; returns (ok, status_note). Never raises."""
    tok = bot_token()
    if not tok:
        return False, "no DISCORD_BOT_TOKEN in %s" % ENV_PATH
    req = urllib.request.Request(
        "https://discord.com/api/v10/channels/%s/messages" % CHANNEL,
        data=json.dumps({"content": msg}).encode("utf-8"),
        headers={"Authorization": "Bot " + tok,
                 "Content-Type": "application/json",
                 "User-Agent": "MakiseLab-watchlist-notify/1.0"},
        method="POST")
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return True, "posted %s" % resp.status
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            if e.code == 429 and attempt == 1:
                try:
                    wait = float(json.loads(body)
                                 .get("retry_after", 2))
                except ValueError:
                    wait = 2.0
                time.sleep(min(wait + 0.5, 10))
                continue
            return False, "HTTP %d %s" % (e.code, body)
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            return False, "network: %s" % str(e)[:120]
    return False, "rate-limited twice"


def main():
    watch = load_json(WATCHLIST_PATH)
    snap = load_json(SNAPSHOT_PATH)
    if not isinstance(watch, list) or not snap:
        print("watchlist-notify: nothing to do (watchlist or snapshot "
              "unreadable)")
        return 0
    snap_incidents = [x for x in (snap.get("incidents") or [])
                      if isinstance(x, dict)]
    kev_set = snap.get("kev") or []
    bd = import_builder()

    # Full dataset records when available (exact parity with the UI's
    # counts, which include summary text); snapshot records otherwise.
    recs = None
    try:
        recs, _path = bd.load_incidents()
    except (SystemExit, OSError):
        recs = None
    if recs:
        keyed = [("%s|%s" % (r.get("date", ""), r.get("title", "")), r)
                 for r in recs]
    else:
        keyed = [("%s|%s" % (x.get("date", ""), x.get("title", "")),
                  to_rec(x)) for x in snap_incidents]

    current = {}
    for w in watch:
        if isinstance(w, dict) and w.get("name"):
            current[str(w["name"])] = compute_matches(w, keyed,
                                                      kev_set, bd)
    prev_state = load_json(NOTIFY_STATE) or {}
    prev = prev_state.get("watches") or {}
    first_run = not prev_state

    if first_run:
        new_state = {"version": 1,
                     "watches": {n: {"ids": sorted(m), "updated":
                                    datetime.datetime.now(
                                        datetime.timezone.utc)
                                    .isoformat(timespec="seconds")}
                                 for n, m in current.items()}}
        _write_state(new_state)
        print("watchlist-notify: seeded %d watches (first run, no posts)"
              % len(current))
        return 0

    to_post = []
    for name, matches in current.items():
        old_ids = set((prev.get(name) or {}).get("ids") or [])
        new_ids = [k for k in matches if k not in old_ids]
        if new_ids:
            to_post.append((name, {k: matches[k] for k in new_ids}))

    # Post first for changed watches; state advances only for watches whose
    # notification succeeded (or was permanently rejected with 4xx), so a
    # transient failure retries on the next hourly run.
    failed = []
    for name, new_items in to_post:
        msg = format_msg(name, new_items)
        ok, note = post_discord(msg)
        print("watchlist-notify: %s -> %s" % (name, note))
        if not ok:
            # 4xx other than 429 = payload rejected; advance anyway to avoid
            # an infinite loop. Network/5xx/429 = keep prior ids, retry.
            if not ("HTTP 4" in note and "HTTP 429" not in note):
                failed.append(name)

    now = datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds")
    new_state = {"version": 1, "watches": {}}
    for name, matches in current.items():
        if name in failed:
            new_state["watches"][name] = prev.get(
                name, {"ids": sorted(matches), "updated": now})
        else:
            new_state["watches"][name] = {"ids": sorted(matches),
                                          "updated": now}
    _write_state(new_state)
    if not to_post:
        print("watchlist-notify: no watch changes (%d watches)"
              % len(current))
    else:
        print("watchlist-notify: %d watch(es) notified, %d failed"
              % (len(to_post) - len(failed), len(failed)))
    return 1 if failed else 0


def _write_state(state):
    tmp = NOTIFY_STATE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
        os.replace(tmp, NOTIFY_STATE)
    except OSError as e:
        sys.stderr.write("watchlist-notify: state write failed (%s)\n" % e)


if __name__ == "__main__":
    sys.exit(main())