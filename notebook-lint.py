#!/usr/bin/env python3
"""notebook-lint.py — format-class gate for lab-notebook.md log lines.

Origin: tick-telemetry memo (proposals/tick-telemetry-2026-12-22.md) found
~49% of notebook log lines resist a single canonical parse. Census
(2026-12-22 05:0x) shows the "drift" is mostly KNOWN classes: the notebook
header declares a 4-field format, the 2026-12-18 directive added a role
field, and bullets/UTC variants accumulate. A gate that alarms on any
non-canonical line would fire forever on history; it must alarm on NEW
drift classes only (delta-alarm pattern: lint-gate / vocab-drift /
digest-format-gate family; gate-fp-audit root-cause rule — the reference
signal advances only with the asserted property).

Classes (date-prefixed lines only; prose/headers ignored):
  canon          'YYYY-MM-DD HH:MM CET | role | cat | what | rationale'
                 (5 fields, no bullet)  — the 2026-12-18 canonical spec
  canon-bullet   '- ' + canon           (bullet-prefix artifact)
  legacy-4       'date | cat | what | rationale' (4 fields, +/- bullet)
                 (header-declared pre-directive format)
  tz-variant     date-prefixed with a UTC clock, 5 fields strictly
  loose          tz label present, >=3 pipes, but internal '|' inside a
                 field (rationale quoting) or extra spacing — legible,
                 off-spec; does NOT alarm (avoid FP on legitimate lines)
                 quote-aware split enforced since 2026-12-24 (backlog
                 #39): a canon-shaped line whose field QUOTES a
                 pipe-containing template lands HERE, not in extra-pipe
  approx-time    canonical 5-field shape but the minute is abbreviated
                 HH:Mx (e.g. 12:1x) — known writer shorthand since
                 2026-12-22, legible, does NOT alarm (delta-alarm rule:
                 only 'other' fires; absorbed after it drove 4/4 ROSE
                 increments 12:01->16:3x CET 2026-12-22)
  typo-minute    canonical 5-field shape but the minute is 3 digits
                 (e.g. 04:332) — writer typo 2026-12-23, legible,
                 does NOT alarm (same delta-alarm rule; one-off)
  concat         two complete log records on ONE physical line - writer
                 dropped the newline. Detected as a second
                 '<date> <time> <TZ> |' record start mid-line. 8 known
                 historical artifacts (2026-12-23 census: lines 9, 501,
                 749, 801, 916, 953, 957, 1004); legible, baseline-
                 recorded, alarms only on RISE (new concat = writer bug)
  role-drift     canon-shaped 5-field line whose ROLE field is outside the
                 declared vocabulary {tick, deep-slot} (header convention
                 line 2026-12-23). 2 historical ('policy', 'interactive')
                 baseline-recorded; alarms on RISE only (new off-vocab
                 role = producer drift or ad-hoc invention)
  other          date-prefixed but <3 pipes or NO tz label — true drift
                 (time-discipline class: missing CET/CEST/UTC marker)

State: state/notebook-lint.json (baseline counts). Alarm iff 'other' count
RISES vs baseline (new unclassifiable lines); falls -> 'improved'; equal ->
OK with distribution. Baseline advances only when 'other' does not rise
(noise never moves the reference; gate-fp-audit rule).

Usage: notebook-lint.py [--notebook PATH] [--json] [--reset-baseline]
                        [--state-dir DIR] [--allow-fixture-baseline]
Exit: 0 = OK/improved, 3 = ROSE (drift found; details on stdout).
"""
import argparse
import json
import re
import sys
from pathlib import Path

HOME = Path.home()
NOTEBOOK = HOME / 'lab-notebook.md'
STATE = HOME / 'lab-archive' / 'state' / 'notebook-lint.json'

DATE = r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} (?:CET|CEST|UTC)'
F = r'[^|\n]+'

