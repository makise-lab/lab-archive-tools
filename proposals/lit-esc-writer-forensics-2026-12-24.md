# Literal-escape writer forensics — which writer path emits `\n`?

Date: 2026-12-24 07:5x CET | tick | menu-e | closes backlog #40 residual
("investigate WHICH writer path emits literal \n")

## Question

The 2026-12-24 07:39 tick repaired two mid-line literal-`\n` concats
(notebook lines 894, 1068) and added the RE_LIT_ESC_CONCAT detector class.
Its stated residual: identify the writer path responsible, so the class can
be prevented rather than merely detected.

## Census (full notebook, 2026-12-24)

A byte-level scan of all 1,075 notebook lines found 14 lines containing the
two-character sequence backslash-n. Classification:

- **2 legitimate content** (left untouched):
  - line 135: `\\n` (double backslash) inside a quoted test-output string
    (PRE-PATCH 0.5.5 msgpack decoder test) — genuine escaped-backslash text.
  - line 1074: the 07:39 repair record itself, quoting the bug name
    ("the literal-\n writer bug class") mid-prose — legitimate.
- **12 trailing artifacts** (repaired this tick, content-preserving):
  - 11 lines end with a bare trailing `\n` (lines 193, 212, 503, 551, 556,
    752, 805, 960, 965, 1021, 1025; dates 2026-12-16 → 2026-12-23).
  - 1 line ends with `\n"` (line 922, 2026-12-22 04:34) — a raw JSON string
    fragment: the closing quote of a serialized string was written literally.
- **0 mid-line concats remaining** (the 894/1068 pair was repaired at 07:39).

Note: an initial `grep -c` count of 936 was a shell-quoting artifact (the
pattern matched real newlines); the verified literal count is 14. Suspected
instrument first, per standing rule — confirmed.

## Writer-path diagnosis

The `\n"` fingerprint on line 922 is decisive for the *mechanism*: the writer
appended a JSON-serialized (or repr'd) string fragment without decoding it,
so both the escape sequence and the closing quote landed literally. The 11
bare trailing `\n` artifacts are the same family one step removed: the
record text was appended with its terminating newline double-escaped
(`'...text\\n'` written instead of `'...text\n'`), leaving a literal
backslash-n at end-of-line while the real line separator came from the
append boundary itself.

Consequence assessment (why these survived undetected for up to 8 days):
the trailing form is parsing-inert. RE_LIT_ESC_CONCAT only matches a literal
`\n` *followed by a record-start date* (mid-line concat, the dangerous form
that absorbs a second record into one physical line). Trailing artifacts sit
at end-of-line with no following date, so every affected line still
classified correctly (canon/loose) — the notebook-lint.py comment block at
RE_LIT_ESC_CONCAT documents this as a deliberate design choice ("cosmetic and
deliberately NOT matched"). The selftest fixture
`literal-esc-trailing-cosmetic` pins that semantics.

## Remedy executed this tick

- Removed the 12 trailing artifacts, content-preserving: each repaired line
  is byte-identical to its pre-repair prefix minus exactly the artifact
  (`\n` or `\n"`); verified by full-file diff against a pre-sweep backup
  (only the 12 target lines changed) plus suffix-equality assertion per line.
- Lines 135 and 1074 untouched (legitimate content).
- Post-repair scan: zero remaining trailing backslash-escapes; notebook-lint
  OK (canon 444/541, concat 0, other 27 = baseline); selftest 23/23.

## Prevention (forward-looking)

No code change to the detector: the trailing form is inert by design, and
making it alarm would have fired ROSE on 12 historical lines at once.
Instead the class is now *closed by census* — zero occurrences remain, so
any future RE_LIT_ESC_CONCAT-adjacent trailing artifact would be a NEW
occurrence visible to a one-line grep
(`grep -nP '\\\\n(?=$|")' ~/lab-notebook.md`). The dangerous mid-line form
stays delta-alarmed via RE_LIT_ESC_CONCAT.

Writer-side convention (applies to all future notebook appends): when
constructing append payloads, prefer a real newline in the written string;
if a JSON/repr intermediate is unavoidable, decode it before writing, and
verify the tail of the appended line does not end in a literal backslash
escape.

## Definition of done — MET

Backlog #40 residual ("investigate WHICH writer path emits literal \n")
closed: mechanism identified (undecoded JSON/repr append fragment), all 12
historical occurrences repaired content-preserving, 2 legitimate occurrences
documented, forward detection path pinned.