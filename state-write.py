#!/usr/bin/env python3
"""state-write.py — WRITE-time contract guard for the autonomy state file.

Origin: state-surface-contract-repair memo 2026-12-24 12:17. Three gate
defects in one week (04:47 truncated read -> state-lint; 10:47 mislabeled
projects -> projects-staleness; 12:17 mixed-shape backlog -> backlog-audit)
all shared one pattern: state.json is written by ~60 ad-hoc tick recipes
with no shape enforcement at WRITE time; the read-side gates (state-lint,
backlog-audit, projects-staleness) catch drift one tick late. This tool is
the writer layer: ticks update state.json THROUGH it, and the full document
is validated against the contract before the atomic replace lands.

Contract (same rules state-lint enforces on read, enforced here on write):
  - last_tick          str | null
  - recent             list[str], max 20 (oldest dropped with a notice)
  - open_threads       list[dict] with str 'topic' + str 'question'
  - active_projects    list[dict] with str 'name' + 'goal' + 'next_step'
  - idea_backlog       list of str, or dict with 'id' + 'idea' (backlog-audit
                       _to_text normalization contract)

Subcommands:
  validate [PATH]              validate an existing file (rc 0 / 3), default live state
  set-last-tick ISO            set last_tick
  push-recent LINE             append one line to recent (cap enforced)
  update-project NAME JSON     merge JSON fields into the named active project
  add-project NAME JSON        append a new active project (name/goal/next_step required)
  add-thread TOPIC QUESTION    append an open_thread dict
  add-backlog ENTRY            append a backlog entry (str or '{"id":...,"idea":...}')
  fix-recent-shape             repair non-str entries in recent by faithful
                               serialization (dict values joined ' | ', prefixed
                               '[shape-repair <ts> idx <i>]'; no information
                               loss). Origin: 2026-12-25 08:18 tick wrote a dict
                               into recent via a raw write that bypassed this
                               tool (adoption-bypass class); state-lint caught
                               it one tick late, as designed. This subcommand
                               makes the repair a first-class, reproducible
                               write through the contract instead of a scratch
                               recipe.

Every mutating subcommand: load -> apply -> validate -> atomic write
(state.json.tmp + os.replace) -> read-back parse check. A rejected write
leaves the file untouched (rc 2).

Exit: 0 = ok, 2 = contract violation (write refused), 3 = validation findings.
Usage: state-write.py <subcommand> [args] [--state PATH]
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo('Europe/Stockholm')
except Exception:  # documented December fallback pattern
    from datetime import timezone, timedelta
    _TZ = timezone(timedelta(hours=1))


def _now_iso_stockholm():
    return datetime.now(_TZ).isoformat(timespec='seconds')

HOME = Path.home()
STATE = HOME / '.hermes' / 'cache' / 'autonomy' / 'state.json'
MAX_RECENT = 20

REQUIRED_KEYS = ('last_tick', 'recent', 'open_threads', 'active_projects',
                 'idea_backlog')


def _is_str_list(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def _is_valid_recent_list(x):
    """recent shape gate, 2026-12-30 convention (notebook-record-completeness
    decision): list of str (legacy/informational) OR dated dict
    {'ts': 'YYYY-MM-DD HH:MM', 'summary': str} (date-matchable)."""
    if not isinstance(x, list):
        return False
    for i in x:
        if isinstance(i, str):
            continue
        if (isinstance(i, dict) and isinstance(i.get('ts'), str)
                and isinstance(i.get('summary'), str)):
            continue
        return False
    return True


def validate_state(doc):
    """Return list of contract findings for a parsed state document."""
    f = []
    if not isinstance(doc, dict):
        return ['TOP-LEVEL not a dict (%s)' % type(doc).__name__]
    for k in REQUIRED_KEYS:
        if k not in doc:
            f.append('MISSING-KEY %s' % k)
    lt = doc.get('last_tick')
    if 'last_tick' in doc and not (lt is None or isinstance(lt, str)):
        f.append('last_tick not str|null (%s)' % type(lt).__name__)
    rec = doc.get('recent')
    if 'recent' in doc:
        if not _is_valid_recent_list(rec):
            f.append('recent not list[str|dated-dict]')
        elif len(rec) > MAX_RECENT:
            f.append('recent over cap %d > %d' % (len(rec), MAX_RECENT))
    th = doc.get('open_threads')
    if 'open_threads' in doc:
        if not isinstance(th, list):
            f.append('open_threads not list')
        else:
            for i, t in enumerate(th):
                if not isinstance(t, dict):
                    f.append('open_threads[%d] not dict (%s)' % (i, type(t).__name__))
                else:
                    for key in ('topic', 'question'):
                        if not isinstance(t.get(key), str):
                            f.append('open_threads[%d] missing str %s' % (i, key))
    ap = doc.get('active_projects')
    if 'active_projects' in doc:
        if not isinstance(ap, list):
            f.append('active_projects not list')
        else:
            for i, p in enumerate(ap):
                if not isinstance(p, dict):
                    f.append('active_projects[%d] not dict (%s)' % (i, type(p).__name__))
                else:
                    for key in ('name', 'goal', 'next_step'):
                        if not isinstance(p.get(key), str):
                            f.append('active_projects[%d] missing str %s' % (i, key))
    ib = doc.get('idea_backlog')
    if 'idea_backlog' in doc:
        if not isinstance(ib, list):
            f.append('idea_backlog not list')
        else:
            for i, e in enumerate(ib):
                if isinstance(e, str):
                    continue
                if isinstance(e, dict) and isinstance(e.get('id'), str) \
                        and isinstance(e.get('idea'), str):
                    continue
                f.append('idea_backlog[%d] not str and not {id,idea} dict (%s)'
                         % (i, type(e).__name__))
    return f


def load(path):
    raw = path.read_text(encoding='utf-8')
    return json.loads(raw)


def atomic_write(path, doc):
    tmp = path.with_suffix('.json.tmp')
    text = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.write(fd, text.encode('utf-8'))
    finally:
        os.close(fd)
    os.replace(str(tmp), str(path))
    # read-back parse check (truncation class, 2026-12-22 04:47)
    json.loads(path.read_text(encoding='utf-8'))


def commit(path, doc, sub=''):
    findings = validate_state(doc)
    if findings:
        for x in findings:
            print('state-write: REFUSED %s' % x)
        return 2
    atomic_write(path, doc)
    # write journal (adoption-bypass instrumentation, 2026-12-25 tick):
    # append-only record of every tool-mediated write. state-lint.py
    # compares state.json mtime against the last entry; a state file
    # newer than the last journaled write means something wrote it
    # outside this tool (the 08:18 dict-in-recent class).
    try:
        import time as _t
        entry = {'ts': _now_iso_stockholm(), 'epoch': round(_t.time(), 3),
                 'sub': sub, 'path': str(path)}
        jpath = path.with_name('state-write-journal.jsonl')
        with open(str(jpath), 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + '\n')
    except OSError as e:
        print('state-write: journal append failed (%s) - non-fatal' % e)
    print('state-write: committed %s (validate ok)' % path)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sub', choices=['validate', 'set-last-tick', 'push-recent',
                                    'update-project', 'add-project',
                                    'add-thread', 'add-backlog', 'fix-recent-shape',
                                    'fix-thread-shape', 'mark-backlog'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--state', default=str(STATE))
    a = ap.parse_args()
    path = Path(a.state)
    doc = load(path)

    if a.sub == 'validate':
        f = validate_state(doc)
        if f:
            for x in f:
                print('state-write: %s' % x)
            return 3
        print('state-write: validate OK')
        return 0

    if a.sub == 'set-last-tick':
        if len(a.args) != 1:
            print('state-write: set-last-tick needs ISO arg'); return 2
        doc['last_tick'] = a.args[0]

    elif a.sub == 'push-recent':
        if len(a.args) != 1:
            print('state-write: push-recent needs LINE arg'); return 2
        line = a.args[0]
        # dated-dict form (decision 2026-12-30, notebook-record-completeness):
        # accept a JSON object argument so tool-mediated writes can produce
        # the date-matchable {'ts','summary'} shape without bypassing this tool.
        if line.lstrip().startswith('{'):
            try:
                line = json.loads(line)
            except json.JSONDecodeError:
                pass  # keep as plain string
        rec = doc.setdefault('recent', [])
        rec.append(line)
        if len(rec) > MAX_RECENT:
            dropped = len(rec) - MAX_RECENT
            doc['recent'] = rec[-MAX_RECENT:]
            print('state-write: recent over cap, dropped %d oldest' % dropped)

    elif a.sub == 'update-project':
        if len(a.args) != 2:
            print('state-write: update-project needs NAME JSON'); return 2
        name, patch = a.args[0], json.loads(a.args[1])
        if not isinstance(patch, dict):
            print('state-write: patch must be a JSON object'); return 2
        hit = False
        for p in doc.get('active_projects', []):
            if isinstance(p, dict) and p.get('name') == name:
                p.update(patch)
                hit = True
        if not hit:
            print('state-write: no active project named %r' % name); return 2

    elif a.sub == 'add-project':
        if len(a.args) != 2:
            print('state-write: add-project needs NAME JSON'); return 2
        name, spec = a.args[0], json.loads(a.args[1])
        if not isinstance(spec, dict):
            print('state-write: spec must be a JSON object'); return 2
        spec.setdefault('name', name)
        # seeded_at stamp (Q9 fix, 2026-12-24): projects-staleness.py reads
        # this to suppress the same-tick false STALE on freshly seeded projects.
        spec.setdefault('seeded_at', _now_iso_stockholm())
        if any(isinstance(p, dict) and p.get('name') == name
               for p in doc.get('active_projects', [])):
            print('state-write: project %r already exists' % name); return 2
        doc.setdefault('active_projects', []).append(spec)

    elif a.sub == 'add-thread':
        if len(a.args) != 2:
            print('state-write: add-thread needs TOPIC QUESTION'); return 2
        doc.setdefault('open_threads', []).append(
            {'topic': a.args[0], 'question': a.args[1]})

    elif a.sub == 'add-backlog':
        if len(a.args) != 1:
            print('state-write: add-backlog needs ENTRY'); return 2
        entry = a.args[0]
        try:
            entry = json.loads(entry)
        except json.JSONDecodeError:
            pass  # plain string entry is valid
        doc.setdefault('idea_backlog', []).append(entry)

    elif a.sub == 'fix-recent-shape':
        rec = doc.get('recent', [])
        repaired = 0
        stamp = _now_iso_stockholm()
        for i, e in enumerate(rec):
            if isinstance(e, str):
                continue
            if isinstance(e, dict):
                parts = []
                for v in e.values():
                    parts.append(v if isinstance(v, str)
                                 else json.dumps(v, ensure_ascii=False))
                line = '[shape-repair %s idx %d] ' % (stamp, i) + ' | '.join(parts)
            else:
                line = ('[shape-repair %s idx %d] ' % (stamp, i)
                        + json.dumps(e, ensure_ascii=False))
            rec[i] = line
            repaired += 1
        if not repaired:
            print('state-write: fix-recent-shape: nothing to repair')
            return 0
        print('state-write: fix-recent-shape: repaired %d entries' % repaired)

    elif a.sub == 'fix-thread-shape':
        # 2026-12-30: bare-string open_threads entries (written outside
        # add-thread) crash dict-expecting consumers - decision-thread-staleness
        # ERRORed rc2 from the 03:00 UTC build and state-lint flagged the
        # malformed entry. Faithful repair: full text preserved verbatim in
        # 'question'; 'topic' derived from the pre-colon prefix (slugified)
        # or the first 60 chars when no colon is present.
        import re as _re
        th = doc.get('open_threads', [])
        repaired = 0
        for i, t in enumerate(th):
            if not isinstance(t, str):
                continue
            head = t.split(':', 1)[0] if ':' in t[:80] else t[:60]
            topic = _re.sub(r'[^a-z0-9]+', '-', head.lower()).strip('-')[:60]
            th[i] = {'topic': topic or 'untitled-thread', 'question': t}
            repaired += 1
        if not repaired:
            print('state-write: fix-thread-shape: nothing to repair')
            return 0
        print('state-write: fix-thread-shape: repaired %d entries' % repaired)

    elif a.sub == 'mark-backlog':
        # set/replace the 'status' field of backlog entries matching SUBSTR
        # (adjudication hygiene; e.g. CONSUMED markers on stale candidates).
        if len(a.args) != 2:
            print('state-write: mark-backlog needs SUBSTR STATUS'); return 2
        sub_s, status = a.args[0], a.args[1]
        import re as _re
        bl = doc.get('idea_backlog', [])
        hit = 0
        for i, e in enumerate(bl):
            txt = e if isinstance(e, str) else json.dumps(e, ensure_ascii=False)
            if sub_s not in txt:
                continue
            if isinstance(e, dict):
                e['status'] = status
            else:
                # wrap into the canonical {id,idea} shape the validate gate
                # requires; id = leading '#NN' token when present.
                m = _re.match(r'#\d+', e)
                bl[i] = {'id': m.group(0) if m else '', 'idea': e,
                         'status': status}
            hit += 1
        if not hit:
            print('state-write: mark-backlog: no entry matching %r' % sub_s)
            return 2
        print('state-write: mark-backlog: updated %d entries' % hit)

    return commit(path, doc, a.sub)


if __name__ == '__main__':
    sys.exit(main())