RE_CANON = re.compile(rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}} (?:CET|CEST) \| ({F}) \| ({F}) \| ({F}) \| ({F})$')
RE_TZ = re.compile(rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}} UTC \| ({F}) \| ({F}) \| ({F}) \| ({F})$')
RE_BULLET = re.compile(r'^- +')
RE_LEGACY4 = re.compile(rf'^{DATE} \| ({F}) \| ({F}) \| ({F})$')
RE_DATEPREFIX = re.compile(r'^-? ?\d{4}-\d{2}-\d{2}')
# approx-time (added 2026-12-22 16:4x tick, notebook-lint-approx-time): writers
# abbreviating the minute as HH:Mx (12:1x/14:3x/16:0x...) - 6 occurrences by
# 16:3x CET 12-22, all legible, 4 of them drove the 12:01->16:3x baseline ROSE
# (26->30). Known recurring writer shorthand, not a new drift class: classified
# separately, does NOT alarm (delta-alarm design: only 'other' fires).
RE_APPROX = re.compile(rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d[xX] (?:CET|CEST) \| ({F}) \| ({F}) \| ({F}) \| ({F})$')

# typo-minute: canonical 5-field shape but the minute field is 3 digits
# (e.g. '04:332 CET' - writer typo, 2026-12-23 04:33 line). Legible, known
# one-off; classified separately, does NOT alarm (delta-alarm design: only
# 'other' fires). Precedent: approx-time class, memo 2026-12-22.
RE_TYPO_MIN = re.compile(rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{3}} (?:CET|CEST) \| ({F}) \| ({F}) \| ({F}) \| ({F})$')

# extra-pipe (added 2026-12-23 06:3x tick): canonical date/time prefix but
# >=5 pipes - writer split the 'what' field into two (observed once: 05:5x
# step2 line, 6 fields). Legible, known writer variant; classified separately,
# does NOT alarm. Precedents: approx-time, typo-minute classes.
# Quote-aware since 2026-12-24 (backlog #39 re-canonical-quote-awareness):
# the >=5 test counts UNQUOTED pipes only - pipes inside quote spans are
# quoted content, not field separators. A canon-shaped line quoting a
# pipe-containing template has >=5 total pipes but <5 unquoted, and belongs
# to 'loose' per its docstring ('internal | inside a field'). No alarm
# impact either way (both classes no-alarm); the fix corrects the
# distribution split. Heuristic limitation: spans open only after
# digit-following quotes (same rule as _rec_start_hits); worst case is a
# cosmetic mislabel between two no-alarm classes.
RE_EXTRA_PIPE = re.compile(rf'^\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{1,2}}[xX]? (?:CET|CEST) \|')

# role-drift (added 2026-12-23 12:1x tick, format-spec-convergence step 2):
# canon-shaped 5-field line whose ROLE field is outside the declared
# vocabulary {tick, deep-slot} (header convention line, 2026-12-23 11:5x).
# Census: 408 in-vocab, 2 historical off-vocab ('policy', 'interactive')
# -> baseline-recorded, alarms only on RISE (delta-alarm rule; a NEW
# off-vocab role means a producer prompt drifted or an ad-hoc writer
# invented a slot). Checked inside canon classification, so such lines
# leave the 'canon' counter and enter 'role-drift'.
ROLE_VOCAB = {'tick', 'deep-slot'}

# concat (added 2026-12-23 09:0x tick, notebook-lint-concat): two complete
# log records on ONE physical line - writer dropped the newline (observed 8x
# historically, e.g. line 1004 '...executed verbatim2026-12-23 08:17 CET').
# Concat lines used to hide inside extra-pipe (>=5 pipes, no alarm). Detected
# as 2+ record starts; alarms on RISE vs baseline (delta-alarm rule).
# 2026-12-23 09:1x sweep: ALL 8 historical concats repaired (newline split at
# 2nd record start, content byte-identical, verified); baseline re-set concat=0.
RE_REC_START = re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} (?:CET|CEST|UTC) \|')
RE_DUPDATE = re.compile(r'^-? ?\d{4}-\d{2}-\d{2} \d{4}-\d{2}-\d{2} \d{2}:\d{2}')
# literal-escape concat (added 2026-12-24 07:3x tick, literal-esc-concat-repair):
# a writer emitted the TWO-CHARACTER sequence backslash-n instead of a real
# newline between two records. Occurred twice: line 894 (2026-12-21, second
# record tz-less -> RE_REC_START blind -> silently absorbed as extra-pipe for
# 3 days) and line 1068 (2026-12-24 06:31, detected only because the second
# record carried a tz label -> concat ROSE alarm same day). Both repaired
# content-preserving (literal \n removed, records split; line 894's missing
# ' CET' restored per writer intent). This rule makes the class self-alarming:
# a literal \n followed by a record-start date means two records on one
# physical line, regardless of the second record's tz label. Trailing
# literal-\n artifacts (end-of-line, no following date) are cosmetic and
# deliberately NOT matched.
RE_LIT_ESC_CONCAT = re.compile(r'\\n\d{4}-\d{2}-\d{2} \d{2}:\d{2}')
# dup-date prefix (added 2026-12-23 13:5x tick, concat-blindspot-fix): writer
# emits a bare date then re-emits the full record-start template ("2026-12-23
# 2026-12-23 12:47 CET | ..."). RE_REC_START matches only ONCE here (first date
# has no time), so the original detector was blind to this class - 2 historical
# occurrences were absorbed silently as 'loose' (loose is not delta-alarmed).
# Treated as concat; repaired per 09:1x sweep convention (content-preserving
# newline split, separator space becomes the newline).


