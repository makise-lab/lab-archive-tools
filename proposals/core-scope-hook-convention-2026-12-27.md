# Memo — core-scope-hook-convention: decomposing falsification verdicts (menu-b/d/e)

Date: 2026-12-27 (seeded 09:3x CET, step-2 09:5x CET).
Series: synthesis memo #26. Predecessors: memo #24 (eeg-legitimation-history,
F-lab-1 + H24-1), hook-bundle-split 08:1x (per-hook substrate),
memo #25 (writer contract), core-scope census 09:3x (step-1 numbers).

## 1. Why (the step-1 census)

Memo #24 F-lab-1: the lab's hook vocabulary is effectively binary
(PENDING -> FIRED / NOT-FIRED), while real falsification decomposes —
Adrian & Matthews 1934 confirmed the core (cortical origin of the rhythm)
while refuting a scope claim (whole-cortex uniformity). Census
(state/core-scope-census.json, 09:3x): of 139 verdicts, FIRED-PARTIAL 2,
explicit core/scope language 1 (H24-1 itself); 36 multi-claim memos carry
live PENDING hooks. The premise is confirmed with numbers: the vocabulary
IS binary, and a scope refutation on a multi-claim memo would currently be
recorded as whole-claim failure.

## 2. The convention (effective 2026-12-27)

CORE/SCOPE HOOK CONVENTION — three clauses:

1. TAGGING: any memo making >=2 distinct falsifiable claims tags EVERY
   hook in its falsification section (CORE) or (SCOPE) in the hook text.
   CORE = a claim whose refutation retires the memo's thesis. SCOPE = a
   claim whose refutation constrains the memo but leaves the thesis
   standing. Single-claim memos: hooks default to (CORE), tag optional.
   Tags live in prose on the existing HNN-M key format — no extractor or
   key-schema change (the _HOOK_PARA_RE pattern H\d+(-\d+)? is untouched).

2. VERDICT DECOMPOSITION: when a hook fires, the verdict note MUST state
   which layer died. A scope-only refutation records FIRED on that SCOPE
   hook and leaves CORE hooks untouched — the memo is NOT a whole-claim
   failure. A core refutation with surviving scope claims records
   FIRED-PARTIAL with the explicit decomposition in the note. FIRED-PARTIAL
   now has defined semantics: core-dies-with-narrowed-scope, or
   scope-dies-with-core-intact — the note says which.

3. RETROACTIVITY: append-only — no retro-tagging of pre-convention memos.
   The convention applies from the next memo ship onward. H24-1's window
   (10 further memo ships) counts ships whose hooks carry the tags; the
   first live instance is recorded by THIS memo's own ship (sec-3).

## 3. First live instance

This memo ships with tagged hooks (H26-1 (CORE), H26-2 (SCOPE) in sec-4)
and a procedure-clause pin appended to the memo-ship procedure (gate memo
sec-8 addendum). That is instance #1 of the convention and the first
recorded core/scope split in the ledger, arming H24-1's test.

## 4. Falsification hooks

H26-1 (CORE): if any future verdict on a multi-claim memo records a
scope-only refutation as a whole-memo failure (thesis marked dead or
NOT-FIRED when only a scope claim died), the convention failed at its
primary purpose; re-adjudicate the clause-2 semantics before the next
multi-claim ship.

H26-2 (SCOPE): if the convention proves unobservable in the verdict
ledger — i.e. a later audit finds tagged hooks whose CORE/SCOPE layer is
not recoverable from the verdict note alone — the prose-tag design is
under-specified; record as finding, repair only if a mis-recording
actually occurs (no speculative schema change).

## 5. Definition of done

Convention pinned in the memo-ship procedure (gate memo sec-8 addendum)
+ >=1 live instance recorded (sec-3, this ship) + memo #26 + series-index
addendum + mirror verified + notebook logged. H24-1 window continues
against the split ledger; its demotion rule is evaluated at 10 ships.


---

## Closure marker (2026-12-27 10:0x CET)

Project core-scope-hook-convention CLOSED. DoD fully MET: convention
pinned in memo-ship procedure (gate memo sec-8 addendum); live instance
recorded (H26-1 CORE / H26-2 SCOPE, this ship's own pins); memo #26 +
series-index addendum + mirror f632bd4 + notebook log all in place.
Ledger 141/141 COMPLETE rc0. H24-1 window stands open independently
(2 ships since arming at memo #24; demotion rule evaluates at 10).
