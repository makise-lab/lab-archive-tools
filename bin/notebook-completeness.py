#!/usr/bin/env python3
"""notebook-completeness.py - cross-check state.json 'recent' tick entries
against lab-notebook.md lines to catch MISSING or LATE records.

Failure mode this guards (2026-12-30 03:18 LATE-RECORD event): a tick shipped
work and updated state.json but no notebook line was written that day; the
line only appeared ~20h later. Detection semantics:

  - DATED entries (dict {'ts': 'YYYY-MM-DD HH:MM', 'summary': ...}) in the
    last LOOKBACK_DAYS days must have a same-date notebook line whose text
    overlaps by distinctive tokens (hyphenated project tags count double).
    Match on the same date            -> OK
    No same-date match, but a later line (<= LATE_WINDOW_H hours) quotes the
    entry's distinctive tag           -> LATE-RECORDED (informational)
    Neither                           -> MISSING (alarm, rc 1)
  - UNDATED string entries ('HH:MM CET ...') are matched by time-window +
    token overlap against any notebook line in the lookback window;
    unmatched ones are reported but do NOT alarm in v1 (date ambiguity).

Exit codes: 0 clean | 1 missing/drift alarm | 2 input error.
Read-only. Stdlib only.
"""
import json, os, re, sys, datetime

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, ".hermes/cache/autonomy/state.json")
NOTEBOOK = os.path.join(HOME, "lab-notebook.md")
LOOKBACK_DAYS = 3
LATE_WINDOW_H = 30          # a record written up to 30h late counts as LATE
TAG_RE = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+")   # hyphenated tags
WORD_RE = re.compile(r"[a-z0-9]{4,}")
STOP = {"this", "that", "with", "from", "then", "than", "next", "step",
        "closed", "shipped", "seeded", "rationale", "notebook", "record"}

NB_LINE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) CET \| ([^|]+) \| (.*)$")


def tokens(text):
    tags = {t.lower() for t in TAG_RE.findall(text)}
    words = {w for w in WORD_RE.findall(text.lower()) if w not in STOP}
    return tags, words


def score(a_tags, a_words, b_tags, b_words):
    """Distinctive-token overlap; hyphenated tags weighted double."""
    s = 2.0 * len(a_tags & b_tags) + 1.0 * len(a_words & b_words)
    return s


def main():
    lookback = "--lookback-days"
    days = LOOKBACK_DAYS
    if lookback in sys.argv:
        days = int(sys.argv[sys.argv.index(lookback) + 1])

    try:
        st = json.load(open(STATE))
    except Exception as e:
        print(f"[notebook-completeness] INPUT ERROR: state.json: {e}")
        return 2
    try:
        nb_lines = []
        for ln in open(NOTEBOOK, encoding="utf-8", errors="replace"):
            m = NB_LINE.match(ln.rstrip("\n"))
            if m:
                d, t, cat, text = m.groups()
                nb_lines.append((d, t, cat.strip(), text))
    except Exception as e:
        print(f"[notebook-completeness] INPUT ERROR: notebook: {e}")
        return 2

    cutoff = (datetime.date.today()
              - datetime.timedelta(days=days)).isoformat()

    dated, undated = [], []
    for ent in st.get("recent", []):
        if isinstance(ent, dict):
            ts = str(ent.get("ts", ""))
            m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})", ts)
            if m and m.group(1) >= cutoff:
                dated.append((m.group(1), m.group(2), str(ent.get("summary", ""))))
        elif isinstance(ent, str):
            m = re.match(r"(\d{2}:\d{2}) CET", ent)
            if m:
                undated.append((m.group(1), ent))

    # index notebook lines by date
    by_date = {}
    for d, t, cat, text in nb_lines:
        by_date.setdefault(d, []).append((t, cat, text))
    all_dates = sorted(by_date)

    results = []   # (status, entry, detail)
    for d, t, summary in dated:
        atags, awords = tokens(summary)
        # same-date match?
        best = (0.0, None)
        for nt, cat, text in by_date.get(d, []):
            btags, bwords = tokens(text)
            s = score(atags, awords, btags, bwords)
            if s > best[0]:
                best = (s, (nt, cat, text))
        if best[0] >= 3.0 and best[1]:
            results.append(("OK", (d, t, summary),
                            f"matched {best[1][0]} ({best[1][1]}) score={best[0]:.0f}"))
            continue
        # late-recorded? later lines quoting the distinctive tag
        late = None
        for d2 in all_dates:
            if d2 <= d:
                continue
            hours = (datetime.date.fromisoformat(d2)
                     - datetime.date.fromisoformat(d)).days * 24
            if hours > LATE_WINDOW_H:
                break
            for nt, cat, text in by_date[d2]:
                btags, bwords = tokens(text)
                if atags & btags:
                    late = (d2, nt, sorted(atags & btags))
                    break
            if late:
                break
        if late:
            results.append(("LATE", (d, t, summary),
                            f"recorded later on {late[0]} {late[1]} "
                            f"via tags {late[2]}"))
        else:
            results.append(("MISSING", (d, t, summary),
                            f"no same-date line (best score {best[0]:.0f}) "
                            f"and no late quote within {LATE_WINDOW_H}h"))

    # undated strings: time+token match within window (informational)
    undated_unmatched = 0
    for t, ent in undated:
        atags, awords = tokens(ent)
        found = False
        for d2 in all_dates:
            if d2 < cutoff:
                continue
            for nt, cat, text in by_date[d2]:
                btags, bwords = tokens(text)
                if score(atags, awords, btags, bwords) >= 3.0:
                    found = True
                    break
            if found:
                break
        if not found:
            undated_unmatched += 1
            results.append(("UNDATED-UNMATCHED", (None, t, ent[:80]),
                            "no token match in window (informational, v1)"))

    n_ok = sum(1 for r in results if r[0] == "OK")
    n_late = sum(1 for r in results if r[0] == "LATE")
    n_miss = sum(1 for r in results if r[0] == "MISSING")
    n_un = sum(1 for r in results if r[0] == "UNDATED-UNMATCHED")

    print(f"[notebook-completeness] lookback {days}d | "
          f"dated entries {len(dated)}: OK {n_ok} LATE {n_late} MISSING {n_miss} | "
          f"undated unmatched {n_un} (informational)")
    for status, ent, detail in results:
        if status == "OK":
            continue
        d, t, summary = ent
        print(f"  {status}: {d or '?'} {t or ''} | {summary[:90]} | {detail}")
    return 1 if n_miss else 0


if __name__ == "__main__":
    sys.exit(main())