def _quote_spans(line):
    """Quote spans under the quote-FP heuristic (added 2026-12-23 15:1x).

    An opener (' or ") counts only when immediately followed by a digit
    (record starts are dates), so prose apostrophes ("gate's") never open a
    span; an unclosed span extends to end-of-line (masks later content on
    that line only). Shared by _rec_start_hits (concat detection) and
    _unquoted_pipes (extra-pipe/loose split, backlog #39, 2026-12-24).
    """
    spans = []
    stack = []
    n = len(line)
    for i, c in enumerate(line):
        if c in ("'", '"') and i + 1 < n and line[i + 1].isdigit():
            stack.append((c, i))
        elif stack and c == stack[-1][0]:
            spans.append((stack[-1][1], i + 1))
            stack.pop()
    for _c, pos in stack:
        spans.append((pos, n))
    return spans


def _rec_start_hits(line):
    """Match positions of RE_REC_START, excluding hits inside quote spans.

    Added 2026-12-23 15:1x tick (quote-FP class - 4th writer/instrument bug
    class since the 09:0x gate was born, after extra-pipe / midline-concat /
    dup-date): a log line that QUOTES a record-start template (e.g. the
    13:47 concat-blindspot-fix line quoting "('2026-12-23 2026-12-23 12:47
    CET |')") carries a second RE_REC_START hit that is NOT a second record;
    the raw findall>1 test false-alarmed concat ROSE on that line itself
    (baseline concat=0, ROSE holds the baseline -> alarm persisted).
    True mid-line concats are unaffected: their second record start follows
    ordinary prose, not an opener. Span machinery extracted to
    _quote_spans() on 2026-12-24 (backlog #39) and shared.
    """
    spans = _quote_spans(line)
    return [m.start() for m in RE_REC_START.finditer(line)
            if not any(s <= m.start() < e for s, e in spans)]


def _unquoted_pipes(line):
    """Count '|' characters outside quote spans (_quote_spans heuristic).

    Added 2026-12-24 (backlog #39 re-canonical-quote-awareness): a canon-
    shaped line whose field QUOTES a pipe-containing string has >=5 total
    pipes but <5 unquoted; the quoted pipe is content, not a field
    separator. Used for the extra-pipe/loose split ONLY - both classes are
    no-alarm, so the heuristic's limitation (spans open only after
    digit-following quotes) can mislabel cosmetically at worst.
    """
    spans = _quote_spans(line)
    return sum(1 for i, c in enumerate(line)
               if c == '|' and not any(s <= i < e for s, e in spans))


def _lit_esc_concat(line):
    """True if a literal backslash-n is followed by a record-start date
    OUTSIDE quote spans (literal-escape concat class, 2026-12-24).

    The writer emitted the two-character sequence backslash-n instead of a
    newline, joining two records onto one physical line. Trailing artifacts
    (backslash-n at end of line, no following date) do not match. Quote-aware:
    a line quoting the template '...\\n2026-...' as content is not a concat.
    """
    spans = _quote_spans(line)
    return any(not any(s <= m.start() < e for s, e in spans)
               for m in RE_LIT_ESC_CONCAT.finditer(line))


