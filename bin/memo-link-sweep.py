#!/usr/bin/env python3
"""memo-link-sweep.py — link-rot audit over proposals/*.md + lab-notebook.md.

Backlog #37 (2026-12-26, menu-e/f, one-tick). check-source-links.py covers
incidents.jsonl 'sources'; this covers the MEMO/NOTEBOOK citation surface:
  - http(s) URLs in proposals/*.md and the notebook
  - bare schemeless domain tokens (e.g. 'msb.se/fo2025/00713') normalised to
    https://host/path — the known msb.se->mcf.se migration case is schemeless

Classification follows the 2026-12-17/12-21 conventions encoded in
check-source-links.py:
  OK            2xx/3xx
  BLOCKED       401/403/405/429 both UAs (paywall/bot wall, NOT death)
  MOVED-CAND   404/410 but parent path alive (candidate, needs cross-check)
  DEAD-CAND    404/410 both probes incl. parent (candidate, not bare DEAD)
  DEAD          connection/SSL/timeout after BOTH uas
  INTERNAL      127.0.0.1 / localhost / *.limebox.se / lab-archive hosts
Wayback cross-check is NOT done here (kept cheap); candidates are reported
for manual/second-vantage verification before any data edit.

Read-only over memos; writes state/memo-link-sweep.json atomically.
Usage: memo-link-sweep.py [--limit N] [--json-only]
"""
import json, os, re, sys, socket, ssl, datetime, urllib.request, urllib.error

LAB = os.path.expanduser("~/lab-archive")
PROPOSALS = os.path.join(LAB, "proposals")
NOTEBOOK = "/home/hermes/lab-notebook.md"
OUT = os.path.join(LAB, "state", "memo-link-sweep.json")

UA_LAB = "MakiseLab/1.0 (lab bot; link audit)"
UA_BR = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
TIMEOUT = 12

URL_RE = re.compile(r'https?://[^\s\)\]"<>`,]+')
BARE_RE = re.compile(r'\b([a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)+)(/[A-Za-z0-9_./#?%-]*)?')
BARE_TLD = re.compile(r'\.(se|gov|org|com|io|eu|info|net|dk|no|fi)$')
SKIP_HOST = ("127.0.0.1", "localhost", "limebox.se", "web.archive.org")


def strip_punct(u):
    return u.rstrip('.,;:')


def collect():
    found = {}  # url -> set of source files
    def add(u, src):
        u = strip_punct(u)
        found.setdefault(u, set()).add(src)
    for fn in sorted(os.listdir(PROPOSALS)):
        if not fn.endswith(".md"):
            continue
        txt = open(os.path.join(PROPOSALS, fn)).read()
        for m in URL_RE.finditer(txt):
            add(m.group(0), "proposals/" + fn)
        for m in BARE_RE.finditer(txt):
            host, path = m.group(1), (m.group(2) or "")
            if BARE_TLD.search(host) and not host.startswith(("www.",)):
                add("https://" + host + path.rstrip('.'), "proposals/" + fn)
    if os.path.exists(NOTEBOOK):
        txt = open(NOTEBOOK).read()
        for m in URL_RE.finditer(txt):
            add(m.group(0), "notebook")
    # de-dup: drop urls whose host is a subsumed bare variant of a full url
    return found


def classify(url):
    host = re.sub(r'^https?://', '', url).split('/')[0]
    if host in SKIP_HOST or host.endswith(".limebox.se"):
        return "INTERNAL", None
    def probe(u, ua):
        req = urllib.request.Request(u, headers={"User-Agent": ua}, method="GET")
        ctx = ssl.create_default_context()
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
                return r.status, None
        except urllib.error.HTTPError as e:
            return e.code, None
        except Exception as e:
            return None, type(e).__name__
    st, err = probe(url, UA_LAB)
    if st is None:
        st2, err2 = probe(url, UA_BR)
        if st2 is None:
            return "DEAD", err or err2
        st = st2
    if st in (401, 403, 405, 429):
        st2, _ = probe(url, UA_BR)
        if st2 is not None and 200 <= st2 < 400:
            return "OK-UA", st
        return "BLOCKED", st
    if st in (404, 410):
        parent = "https://" + "/".join(re.sub(r'^https?://', '', url).split('/')[:1] + [""])
        stp, errp = probe(parent.rstrip('/') + "/", UA_BR)
        if stp is not None and 200 <= stp < 400:
            return "MOVED-CAND", st
        return "DEAD-CAND", st
    if 200 <= st < 400:
        return "OK", st
    return "WEIRD", st


STALE_DAYS = 14  # H-sweep-staleness hook (memo-link-sweep-2026-12-26.md)


def summary_mode():
    """Read-only freshness line for the hourly build (ledger-census pattern,
    wired 2026-12-26 ~10:4x CET tick, project memo-link-sweep-build-wiring).
    Prints one line from the persisted state; NEVER re-probes (a full sweep
    is ~180 network probes, too slow for an hourly build). WARNs when the
    state is older than STALE_DAYS - that is the H-sweep-staleness hook
    firing inside the instrument itself."""
    if not os.path.exists(OUT):
        print("memo-link-sweep: WARN no state file - run a full sweep")
        return 1
    try:
        doc = json.load(open(OUT))
    except Exception as e:
        print("memo-link-sweep: WARN unreadable state (%s)" % e)
        return 1
    gen = doc.get("generated", "?")
    try:
        ts = datetime.datetime.strptime(gen, "%Y-%m-%dT%H:%M:%SZ")
        age_d = (datetime.datetime.utcnow() - ts).total_seconds() / 86400.0
    except Exception:
        age_d = -1
    s = doc.get("summary", {})
    line = ("memo-link-sweep: generated=%s age=%.1fd n=%d %s"
            % (gen, age_d, doc.get("n_urls", 0),
               " ".join("%s=%d" % (k, v) for k, v in sorted(s.items()))))
    if age_d > STALE_DAYS:
        line += " | WARN STALE (> %dd) - H-sweep-staleness FIRED" % STALE_DAYS
    print(line)
    return 1 if age_d > STALE_DAYS else 0


def main():
    args = sys.argv[1:]
    if "--summary" in args:
        sys.exit(summary_mode())
    limit = None
    if "--limit" in args:
        limit = int(args[args.index("--limit") + 1])
    found = collect()
    urls = sorted(found)
    if limit:
        urls = urls[:limit]
    results = []
    for u in urls:
        cls, code = classify(u)
        results.append({"url": u, "class": cls, "code": code,
                        "sources": sorted(found[u])})
        print(f"{cls:12s} {code if code else '-':>4}  {u[:90]}")
    summary = {}
    for r in results:
        summary[r["class"]] = summary.get(r["class"], 0) + 1
    doc = {"generated": datetime.datetime.now(datetime.timezone.utc)
           .strftime("%Y-%m-%dT%H:%M:%SZ"),
           "n_urls": len(results), "summary": summary, "results": results}
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(doc, f, indent=1)
    os.replace(tmp, OUT)
    print("SUMMARY:", json.dumps(summary), f"-> {OUT}")


if __name__ == "__main__":
    main()