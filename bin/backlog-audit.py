#!/usr/bin/env python3
"""backlog-audit.py - phantom-lane guard for the autonomy idea_backlog.

Reads ~/.hermes/cache/autonomy/state.json idea_backlog (read-only) and
reports:
  1. entries with NO status stamp (unstamped = phantom lane a future
     tick could re-seed; the 2026-12-22 05:31 + 07:2x reconciliation
     found 7 such entries after two hygiene passes);
  2. doubled-text entries (same clause concatenated twice - a write-time
     format-drift artifact seen on most pre-2026-12-22 entries);
  3. per-class census of stamp vocabulary.

Exit: 0 = clean (all stamped), 1 = unstamped entries present, 2 = read error.
Non-fatal informational gate; intended to run from build-archive.py or
manually. Stdlib only.
"""
import json
import os
import re
import sys

STATE = os.path.expanduser('~/.hermes/cache/autonomy/state.json')

STAMP_RE = re.compile(
    r'RESOLVED|CLOSED|DONE|CONSUMED|STARTED|STAMPED|PARKED|REFERENCE|KNOWN-GAP')


def main():
    # Hook (gate-canary-suite step 3): --state PATH overrides the live state
    # file for fixture drills; default unchanged. Additive, read-only.
    state_path = STATE
    if '--state' in sys.argv:
        state_path = sys.argv[sys.argv.index('--state') + 1]
    try:
        with open(state_path) as f:
            state = json.load(f)
    except Exception as exc:  # noqa: BLE001
        print('backlog-audit: ERROR %s' % exc)
        return 2
    bl = state.get('idea_backlog', [])

    # Shape normalization (2026-12-24 state-surface-contract-repair):
    # idea_backlog is a MIXED-SHAPE list - most entries are strings, but
    # some are dicts ({id, idea, status, resolution, ...}). The original
    # tool assumed str and crashed with TypeError on the first dict,
    # degrading the build gate to WARN. Normalize every entry to text:
    # dict -> join of idea + status + resolution fields (content-bearing),
    # str  -> as-is. Stamp detection runs on the normalized text.
    def _to_text(b):
        if isinstance(b, str):
            return b
        if isinstance(b, dict):
            parts = []
            for k in ('idea', 'status', 'resolution', 'completion_note', 'id'):
                v = b.get(k)
                if isinstance(v, str) and v:
                    parts.append(v)
            return ' | '.join(parts)
        return str(b)

    bl_t = [_to_text(b) for b in bl]
    unstamped, doubled = [], []
    for i, b in enumerate(bl_t):
        if not STAMP_RE.search(b):
            unstamped.append(i)
        head = b[:160]
        if len(b) > 320 and head in b[160:]:
            doubled.append(i)
    classes = {}
    for b in bl_t:
        m = STAMP_RE.search(b)
        if m:
            k = m.group(0)
            classes[k] = classes.get(k, 0) + 1
    print('backlog-audit: %d entries; %d unstamped; %d doubled-text' %
          (len(bl), len(unstamped), len(doubled)))
    if classes:
        print('backlog-audit: stamp census: %s' %
              ', '.join('%s=%d' % kv for kv in sorted(classes.items())))
    if unstamped:
        print('backlog-audit: UNSTAMPED (phantom-lane risk): %s' % unstamped)
        return 1
    print('backlog-audit: CLEAN - every entry carries a status stamp')
    return 0


if __name__ == '__main__':
    sys.exit(main())