def classify(line):
    """Return (class, fields) for a notebook line. Prose -> ('prose', None)."""
    if not RE_DATEPREFIX.match(line):
        return 'prose', None
    # concat: 2+ record starts on one physical line (checked first - a concat
    # line can never match the exactly-4-pipe canon/legacy shapes anyway).
    # Quote-aware since 2026-12-23 15:1x (quote-FP class, see _rec_start_hits).
    # Literal-escape concat (2026-12-24): a writer emitted backslash-n as two
    # characters instead of a newline. Checked HERE (before extra-pipe) and
    # quote-aware, so a tz-less second record cannot be absorbed as extra-pipe
    # (the line-894 blind spot: extra-pipe for 3 days before the 1068 alarm
    # forced the class into view).
    if len(_rec_start_hits(line)) > 1 or RE_DUPDATE.match(line) \
            or _lit_esc_concat(line):
        return 'concat', None
    m = RE_CANON.match(line)
    if m:
        # role-drift split (2026-12-23): canon shape but role outside vocab
        if m.group(1) not in ROLE_VOCAB:
            return 'role-drift', m.groups()
        return 'canon', m.groups()
    m = RE_TZ.match(line)
    if m:
        return 'tz-variant', m.groups()
    bullet = bool(RE_BULLET.match(line))
    body = RE_BULLET.sub('', line)
    m = RE_CANON.match(body)
    if m:
        if m.group(1) not in ROLE_VOCAB:
            return 'role-drift', m.groups()
        return 'canon-bullet', m.groups()
    m = RE_LEGACY4.match(body)
    if m:
        return ('legacy-4-bullet' if bullet else 'legacy-4'), m.groups()
    # approx-time: canonical 5-field shape but minute abbreviated HH:Mx
    # (checked on the bullet-stripped body so both variants classify)
    if RE_APPROX.match(body):
        return 'approx-time', None
    # typo-minute: canonical 5-field shape, 3-digit minute (writer typo)
    if RE_TYPO_MIN.match(body):
        return 'typo-minute', None
    # extra-pipe: canonical date/time prefix but >=5 UNQUOTED pipes (writer
    # split the 'what' field into two). Quote-aware since 2026-12-24
    # (backlog #39): pipes inside quote spans are quoted content; a canon-
    # shaped line quoting a pipe template falls through to 'loose' (its
    # docstring: internal '|' inside a field). Checked after canon/approx/
    # typo so only the off-spec shapes land here.
    if RE_EXTRA_PIPE.match(body) and _unquoted_pipes(body) >= 5:
        return 'extra-pipe', None
    # loose: tz label present + >=3 pipes -> legible off-spec, no alarm
    if re.search(r'\d{2}:\d{2}:\d{2} (?:CET|CEST|UTC)|\d{2}:\d{2} (?:CET|CEST|UTC)', body) \
            and body.count('|') >= 3:
        return 'loose', None
    return 'other', None


def scan(path):
    counts = {'canon': 0, 'canon-bullet': 0, 'legacy-4': 0,
              'legacy-4-bullet': 0, 'tz-variant': 0, 'loose': 0,
              'approx-time': 0, 'typo-minute': 0, 'extra-pipe': 0,
              'concat': 0, 'role-drift': 0, 'other': 0, 'prose': 0}
    other_samples = []
    concat_samples = []
    role_samples = []
    for ln in path.read_text().splitlines():
        if not ln.strip():
            continue
        cls, _ = classify(ln)
        counts[cls] += 1
        if cls == 'other' and len(other_samples) < 5:
            other_samples.append(ln[:100])
        if cls == 'concat' and len(concat_samples) < 5:
            concat_samples.append(ln[:100])
        if cls == 'role-drift' and len(role_samples) < 5:
            role_samples.append(ln[:120])
    return counts, other_samples, concat_samples, role_samples


TICK_WINDOW_S = 900  # +/-15 min: tick activity correlates notebook+state writes


def _state_journal_epochs():
    """Epochs from the autonomy state-write journal: every tick journals at
    least one state.json write (state-write.py subcommands journal
    internally; the raw-write fallback convention journals explicitly), so
    journal epochs are a proxy for 'a trusted tick was active around this
    time'. Path resolved per-candidate (/home/hermes symlink vs Path.home()).
    """
    cands = [Path('/home/hermes/.hermes/cache/autonomy/'
                 'state-write-journal.jsonl'),
             Path.home() / '.hermes/cache/autonomy/'
                        'state-write-journal.jsonl']
    epochs = []
    seen = set()
    for p in cands:
        rp = str(p.resolve()) if p.exists() else str(p)
        if rp in seen or not p.exists():
            continue
        seen.add(rp)
        try:
            for line in p.read_text(encoding='utf-8').splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(e.get('epoch'), (int, float)):
                    epochs.append(e['epoch'])
        except OSError:
            pass
    return epochs


