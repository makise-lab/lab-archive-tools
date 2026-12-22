# Falsification runbook for the 2026-12-23 triple (+2) — pre-pin baseline snapshot

Date: 2026-12-22 12:5x CET | Lane: menu-e (instrument prep) | Status: SHIPPED (one-tick)
Companion to: proposals/falsification-delivery-wiring-2026-12-22.md (that memo wired the
executor; this memo pre-computes the "before" state so tomorrow's five checks are diffs,
not re-derivations).

## Why this exists

Five registry entries are due 2026-12-23 (SECTOR-PIN, CONTRACT-PIN, DEDUP-RECOV,
FALSI-WIRE, SUPPLIER-FANOUT). Each falsification claim is scoped to records appended
AFTER today's pins. But today's 07:30 digest appended five records (90-94) at 07:32 CET
(incidents.jsonl mtime 06:32:32Z) — BEFORE both the sector pin (08:1x) and the
PRE-APPEND DUP CHECK clause (08:4x). Without a recorded pre-pin baseline, tomorrow's
tick will misread pre-pin artifacts as post-pin falsifications.

## Baseline snapshot (2026-12-22 ~12:55 CET, pre-12-23-digest)

- Corpus: 94 records (canonical=94, site=94). Last append: rec 91-94 window, 07:32 CET.
- bin/validate-dataset.py findings: 16 (all sector:str across the two file copies;
  user-gated repair pending — do NOT expect the baseline to drop unless the user acts).
- Near-duplicates (advisory): 10 pairs.
- bin/dedup-probe.py --since 3: 1 advisory cluster {78,91} sim=0.70 (Mitel MiCollab
  MiVoice 12-18 <-> Mitel MiVB SVI 12-21).
- dedup-advisories.jsonl: ABSENT — expected; it materializes on the first post-pin
  re-coverage append (or by probe write; absence alone is not a failure).

## Pre-pin artifact exclusions (read before judging any check)

1. Rec 91 (Mitel MiVB SVI, sector 'communications/UC' as STRING) was appended 07:32
   CET — before the sector pin (08:1x) and before the dup-check clause (08:4x).
   Its sector:str finding is part of the 16 baseline; the {78,91} dup pair is PRE-PIN.
2. Neither {78,91} member is Swedish (countries empty on both; Mitel = Canadian vendor,
   CISA/ThaiCERT/USPA sources) — irrelevant to SUPPLIER-FANOUT scoping either way.

## Per-entry execution guide (2026-12-23, after the 07:30 digest)

Run `python3 ~/lab-archive/bin/registry-recheck.py` first (REGISTRY WATCH); then:

- SECTOR-PIN — `bin/validate-dataset.py`; count sector:str findings.
  PASS: findings for records appended AFTER 12-23 07:30 = 0. Baseline 16 may stay (or
  drop only via user repair). FALSIFIED: a new post-pin record carries sector:str.
  Do not attribute rec 91 (pre-pin).
- CONTRACT-PIN — same validate run: 0 missing-field and 0 new type issues on records
  appended after 12-23 07:30; baseline stays 16 until user repairs. FALSIFIED: any new
  missing-field/type issue on a post-pin record.
- DEDUP-RECOV — `bin/dedup-probe.py --since 3`; if a re-coverage event landed (known
  event re-appended), a dedup-advisories.jsonl line must exist within one build cycle.
  FALSIFIED: known re-coverage appended post-pin with no advisory line. NOTE: the
  {78,91} cluster will still show in --since windows tomorrow; it is pre-pin — judge
  only NEW appends (by record index/date), not this cluster.
- FALSI-WIRE — meta-check: confirm the 12-23 tick recorded registry execution and an
  outcome (resolved or deferred-with-rationale) for SECTOR-PIN/CONTRACT-PIN/DEDUP-RECOV.
  FALSIFIED: all three still PENDING at end of 12-23 with no execution record.
- SUPPLIER-FANOUT — scoped to SWEDISH records only: any NEW dup pair involving a
  Swedish record must show a supplier/'via leverantör' token in at least one member.
  FALSIFIED: a new dup pair with no supplier token and no shared-date re-report
  pattern. {78,91} does not count (pre-pin, non-Swedish).

## Definition of done (met)

- [x] Pre-pin baseline snapshot recorded with exact tool outputs.
- [x] Pre-pin artifact exclusions identified (rec 91 / {78,91} pair).
- [x] Per-entry check commands + pass/falsify criteria written for all five due entries.
- [x] Memo indexed (notebook + changelog); mirror synced.

## What would revise this memo

- User repairs sector:str records before 12-23 (baseline 16 drops; CONTRACT-PIN
  wording "stays 16 until repaired" activates).
- A 12-22 afternoon feed run appends new records (re-snapshot the baseline; the
  07:32 snapshot becomes stale — check incidents.jsonl mtime first).

## Dry-run addendum (2026-12-22 13:0x CET)

All executable check commands exercised live ONE DAY EARLY; every one reproduces the
baseline above exactly, so tomorrow's tick can treat these outputs as trusted diffs:

- registry-recheck.py: rc0, "15 pending/blocked entries, 0 due", next window 2026-12-23. OK.
- validate-dataset.py: rc0, 16 findings — lines 87-94 of BOTH file copies, all
  "field 'sector' not a list". Matches baseline 16. No missing-field/type findings.
- dedup-probe.py --since 3: rc0, single advisory cluster {78,91} sim=0.70 (Mitel pair).
  Matches baseline. merge-arithmetic line present ("would drop 1").
- dedup-advisories.jsonl: ABSENT — as the baseline predicts (materializes on first
  post-pin re-coverage append; absence alone is not a failure).
- incidents.jsonl mtime 06:32:32Z (07:32 CET) UNCHANGED since the 12:55 snapshot —
  no afternoon feed append, so the baseline snapshot is NOT stale. No re-snapshot needed.

Not dry-runnable today (event-dependent, by design): FALSI-WIRE (meta-check on the
12-23 tick's own recording behavior) and SUPPLIER-FANOUT (needs a NEW dup pair to judge).

## Timing-guard addendum (2026-12-22 14:01 CET, registry-deferral-timing-fix)

Gap found: ticks run */15 3-16h Europe/Stockholm, so on 2026-12-23 the 03:00-07:15 CET ticks would see these 5 entries DUE and (per the tick prompt's execute-THIS-tick rule) run the checks BEFORE the 07:30 digest appended anything - a vacuous pass that flips status and burns the post-digest falsification window. FIX: a DEFERRAL RULE was patched into the tick job prompt (1e13f4a17a38, jobs.json backup .bak-20261222T1301, atomic write, parse-verified): entries whose runbook scopes execution after the 07:30 digest are NOT executed/flipped before 08:00 CET; the tick records a one-line deferral instead and a later tick (>=08:00 CET) executes. This memo's 'after the 07:30 digest' scoping is now enforced, not just advisory.
