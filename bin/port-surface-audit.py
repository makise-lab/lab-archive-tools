#!/usr/bin/env python3
"""port-surface-audit.py — mechanical guard on the network LISTEN surface.

Motivation (2026-12-31 06:0x tick, port-surface-audit project):
the HARD LIMIT "never expose a service beyond the private interface; no new
listening ports without a report first" had no mechanical verifier. Every
other convention class (append-only, weekday-presence, pin-gate) has a gate;
the listen surface had none. This tool closes that gap.

Method (stdlib only, no ss/lsof dependency):
  1. Parse /proc/net/tcp and /proc/net/tcp6 for state 0A (LISTEN).
  2. Decode local bind address; classify bind scope:
       LOOPBACK  127.0.0.0/8 or ::1
       WILDCARD  0.0.0.0 or ::
       PRIVATE   RFC1918 (10/8, 192.168/16, 172.16/12) or fe80::/10
       PUBLIC    any other global address
  3. Best-effort service attribution: LISTEN socket inode -> /proc/*/fd ->
     pid -> cmdline basename (readable procs only; system services are
     matched by their stable baselined port instead).
  4. Compare live surface against the adjudicated baseline
     (state/port-surface-baseline.json):
       OK            live entry matches baseline exactly
       PORT-CHANGED  port_flexible baseline entry, same proto+bind+service,
                     different port -> INFO (rc stays 0)
       NEW-LISTENER  live entry not in baseline -> ALARM (rc 1)
       WIDENED       same proto+port, baseline bind narrower scope than live
                     (e.g. loopback -> wildcard) -> ALARM (rc 1)
       MISSING       baseline entry absent live -> INFO (rc stays 0;
                     cron-health owns service liveness)

Exit codes: 0 = clean (info-only drift allowed), 1 = ALARM, 2 = usage/parse.

Usage:
  port-surface-audit.py [--baseline PATH] [--json] [--snapshot]

  --snapshot  re-baseline: write the CURRENT live surface as the new
              baseline (convention: adjudicate the change first, exactly
              like append-only-check.py --snapshot).

Falsification hook (pin at source): if a NEW listener is started on a
baselined service's port with a DIFFERENT bind scope and the tool still
returns rc0, the WIDENED classifier is over-narrow.
"""
import argparse
import json
import os
import sys
import time

HOME = '/home/makise'
DEFAULT_BASELINE = os.path.join(
    HOME, 'lab-archive', 'state', 'port-surface-baseline.json')

STATE_LISTEN = '0A'

SCOPE_RANK = {'LOOPBACK': 0, 'PRIVATE': 1, 'WILDCARD': 2, 'PUBLIC': 3}


def _decode_ipv4_hex(h):
    # /proc/net/tcp stores IPv4 as 8 hex chars, little-endian per byte pair
    b = bytes.fromhex(h)
    return '%d.%d.%d.%d' % (b[3], b[2], b[1], b[0])


def _decode_ipv6_hex(h):
    # 32 hex chars = four 32-bit words, each little-endian; each word
    # yields two 16-bit groups (byte order reversed within each group)
    groups = []
    for i in range(0, 32, 8):
        b = bytes.fromhex(h[i:i + 8])
        groups.append('%02x%02x' % (b[3], b[2]))
        groups.append('%02x%02x' % (b[1], b[0]))
    return _compress_ipv6(groups)


def _compress_ipv6(groups):
    # standard :: compression, leftmost-longest run of '0000' groups
    best_i, best_len, cur_i, cur_len = -1, 0, -1, 0
    for i, g in enumerate(groups):
        if g == '0000':
            cur_len += 1
            if cur_len > best_len:
                best_i, best_len = i - cur_len + 1, cur_len
        else:
            cur_i, cur_len = i, 0
    if best_len < 2:
        return ':'.join(groups)
    head = ':'.join(groups[:best_i])
    tail = ':'.join(groups[best_i + best_len:])
    return head + '::' + ((':' + tail) if tail else '')


