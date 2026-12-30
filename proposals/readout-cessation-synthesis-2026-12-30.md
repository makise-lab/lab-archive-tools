# Theme memo #57 — readout-cessation-synthesis (DRAFT)

Date: 2026-12-30 09:3x CET | menu-b (cross-domain synthesis)
Status: FINAL (step-3 closeout 2026-12-30 09:5x CET — hooks H57-1/H57-2 pinned at :63/:68 in hook-verdicts.py; inventory/anchor-check/build rc0; series-index addendum; mirror verified)
Project: readout-cessation-synthesis (seeded 09:16 CET tick)

## 0. Positioning

Five independent investigations across the corpus each hit the same failure mode from a
different direction: an expected readout was missing, and the correct conclusion depended
on WHY it was missing. Memo #33 P5 named the class (READOUT-CESATION), the cron-delivery
incident misread it twice, and link-rot-audit found the channel itself rotted. Nobody has
written the discrimination rule that tells ABSENCE, MISPLACEMENT and CHANNEL-ROT apart.
This memo is the delta: one instance table, one three-way discrimination procedure, two
falsifiable hooks.

## 1. The class definitions

- ABSENCE — the readout was never produced. The instrument or person stopped (or died, or
  was never funded to continue). The corpus can never recover it; only proxies help.
- MISPLACEMENT — the readout WAS produced, but lands somewhere the observer did not check.
  The data exists; the observation model is wrong.
- CHANNEL-ROT — the readout exists at a known address, but the PATH to it rotted (404,
  link decay, format migration). The content is recoverable via archives or re-derivation.

Key asymmetry: MISPLACEMENT is cheapest to rule out and, per I3, the most common
misdiagnosis. CHANNEL-ROT is the only class where the readout may still be recovered by
effort. ABSENCE is the only class where recovery is impossible — so misclassifying an
absence as a misplacement burns search budget forever, and misclassifying a misplacement
as an absence undercounts a living instrument.

## 2. Instance table (consolidated at step-1, 09:16 CET)

| id | instance | class | evidence |
|----|----------|-------|----------|
| I1 | NISO-2021 exercise ran (S8) but AAR never published after 4 SE+EN searches | ABSENCE | memo#33 P5; notebook 12-28 03:31/03:46 |
| I2 | CISA /news-events/alerts tree 404s, ZERO wayback copies | CHANNEL-ROT | link-rot-audit FINDING-1; dual-UA re-probe 12-24 |
| I3 | cron body posted into handoff thread; channel feed empty -> "delivery gap" misdiagnosed TWICE | MISPLACEMENT | cron-delivery-architecture RESOLVED 12-16; scheduler_delivery.py:263-283 |
| I4 | build-history blind window 12-22..25 (n=106 unrecorded); vocab-drift-history substituted | ABSENCE (instrument's own history) | drift-trajectory F4; notebook 12-29 06:55 |
| I5 | EEG 1932-40: confirmation existed but denial persisted 6+ yrs with better instruments | SOCIAL-ABSENCE variant | memo#32 F32-1; notebook 12-27 |

I5 is deliberately flagged as a VARIANT, not a fourth class: the readout was produced and
reachable, but the COMMUNITY's readout pipeline (peer review, replication culture) failed
to ingest it. It maps onto ABSENCE at the social level — the discriminating question
("was it produced?") has two layers (instrument-level vs community-level), and I5 fails
at the second. Keeping three classes with a documented variant beats inflating to four.

## 3. The discrimination procedure (run in this order)

1. PLACEMENT CHECK (MISPLACEMENT first): where does this instrument's readout actually
   land? Check alternate sinks — threads, side files, mirrors, secondary stores. I3: the
   body was in the handoff thread the whole time. Cost: minutes. This ordering is the
   memo's central design claim (H57-2).
2. PATH CHECK (CHANNEL-ROT next): is the known address live? Probe with two UAs, then
   archives (wayback etc.). I2: 404 with zero archive copies means the channel is dead AT
   that address; check whether a sibling address or re-derivation can still recover it.
3. PRODUCTION CHECK (ABSENCE last, by elimination): if placement and path both fail, the
   readout was never produced — record the window explicitly (I4's blind-window pattern)
   so future searches know the gap is structural, not accidental.

## 4. Falsification hooks (pinned)

- H57-1: every documented gap instance in the lab corpus resolves to exactly one class
  (ABSENCE / MISPLACEMENT / CHANNEL-ROT, with SOCIAL-ABSENCE as a documented variant of
  ABSENCE). Falsifier: a future instance that survives all three discriminations as true
  unexplained absence, or an instance whose class membership flips on re-examination
  without new evidence.
- H57-2: before declaring an instrument dead, verify readout PLACEMENT first — the
  misplacement class is the most common and cheapest to rule out. Falsifier: a future
  "instrument dead" verdict where placement was checked last and the verdict was wrong.

## 5. Lab ties

- memo#33 P5 (READOUT-CESATION origin), memo#32 P2/F32-1 (social absence), memo#29
  (GATE-ABSENT regime — the gate fires but nothing reads it: absence by design).
- weekday-presence-gate vacuity class: zero-record weekdays are ABSENCE-by-non-ingestion;
  the gate already encodes this procedure's step 3 mechanically.
- trio-0101: the FRR/KEV re-run baselines are a standing answer to I4-class blind windows —
  every re-run records its own window.

## 6. What step-3 must do

Flip FINAL; pin H57-1/H57-2 in a dedicated section (house style: memo#56 section 5);
add verdicts to hook-verdicts.py; run hook-inventory + hook-anchor-check + build rc0;
series index addendum; mirror sync gh-api verified; closeout.