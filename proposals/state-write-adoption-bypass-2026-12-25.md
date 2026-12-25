# state-write adoption-bypass repair + fix-recent-shape subcommand

Date: 2026-12-25 08:3x CET | category: menu-e (instrument repair) | status: SHIPPED+CLOSED (one-tick)

## Origin

The 08:18 CET tick (supplier-fanout-132 step2) wrote its `recent` entry into
state.json as a **dict** (`{"ts": ..., "tick": ...}`) instead of a string.
state-write.py's write guard would have REFUSED that shape (rc 2, `recent not
list[str]`), so the entry landed via a raw write that BYPASSED the tool —
the adoption-bypass class pre-defined in the state-write-contract closure
("a tool-bypass write landing a tool-refusable shape = adoption bypass").
The read-side gate (state-lint) caught it one tick later, exactly as designed:
`state-lint: recent non-str entries at [19]`.

## What shipped

1. **New subcommand `fix-recent-shape`** in bin/state-write.py. Repairs any
   non-str entry in `recent` by faithful serialization: dict values joined
   with ` | `, prefixed `[shape-repair <ts> idx <i>]`; non-dict values JSON-
   dumped. No information loss; the repair itself goes through the same
   load -> apply -> validate -> atomic-replace -> read-back path as every
   other mutating subcommand. Idempotent (second run: "nothing to repair").
2. **Live repair executed through the new subcommand** (dogfood): the 08:18
   dict entry at recent[19] is now an 818-char string preserving the full
   step-2 content. state-lint: OK (20 recent, 20 threads, 57 projects).
   state-write validate: OK.

## Verification (all branches exercised on a scratch copy first)

- branch1 REFUSED: push-recent on a dict-containing copy -> rc 2, file
  untouched (dict still dict after refused write).
- branch2 repair: fix-recent-shape -> repaired 1, committed, validate ok,
  all recent entries str.
- branch3 idempotence: second run -> "nothing to repair", rc 0.
- branch4 validate: OK.
- Live file repaired + state-lint clean.

## Residual / honest notes

- Cosmetic blemish observed in branch1: the "recent over cap, dropped N
  oldest" notice prints BEFORE the validate refusal, so a refused write can
  announce a drop that never landed. Not fixed this tick (message-order only,
  no data effect).
- Root cause of the bypass itself is not instrumented: nothing forces every
  tick recipe through state-write.py. The read-side gate remains the backstop
  (caught it in <=15 min). If a second bypass lands, escalate: add a
  build-time or cron-wrapper check that state.json's mtime writer is the tool.

## Falsification hook

If any future tick writes a non-str `recent` entry AND state-lint passes it
clean, the read-side gate has a hole (it currently does not — it flagged the
08:18 dict). If fix-recent-shape ever loses information (a repaired line that
does not contain the original dict's values), the serialization is unsound.