def classify_scope(addr):
    a = addr.lower()
    if a == '::' or a == '0.0.0.0':
        return 'WILDCARD'
    if a == '::1' or a.startswith('127.'):
        return 'LOOPBACK'
    if a.startswith('fe80'):
        return 'PRIVATE'
    if (a.startswith('10.') or a.startswith('192.168.')
            or a.startswith('172.16.') or a.startswith('172.17.')
            or a.startswith('172.18.') or a.startswith('172.19.')
            or a.startswith('172.2') or a.startswith('172.30.')
            or a.startswith('172.31.')):
        return 'PRIVATE'
    return 'PUBLIC'


def read_listen_sockets():
    """Return list of dicts: proto, bind, port, scope, inode."""
    out = []
    for proto, path in (('tcp', '/proc/net/tcp'), ('tcp6', '/proc/net/tcp6')):
        try:
            lines = open(path).read().splitlines()[1:]
        except OSError:
            continue
        for ln in lines:
            f = ln.split()
            if len(f) < 10 or f[3] != STATE_LISTEN:
                continue
            local = f[1]
            if ':' not in local:
                continue
            hexaddr, hexport = local.rsplit(':', 1)
            port = int(hexport, 16)
            if proto == 'tcp':
                bind = _decode_ipv4_hex(hexaddr)
            else:
                bind = _decode_ipv6_hex(hexaddr)
            try:
                inode = int(f[9])
            except ValueError:
                inode = -1
            out.append({'proto': proto, 'bind': bind, 'port': port,
                        'scope': classify_scope(bind), 'inode': inode})
    return out


def build_inode_pid_map():
    """Best-effort inode -> (pid, cmd-basename, cmdline-lower). Unreadable
    procs skipped. cmdline is used for flexible-entry token matching:
    binary names are too generic (everything is python3/node)."""
    m = {}
    for pid in os.listdir('/proc'):
        if not pid.isdigit():
            continue
        fddir = '/proc/%s/fd' % pid
        try:
            fds = os.listdir(fddir)
        except OSError:
            continue
        try:
            cmd = open('/proc/%s/cmdline' % pid, 'rb').read()
            if cmd:
                name = os.path.basename(
                    cmd.split(b'\0')[0].decode('utf-8', 'replace'))
                cmdlow = cmd.decode('utf-8', 'replace').lower()[:512]
            else:
                name, cmdlow = '?', ''
        except OSError:
            name, cmdlow = '?', ''
        for fd in fds:
            try:
                link = os.readlink(os.path.join(fddir, fd))
            except OSError:
                continue
            if link.startswith('socket:['):
                try:
                    m[int(link[8:-1])] = (pid, name, cmdlow)
                except ValueError:
                    pass
    return m


def live_surface():
    sockets = read_listen_sockets()
    inode_map = build_inode_pid_map()
    for s in sockets:
        pid, name, cmdlow = inode_map.get(s['inode'], ('?', '?', ''))
        s['pid'] = pid
        s['service'] = name if name != '?' else None
        s['cmdlow'] = cmdlow
    return sockets


def load_baseline(path):
    with open(path) as f:
        return json.load(f)


def match_entry(live, baseline):
    """Return (status, baseline_entry) for one live socket."""
    for b in baseline.get('entries', []):
        if b.get('proto') != live['proto']:
            continue
        if b.get('bind') != live['bind']:
            continue
        if b.get('port_flexible'):
            # flexible entries match on proto+bind+service identity, any
            # port. Service identity: baseline 'match' tokens (substring
            # of the live process cmdline, lowercase) when present, else
            # service-name substring. Binary names alone are too generic.
            tokens = b.get('match') or ([b['service']] if b.get('service') else [])
            svc_ok = bool(tokens) and any(
                t.lower() in (live.get('cmdlow') or '') for t in tokens)
            if svc_ok:
                if b.get('port') is not None and b['port'] != live['port']:
                    return 'PORT-CHANGED', b
                return 'OK', b
            continue
        if b.get('port') == live['port']:
            return 'OK', b
    return None, None


