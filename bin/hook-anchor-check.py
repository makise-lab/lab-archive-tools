#!/usr/bin/env python3
"""hook-anchor-check.py - mechanically verify pinned hook line-anchors.

Failure class (menu-e, seeded 2026-12-30 09:0x CET): hooks are pinned with
line anchors in hook-verdicts notes ("anchors re-verified at :79/:85",
"the real hooks are H17-1/2/3 at :55/:59/:64") and re-verified BY HAND at
every memo closeout. The class fired once: an H54-2 stale anchor needed
manual correction (notebook 2026-12-30 06:1x). Memo edits shift lines;
pinned anchors silently go stale. This tool converts the manual re-verify
into a check.

Design history (live dogfood, 2026-12-30 09:0x-09:2x):
  v1 paired free-text hook lists with anchor lists positionally -> mispair
     false positives (H52-1<->:79 when the true pair was H54-1<->:79).
  v2 checked each entry's own key line -> block-key/AUTO-STUB/superseded
     classes false-positive (11/11 first live run).
  v3 checked explicit ":NN" pins note-wide -> timestamp colons ('14:1x',
     'T12:31:06Z') polluted extraction (v3.1 fixed); then clause-level
     artifacts remained: shorthand 'H17-1/2/3' expanded to H17-1 only,
     cross-file refs ('hardening:56', 'memo-staleness:89') read as own-file
     pins, historical refs ('split from the :29 heading', 'the former :74')
     demanded live hook tokens, and one note omitting H54-2 failed its own
     :85 anchor.
  v3.2/v3.3 (this): clause-scoped two-tier extraction. TIER-1 (drift-
     capable): clauses that NAME hook IDs (shorthand 'H17-1/2/3'
     expanded) - every pin in the clause must carry one of those IDs in
     the entry's memo or a clause-named cross-file target. TIER-2
     (informational): structural/reference clauses ('split out of
     heading-only :27', 'seed text from inventory item', restatements)
     get a weak any-H-token sanity count, never fail. Timestamp-colon
     pollution fixed in v3.1 (non-digit lookbehind, no trailing word
     char). 'name:NN' and 'name.md:NN' cross-file refs resolve against
     matching proposal basenames.

  Classes: PIN-OK / PIN-DRIFT (rc 1) / HISTORICAL+WEAK-OK (info) /
  UNPARSED (info) / KEY-LOST (condition-borne hook ID absent from whole
  memo; rc 1).

Exit 0 = OK, 1 = drift, 2 = input error. Stdlib only, read-only.
"""
import glob
import json
import os
import re
import sys

LAB = os.path.expanduser("~/lab-archive")
VERDICTS_JSON = os.path.join(LAB, "state", "hook-verdicts.json")
PROPOSALS = os.path.join(LAB, "proposals")

_H_ID = re.compile(r"\bH\d+-\d+[A-Z]?\b")
_H_SHORT = re.compile(r"\bH(\d+)-(\d+)((?:/\d+)+)")
_PIN = re.compile(r"(?:(?<![\d:])):(\d{1,3}(?:\s*/\s*:?\d{1,3})*)(?![\w])")
_PIN_WORDS = re.compile(r"\blines?\s+(\d{1,3}(?:\s*/\s*:?\d{1,3})*)", re.I)
# cross-file refs: 'hardening:56', 'synthesis-series-layer-map-2026-12-26.md:49'
_XFILE = re.compile(r"\b([a-z][a-z0-9.-]{3,}):(\d{1,3})\b")
_STRUCTURAL = re.compile(r"\b(former|split (?:from|out)|originally pinned|was at|"
                         r"replaced by|seed text|restat\w*|same family|"
                         r"refinement fragment|addendum line|heading-only)\b", re.I)
_CLAUSE_SPLIT = re.compile(r"[.;]\s|\n")
_FILECACHE = {}


def _expand_shorthand(text):
    """'H17-1/2/3' -> H17-1 H17-2 H17-3 (lab pinning shorthand)."""
    out = set(_H_ID.findall(text))
    for m in _H_SHORT.finditer(text):
        base, first = m.group(1), int(m.group(2))
        for n in re.findall(r"/(\d+)", m.group(3)):
            out.add("H%s-%s" % (base, n))
        out.add("H%s-%d" % (base, first))
    return sorted(out)


def _all_lines():
    if not _FILECACHE:
        for p in sorted(glob.glob(os.path.join(PROPOSALS, "*.md"))):
            try:
                _FILECACHE[p] = open(p).read().splitlines()
            except OSError:
                pass
    return _FILECACHE


def _token_at(path, lineno, token):
    lines = _FILECACHE.get(path)
    if lines is None:
        return False
    for ln in (lineno - 1, lineno, lineno + 1):
        if 0 <= ln < len(lines) and token in lines[ln]:
            return True
    return False


