#!/usr/bin/env python3
"""verdict-gap-gate.py - memo-ship-verdict-gap-gate step 2 (2026-12-27).

Prevention-at-source gate for the 'memo-ship-reopens-verdict-gap' coverage-
drift class (memo#18 design rule; 8+ repair instances 12-26/27). Failure
modes closed:
  A ship-lag   : hook pinned in memo at ship tick, verdict entry added a
                 later tick -> gate auto-stubs PENDING verdicts at SHIP time.
  B edit-shift : memo edit shifts line keys (new key w/o verdict, old key
                 orphaned) -> gate is edit-aware: run it after ANY memo edit
                 and new keys are stubbed immediately; orphans are REPORTED
                 with re-key suggestions (retirement stays a curator act -
                 the VERDICTS table is authoritative, append-only precedent).

Shape adjudication (step 2, 2026-12-27):
  P1 writer-contract alone  = the unenforced pattern that failed 26 times.
  P2 ship-time auto-stub   = closes A, misses B.
  P3 edit-aware re-extract = covers A+B; census P3 wording ('any new key
     auto-stubs PENDING') IS the minimal shape. CHOSEN: P2+P3 fused -
     one stdlib tool, run at memo ship AND after memo edits.

Usage:
  verdict-gap-gate.py --check                 # report only; rc 0 clean / 1 drift
  verdict-gap-gate.py --autostub              # stub missing keys, re-verify
  verdict-gap-gate.py --autostub --memo FILE  # scope to one memo file
  overrides for battery/testing:
    --proposals-dir DIR   (default ~/lab-archive/proposals)
    --verdicts-file FILE  (default bin/hook-verdicts.py)

Stdlib only. Writes the verdicts file atomically (tmp + os.replace).
Never deletes entries (append-only convention); never touches inventory.
"""
import argparse
import datetime
import importlib.util
import os
import re
import sys

LAB = os.path.expanduser("~/lab-archive")
DEFAULT_PROPOSALS = os.path.join(LAB, "proposals")
DEFAULT_VERDICTS = os.path.join(LAB, "bin", "hook-verdicts.py")
HOOK_INVENTORY_PY = os.path.join(LAB, "bin", "hook-inventory.py")

# verdict keys in the curated table: one per line, e.g.  "file.md:42": dict(
_VER_KEY_RE = re.compile(r'^\s*"([^"]+):(\d+)"\s*:\s*dict\(', re.M)


def _load_extractor(proposals_dir):
    """Import hook-inventory.py as a module and point it at proposals_dir."""
    spec = importlib.util.spec_from_file_location("hi", HOOK_INVENTORY_PY)
    hi = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hi)
    hi.PROPOSALS = proposals_dir
    return hi


def inventory_items(proposals_dir):
    hi = _load_extractor(proposals_dir)
    return hi.extract()


def verdict_keys(verdicts_file):
    """Parse VERDICTS-table keys from the curated file text (no import side
    effects; works on copies). Returns dict key -> (file, line)."""
    out = {}
    with open(verdicts_file, encoding="utf-8") as f:
        for m in _VER_KEY_RE.finditer(f.read()):
            out["%s:%s" % (m.group(1), m.group(2))] = (m.group(1), int(m.group(2)))
    return out


def _find_insert_point(lines):
    """Index of the line with the VERDICTS dict's closing '}' - the last
    bare-'}' line at column 0 before STATUS_ORDER (or EOF)."""
    idx = None
    for i, ln in enumerate(lines):
        if ln.startswith("STATUS_ORDER"):
            break
        if ln.rstrip() == "}":
            idx = i
    if idx is None:
        raise SystemExit("verdict-gap-gate: cannot find VERDICTS closing '}' in %s" % VERDICTS_FILE)
    return idx


def _stub_entry(item, ts):
    key = "%s:%s" % (item["file"], item["line"])
    # Collapse ALL whitespace: inventory text may be multi-line (memo paragraph
    # wrapping); a raw newline inside the double-quoted condition literal is a
    # SyntaxError. First live firing 2026-12-27 09:1x CET hit exactly this.
    text = " ".join(item.get("text", "").split()).replace('"', "'")[:300]
    fp_hint = ""
    if item.get("class") == "inline" and not re.search(r"\bIF\b|\bif\b", text):
        fp_hint = " CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?)."
    return (
        '    # --- AUTO-STUB (verdict-gap-gate %s) ---\n'
        '    "%s": dict(\n'
        '        status="PENDING", live=True,\n'
        '        condition="AUTO-STUB at memo ship/edit: %s%s Curate the real '\
        'falsification condition at next adjudication.",\n'
        '        note="Auto-stubbed by bin/verdict-gap-gate.py at %s '\
        '(mode-A ship-lag / mode-B edit-shift closure). Seed text from '\
        'inventory item %s."\n'
        '    ),\n'
    ) % (ts, key, text, fp_hint, ts, key)