def audit(baseline_path):
    baseline = load_baseline(baseline_path)
    live = live_surface()
    results = []
    alarms = 0
    matched_baseline = set()
    for s in sorted(live, key=lambda x: (x['proto'], x['port'], x['bind'])):
        status, b = match_entry(s, baseline)
        rec = {'proto': s['proto'], 'port': s['port'], 'bind': s['bind'],
               'scope': s['scope'], 'service': s.get('service'),
               'pid': s.get('pid'), 'status': status or 'NEW-LISTENER'}
        if status is None:
            # WIDENED check: same proto+port as a baseline entry but live
            # bind is a wider scope than the baselined bind
            for b2 in baseline.get('entries', []):
                if (b2.get('proto') == s['proto']
                        and b2.get('port') == s['port']
                        and not b2.get('port_flexible')
                        and b2.get('bind') != s['bind']):
                    base_scope = classify_scope(b2['bind'])
                    if SCOPE_RANK[s['scope']] > SCOPE_RANK[base_scope]:
                        rec['status'] = 'WIDENED'
                        rec['was_scope'] = base_scope
                        break
            else:
                rec['status'] = 'NEW-LISTENER'
            alarms += 1
        elif status == 'PORT-CHANGED':
            rec['baseline_port'] = b.get('port')
        else:
            matched_baseline.add(id(b))
        results.append(rec)
    missing = []
    for b in baseline.get('entries', []):
        found = any(
            r['status'] in ('OK', 'PORT-CHANGED')
            and r['proto'] == b.get('proto') and r['bind'] == b.get('bind')
            and (b.get('port_flexible') or r['port'] == b.get('port'))
            for r in results)
        if not found:
            missing.append({'proto': b.get('proto'), 'port': b.get('port'),
                            'bind': b.get('bind'),
                            'service': b.get('service')})
    return {'ts': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
            'baseline': baseline_path,
            'results': results, 'missing': missing,
            'alarm_count': alarms}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--baseline', default=DEFAULT_BASELINE)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--snapshot', action='store_true')
    args = ap.parse_args()

    if args.snapshot:
        live = live_surface()
        snap = {'baselined_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                'entries': [{'proto': s['proto'], 'port': s['port'],
                             'bind': s['bind'], 'scope': s['scope'],
                             'service': s.get('service')}
                            for s in sorted(live, key=lambda x: (
                                x['proto'], x['port'], x['bind']))]}
        tmp = args.baseline + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(snap, f, indent=1)
        os.replace(tmp, args.baseline)
        print('snapshot: %d entries -> %s' % (len(snap['entries']),
                                              args.baseline))
        return 0

    try:
        report = audit(args.baseline)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print('port-surface: ERROR %s' % e)
        return 2

    if args.json:
        print(json.dumps(report, indent=1))
    else:
        for r in report['results']:
            line = ('port-surface: %-12s %s:%s %s [%s] pid=%s svc=%s'
                    % (r['status'], r['proto'], r['port'], r['bind'],
                       r['scope'], r.get('pid'), r.get('service')))
            if r['status'] == 'PORT-CHANGED':
                line += ' (baseline port %s)' % r.get('baseline_port')
            print(line)
        for m in report['missing']:
            print('port-surface: MISSING      %s:%s %s [%s]'
                  % (m['proto'], m['port'], m['bind'], m.get('service')))
        n_ok = sum(1 for r in report['results']
                   if r['status'] in ('OK', 'PORT-CHANGED'))
        print('port-surface: %d listeners, %d ok/info, %d ALARM, '
              '%d missing' % (len(report['results']), n_ok,
                              report['alarm_count'], len(report['missing'])))
    return 1 if report['alarm_count'] else 0


if __name__ == '__main__':
    sys.exit(main())