def _any_hook_at(path, lineno):
    lines = _FILECACHE.get(path)
    if lines is None:
        return False
    for ln in (lineno - 1, lineno, lineno + 1):
        if 0 <= ln < len(lines) and _H_ID.search(lines[ln]):
            return True
    return False


def _pins_in(clause):
    out = []
    for rx in (_PIN, _PIN_WORDS):
        for m in rx.finditer(clause):
            for n in re.findall(r"\d{1,3}", m.group(1)):
                v = int(n)
                if 1 <= v <= 2000 and v not in out:
                    out.append(v)
    return out


def main():
    if not os.path.exists(VERDICTS_JSON):
        print("INPUT ERROR: %s missing (run hook-verdicts.py first)" % VERDICTS_JSON)
        return 2
    try:
        d = json.load(open(VERDICTS_JSON))
    except (json.JSONDecodeError, OSError) as e:
        print("INPUT ERROR: %s" % e)
        return 2
    results = d.get("results", [])
    _all_lines()
    own_cache = {}
    pin_ok = pin_drift = hist = weak_ok = unparsed = key_lost = 0
    rows = []
    for r in results:
        f, ln, note = r.get("file"), r.get("line"), r.get("note") or ""
        if not f:
            continue
        fpath = os.path.join(PROPOSALS, f)
        if fpath not in own_cache:
            own_cache[fpath] = fpath if fpath in _FILECACHE else None
        # KEY-LOST: condition-borne hook IDs absent from the whole memo
        cond_hids = list(dict.fromkeys(_H_ID.findall(r.get("condition") or "")))
        if cond_hids and own_cache[fpath]:
            lines = _FILECACHE[own_cache[fpath]]
            absent = [h for h in cond_hids if not any(h in l for l in lines)]
            if absent and r.get("status") in ("PENDING", None):
                key_lost += 1
                rows.append(("KEY-LOST", f, ln, absent, note[:70]))
        # clause-scoped pin verification (two tiers)
        for clause in _CLAUSE_SPLIT.split(note):
            if not clause.strip():
                continue
            pins = _pins_in(clause)
            if not pins:
                continue
            hids = _expand_shorthand(clause)
            structural = bool(_STRUCTURAL.search(clause) or _STRUCTURAL.search(note))
            xrefs = {m.group(1): int(m.group(2)) for m in _XFILE.finditer(clause)}
            own_pins = [p for p in pins if not any(v == p for v in xrefs.values())]
            if hids:
                # TIER-1 (drift-capable): clause names hooks -> each pin
                # must carry one of them, in own file or a clause-named file
                for p in own_pins:
                    ok = any(_token_at(own_cache[fpath], p, h) for h in hids)
                    if not ok:
                        cands = [q for q in _FILECACHE
                                 if any(x.rstrip(".md") in os.path.basename(q)
                                        for x in xrefs)]
                        ok = any(_token_at(q, p, h) for q in cands for h in hids)
                    if ok:
                        pin_ok += 1
                    else:
                        pin_drift += 1
                        rows.append(("PIN-DRIFT", f, ln, [p], clause.strip()[:70]))
            else:
                # TIER-2 (informational): structural/reference clause, no
                # hook ID named -> weak any-H-token sanity, never fails
                for p in own_pins:
                    if _any_hook_at(own_cache[fpath], p):
                        weak_ok += 1
                    else:
                        hist += 1
            for name, v in xrefs.items():
                cands = [q for q in _FILECACHE
                         if name.rstrip(".md") in os.path.basename(q)
                         or name in os.path.basename(q)]
                if not cands:
                    hist += 1  # unresolvable target name: info only
                elif any(_token_at(q, v, h) for q in cands
                         for h in (_expand_shorthand(note) or ["H"])):
                    pin_ok += 1
                elif hids and any(_any_hook_at(q, v) for q in cands):
                    weak_ok += 1
                else:
                    hist += 1
    print("hook-anchor-check v3.3: entries=%d pin-ok=%d pin-drift=%d key-lost=%d "
          "historical/info=%d weak-ok=%d"
          % (len(results), pin_ok, pin_drift, key_lost, hist, weak_ok))
    for cls, f, ln, what, snippet in rows:
        print("  %s %s:%s %s (clause: %s...)" % (cls, f, ln, what, snippet))
    if pin_drift or key_lost:
        print("VERDICT: DRIFT - %d pin(s), %d key-label(s) unresolved"
              % (pin_drift, key_lost))
        return 1
    print("VERDICT: OK - all named-hook pins resolve (+/-1 slack)")
    return 0


if __name__ == "__main__":
    sys.exit(main())