def bypass_findings(nb):
    """BYPASS-SUSPECTED detector (backlog #47, 2026-12-25): mirrors
    state-lint.py's adoption-bypass instrumentation. If a journal exists
    next to the notebook and the notebook's mtime is newer than the last
    journaled tool-mediated append (+5s tolerance), something wrote the
    notebook outside notebook-append.py. Journal absent => silent baseline
    (no false alarm pre-instrumentation). Only entries whose recorded path
    matches the linted notebook count (the --file scratch pattern shares
    journal naming across directories).

    TICK-WINDOW UPGRADE (2026-12-31, bypass-class-mechanization): the raw
    tick-append path was adjudicated benign 3x (12-31 07:47 note: the
    detector cannot distinguish a trusted tick's raw append from an unknown
    writer). The autonomy state-write journal disambiguates: a notebook
    mtime within +/-TICK_WINDOW_S of a journaled state write => trusted
    raw-writer class => BYPASS-INFO (printed, does not set rc); otherwise
    the classic BYPASS-SUSPECTED finding stands. Line-format risk of raw
    appends is covered independently by scan() (canon/other classes).
    Returns (findings, infos)."""
    findings, infos = [], []
    try:
        jpath = nb.with_name('notebook-append-journal.jsonl')
        if not jpath.exists():
            return findings, infos
        last_epoch = None
        for line in jpath.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if (e.get('path') == str(nb)
                    and isinstance(e.get('epoch'), (int, float))):
                last_epoch = e['epoch']
        if last_epoch is None:
            return findings, infos
        nm = nb.stat().st_mtime
        if nm > last_epoch + 5:
            near = [e for e in _state_journal_epochs()
                    if abs(e - nm) <= TICK_WINDOW_S]
            if near:
                infos.append(
                    'BYPASS-INFO notebook mtime %.0f is %.0fs from a '
                    'journaled tick state-write (trusted raw-writer class; '
                    'notebook-append.py not used; line format covered by '
                    'scan())' % (nm, min(abs(e - nm) for e in near)))
            else:
                findings.append(
                    'BYPASS-SUSPECTED notebook mtime %.0f newer than last '
                    'journaled append %.0f, no tick state-write within '
                    '+/-%ds (written outside notebook-append.py?)'
                    % (nm, last_epoch, TICK_WINDOW_S))
    except OSError:
        pass
    return findings, infos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', default=str(NOTEBOOK))
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--reset-baseline', action='store_true')
    ap.add_argument('--state-dir', default=None,
                    help='alternate baseline directory; isolates fixture/'
                         'canary runs from the live baseline '
                         '(canary-state-isolation fix 2026-12-24)')
    ap.add_argument('--allow-fixture-baseline', action='store_true',
                    help='override the baseline-clobber guard: write the '
                         'baseline even when scanning a non-live notebook '
                         'without --state-dir')
    a = ap.parse_args()

    nb = Path(a.notebook)
    if not nb.exists():
        print('notebook-lint: no notebook at %s' % nb)
        return 2
    counts, samples, concat_samples, role_samples = scan(nb)

    # --state-dir isolates fixture/canary runs from the live baseline:
    # without it, any --notebook fixture run advances the SHARED baseline
    # (canary-state-isolation fix 2026-12-24 16:1x CET: the gate-canary
    # notebook-lint drill overwrote the live baseline with fixture counts,
    # turning every subsequent hourly build ROSE).
    state_path = (Path(a.state_dir) / 'notebook-lint.json'
                  if a.state_dir else STATE)

    # baseline-clobber-guard (backlog #49, 2026-12-25): a fixture notebook
    # scanned WITHOUT --state-dir compares fixture counts against the LIVE
    # baseline and overwrites it on ok/improved/first-run. Occurred twice:
    # canary drill (12-24, fixed via --state-dir in gate-canary) and a
    # 12-25 12:31:43Z fixture run that zeroed the live baseline ->
    # tool-smoke FAIL at the 13:00 build. --state-dir adoption is
    # voluntary, so the guard is enforced here at the write site: when
    # the scanned notebook is not the live one and no --state-dir was
    # given, refuse BOTH the delta comparison and the baseline write
    # (verdict 'guard') unless --allow-fixture-baseline overrides.
    fixture_clobber = (nb.resolve() != NOTEBOOK.resolve()
                       and not a.state_dir
                       and not a.allow_fixture_baseline)

    prev = {}
    if state_path.exists():
        try:
            _blob = json.loads(state_path.read_text())
            # guard layer 2 (read-side provenance): a baseline stamped
            # with a different notebook path is not comparable -> skip
            # prev entirely (first-run semantics; the next write re-pins
            # with the correct stamp, self-healing). Missing stamp =
            # legacy baseline, assume live (backward compatible).
            _stamp = _blob.get('notebook')
            if (_stamp is None
                    or Path(_stamp).resolve() == nb.resolve()):
                prev = _blob.get('counts', {})
        except (json.JSONDecodeError, OSError):
            prev = {}

    verdict = 'first-run'
    d = dc = dr = 0
    if fixture_clobber:
        verdict = 'guard'
    elif prev and not a.reset_baseline:
        d = counts['other'] - prev.get('other', counts['other'])
        # concat rise also alarms (2026-12-23): a NEW concat is a writer bug
        # (dropped newline). Missing 'concat' key in an old baseline defaults
        # to the current count -> no false ROSE on tool upgrade.
        dc = counts['concat'] - prev.get('concat', counts['concat'])
        # role-drift rise also alarms (2026-12-23, format-spec-convergence):
        # a NEW off-vocab role value means producer drift or ad-hoc invention.
        # Missing key defaults to current count -> no false ROSE on upgrade.
        dr = counts['role-drift'] - prev.get('role-drift', counts['role-drift'])
        if d > 0 or dc > 0 or dr > 0:
            verdict = 'ROSE'
        elif d < 0 or dc < 0 or dr < 0:
            verdict = 'improved'
        else:
            verdict = 'ok'

    # Baseline advances only on OK/improved/first-run (reference-signal rule);
    # on ROSE keep the old baseline until a human/tick re-baselines.
    # The clobber guard additionally refuses the write for non-live
    # notebooks scanned without --state-dir (verdict 'guard').
    if ((verdict in ('first-run', 'ok', 'improved')
         or a.reset_baseline) and not fixture_clobber):
        state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = state_path.with_suffix('.json.tmp')
        tmp.write_text(json.dumps({'counts': counts, 'other_samples': samples,
                                   'concat_samples': concat_samples,
                                   'role_samples': role_samples,
                                   'verdict': verdict,
                                   'notebook': str(nb.resolve())}, indent=1))
        tmp.replace(state_path)  # atomic (tick-telemetry convention)

    # BYPASS-SUSPECTED (backlog #47, 2026-12-25): independent alarm class,
    # orthogonal to the ROSE baseline; skipped for isolated fixture/canary
    # runs (--state-dir) so drills cannot fire it spuriously.
    bypass, bypass_info = ([], []) if a.state_dir else bypass_findings(nb)

    logline = counts['canon'] + counts['canon-bullet']
    if a.json:
        print(json.dumps({'counts': counts, 'verdict': verdict,
                          'other_samples': samples,
                          'concat_samples': concat_samples,
                          'role_samples': role_samples,
                          'bypass_findings': bypass,
                          'bypass_info': bypass_info,
                          'baseline_write_refused': fixture_clobber},
                         indent=1))
    else:
        print('notebook-lint: %s — canon %d/%d log lines, legacy %d, '
              'tz-variant %d, concat %d (baseline %s), role-drift %d '
              '(baseline %s), OTHER %d (baseline %s)'
              % (verdict.upper(), logline,
                 sum(counts[k] for k in ('canon', 'canon-bullet', 'legacy-4',
                                         'legacy-4-bullet', 'tz-variant',
                                         'loose', 'approx-time',
                                         'typo-minute', 'extra-pipe',
                                         'concat', 'role-drift', 'other')),
                 counts['legacy-4'] + counts['legacy-4-bullet'],
                 counts['tz-variant'] + counts['loose'],
                 counts['concat'], prev.get('concat', '-'),
                 counts['role-drift'], prev.get('role-drift', '-'),
                 counts['other'], prev.get('other', '-')))
        if fixture_clobber:
            print('notebook-lint: WARN baseline-clobber-guard — %s is not '
                  'the live notebook and --state-dir is absent; delta '
                  'comparison and baseline write REFUSED (use --state-dir '
                  'for fixture runs, or --allow-fixture-baseline to force)'
                  % nb)
        if verdict == 'ROSE':
            for s in samples:
                print('  NEW-CLASS sample: %s' % s)
            if dc > 0:
                for s in concat_samples:
                    print('  CONCAT sample: %s' % s)
            if dr > 0:
                for s in role_samples:
                    print('  ROLE-DRIFT sample: %s' % s)
        for b in bypass + bypass_info:
            print('  ' + b)
    return 3 if (verdict == 'ROSE' or bypass) else 0


if __name__ == '__main__':
    sys.exit(main())