def main():
    global VERDICTS_FILE
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="report only")
    ap.add_argument("--autostub", action="store_true", help="stub missing keys")
    ap.add_argument("--memo", help="scope to one memo filename")
    ap.add_argument("--proposals-dir", default=DEFAULT_PROPOSALS)
    ap.add_argument("--verdicts-file", default=DEFAULT_VERDICTS)
    a = ap.parse_args()
    if not (a.check or a.autostub):
        ap.error("pass --check or --autostub")
    VERDICTS_FILE = a.verdicts_file

    items = inventory_items(a.proposals_dir)
    if a.memo:
        items = [it for it in items if it["file"] == a.memo]
    vkeys = verdict_keys(VERDICTS_FILE)
    inv_keys = {"%s:%s" % (it["file"], it["line"]): it for it in items}

    missing = sorted(set(inv_keys) - set(vkeys))
    orphans = sorted(set(vkeys) - set(inv_keys))

    # orphan re-key suggestions: same-file missing key with smallest |dline|
    sugg = {}
    for ok in orphans:
        of, ol = vkeys[ok]
        best = None
        for mk in missing:
            mf, ml = vkeys.get(mk, (None, None))
            if mf is None:
                mf, ml = (mk.rsplit(":", 1)[0], int(mk.rsplit(":", 1)[1]))
            if mf == of:
                d = abs(ml - ol)
                if best is None or d < best[0]:
                    best = (d, mk)
        if best:
            sugg[ok] = best[1]

    print("verdict-gap-gate: %d inventory items, %d verdicts, %d missing, %d orphan"
          % (len(inv_keys), len(vkeys), len(missing), len(orphans)))
    for k in missing:
        print("  MISSING  %s" % k)
    for k in orphans:
        s = sugg.get(k)
        print("  ORPHAN   %s%s" % (k, ("  (re-key candidate: %s)" % s) if s else ""))

    # R1 write-time ledger emission (project r1-ledger-wiring, 2026-12-27):
    # one row per run with the MISSING/ORPHAN counts, same schema as
    # build-archive.py::_alarm_ledger; src=verdict-gap-gate.py marks the row
    # as write-time (R1) vs build-time (R3). cls=FAIL iff gaps found.
    # Non-fatal: a ledger failure must never change this gate's rc.
    try:
        import json as _jrg
        import datetime as _drg
        _now = _drg.datetime.now(_drg.timezone.utc)
        _row = {'ts': _now.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'build': _now.strftime('%Y-%m-%d %H:%M UTC'),
                'gate': 'verdict-gap-gate',
                'cls': 'FAIL' if (missing or orphans) else 'OK',
                'msg': ('verdict-gap-gate: %d inventory items, %d verdicts, '
                        '%d missing, %d orphan' % (len(inv_keys), len(vkeys),
                                                   len(missing), len(orphans)))[:300],
                'src': 'verdict-gap-gate.py'}
        with open(os.path.expanduser('~/lab-archive/state/alarm-ledger.jsonl'),
                  'a', encoding='utf-8') as _fj:
            _fj.write(_jrg.dumps(_row, sort_keys=True) + '\n')
    except Exception:
        pass

    if not a.autostub:
        return 0 if not missing and not orphans else 1

    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if missing:
        with open(VERDICTS_FILE, encoding="utf-8") as f:
            lines = f.read().split("\n")
        ins = _find_insert_point(lines)
        block = "".join(_stub_entry(inv_keys[k], ts) for k in missing)
        lines[ins:ins] = block.split("\n")[:-1] if block.endswith("\n") else [block]
        tmp = VERDICTS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        # self-check BEFORE committing: the verdicts file must stay compilable
        # (2026-12-27 first-live-firing repair: multi-line stub text produced a
        # SyntaxError that the step-2 single-line battery could not see).
        try:
            with open(tmp, encoding="utf-8") as f:
                compile(f.read(), VERDICTS_FILE, "exec")
        except SyntaxError as e:
            print("SELF-CHECK FAIL: stubbed file does not compile: %s" % e)
            print("  rolling back; collapse the offending inventory text and re-run")
            return 2
        os.replace(tmp, VERDICTS_FILE)
        print("autostub: pinned %d PENDING stub(s) into %s" % (len(missing), VERDICTS_FILE))
        # re-verify
        vkeys2 = verdict_keys(VERDICTS_FILE)
        still = sorted(set(inv_keys) - set(vkeys2))
        if still:
            print("RE-VERIFY FAIL: %s" % still)
            return 1
        print("re-verify: all %d scoped inventory keys now have verdicts" % len(inv_keys))
    return 0


if __name__ == "__main__":
    sys.exit(main())