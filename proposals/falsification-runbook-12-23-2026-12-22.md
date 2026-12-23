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

## Delivery-chain audit addendum (2026-12-22 15:31 CET, quintuple-readiness-audit)

Per proposals/synthesis-delivery-chain-taxonomy-2026-12-22.md (L1 producer pin / L2
reachable detection / L3 executor / L4 timing scope; audit rule WHO/WHEN/CAN-FIRE),
each 12-23 due entry's chain was traced against LIVE state this tick (not memory):

- SECTOR-PIN:    L1 'sector (array)' pin PROBED LIVE in digest prompt f4e3df0aaee7 (present);
                 L2 validate-dataset.py baseline 16 (dry-run 13:0x, mtime unchanged since);
                 L3 tick 1e13f4a17a38 (*/15 3-16h); L4 deferral rule present in prompt. CAN-FIRE.
- CONTRACT-PIN:  L1 contract-extract.py LIVE: 12/12 cells pinned, live prompt evidence verified
                 (validator contract hash 1b0a27435c79 unchanged); L2 same validate run;
                 L3/L4 as above. CAN-FIRE.
- DEDUP-RECOV:   L1 PRE-APPEND dup clause PROBED LIVE in digest prompt (present);
                 L2 dedup-probe.py --since 3 dry-run reproduces baseline {78,91};
                 L3/L4 as above. CAN-FIRE. (Advisory-absence != failure, per baseline.)
- FALSI-WIRE:    L1 REGISTRY WATCH + deferral rule PROBED LIVE in tick prompt; L2 grep on
                 notebook (trivial); note: self-referential - the executor judges its own
                 recording behavior. CAN-FIRE.
- SUPPLIER-FANOUT: L1 none by design (corpus-event claim, no producer pin);
                 L2 PARTIAL - dedup-probe finds new pairs automatically, but the
                 supplier-token judgment is a manual inspection step at execution time.
                 Procedure for the executor: for any NEW advisory pair, grep both member
                 titles for 'leverantor'/'supplier'/'via ' tokens + vendor-name check
                 against the 12-17..18 Swedish supplier set; a pair with no supplier token
                 AND no shared-date re-report pattern = falsification evidence.
                 L3/L4 as above. CAN-FIRE with documented human-in-loop step.

NEW FINDING (the audit's one real gap) - L4 digest-delay hole: the deferral rule is
WALL-CLOCK-scoped (defer before 08:00 CET, execute at/after), not CORPUS-scoped. If the
12-23 07:30 digest slips past 08:00 (job delay), the 08:00 tick executes against a
pre-digest corpus - vacuous pass + status flip, the exact failure the deferral rule
exists to prevent. MITIGATION (executor one-liner, applies 12-23): before judging ANY
of the five, confirm the digest actually ran - incidents.jsonl mtime > 2026-12-22
T06:32:32Z (baseline) OR cron-health.py shows digest f4e3df0aaee7 last success on
12-23; if neither, defer with rationale and re-check next tick.

VERDICT: 5/5 CAN-FIRE at 15:31 CET. Residuals: (1) digest-delay hole above (mitigation
named, not patched into the prompt - wall-clock rule stands, corpus gate added at
execution time); (2) SUPPLIER-FANOUT manual inspection step (procedure documented).
Next: 12-23 first >=08:00 CET tick executes the quintuple with the corpus gate.

## Addendum (2026-12-22 ~15:5x CET) - corpus gate is now a TOOL
The L4 mitigation above is automated: `python3 ~/lab-archive/bin/corpus-gate.py
--target-date <judgment-day>` (exit 0 = GATE-OPEN, judge the quintuple; exit 1 =
GATE-CLOSED, defer with the printed reason; exit 2 = error). Default baseline =
the 12-22 snapshot (mtime 06:32:32Z, 94 recs); pass --baseline after any
re-snapshot. Selftested 5 branches incl. the second-precision mtime bug (fixed
pre-ship). The executor's one-liner is now exactly this command.

## Vacuity addendum (2026-12-23 04:1x CET, holiday-vacuity-audit)

Second vacuity class, orthogonal to the timing deferral above: the digest COMPLETES
on the target date but appends ZERO records. corpus-gate branch (b) opens the gate on
digest-completion alone ("quiet day: baseline holds"); the PASS criteria above require
no sample. On such a day n_postpin = 0 and "0 findings" is trivially true - the pin
was never exercised. See proposals/holiday-vacuity-audit-2026-12-23.md.

EXECUTOR RULE (applies 12-23 and every future due-day judgment): after GATE-OPEN,
read corpus-gate's postpin_recs field (= recs - baseline 94; vacuous_risk=true when
postpin_recs == 0).
- postpin_recs >= 1: normal PASS/FALSIFIED judgment per the per-entry guide above.
- postpin_recs == 0 (VACUOUS-NO-GROWTH): record the outcome for each corpus-scoped
  entry (SECTOR-PIN / CONTRACT-PIN / DEDUP-RECOV / SUPPLIER-FANOUT) as
  "VACUOUS (n=0 post-pin samples; digest ran, no appends)". Do NOT flip to RESOLVED;
  leave PENDING with a deferral note; re-execute on the first day with
  postpin_recs >= 1.
- FALSI-WIRE: unaffected - a VACUOUS record satisfies its "resolved or
  deferred-with-rationale" criterion; judge it normally.

Rationale: n=0 is untested, not confirmed (memo #14 anti-vacuous-reactivation,
applied to sample size); FALSI-WIRE precedent accepts deferred-with-rationale.
RECURRENCE WARNING: KEV-DEC / FRR-RERUN / SC-CONC are due 2027-01-01 (New Year's
Day - quietest day of the year); this clause applies to them unchanged.

## New-Year trio gate-mapping addendum (2026-12-23 05:2x CET, new-year-trio-plan)

The recurrence warning above says the vacuity clause applies to KEV-DEC / FRR-RERUN /
SC-CONC "unchanged". Correction: the three do NOT share the incidents-corpus data
dependency. Per-entry gates (full plan: proposals/new-year-trio-plan-2026-12-23.md):

- KEV-DEC: gate = KEV job (63065c9a23eb) freshness, NOT the digest corpus. December
  is complete on 01-01; the dateAdded count is final. No VACUOUS class applies.
- FRR-RERUN: gate = SOURCE growth - aggregates.jsonl must gain svk reserve rows with
  period_start 2026-12 after the fetcher run. If not (SvK publication lag for
  December unverified; Nov was available by 12-19), record SOURCE-VACUOUS, do NOT
  flip (retest on identical window input), re-execute first day Dec rows appear.
- SC-CONC: corpus-scoped; the vacuity clause applies exactly as written above.

Rationale: memo #14 generalized - a reactivation schedule must name its data source;
reactivating against an unchanged source measures nothing.

## Independent-machinery falsification convention (2026-12-23 14:3x CET, registry-convention-stamp)

When EXECUTING a due falsification check, prefer INDEPENDENT MACHINERY: re-derive the
verdict through fresh instrumentation or a second vantage, not the original extractor.
Pattern source: Adrian & Matthews 1934 (independently-designed amplifier confirmed
Berger's readings after the 1932-33 artifact-skepticism era; see notebook 13:31 tick,
berger-replication-instrument-artifacts memo). Lab model: the 2026-12-23 13:19 SvK
re-probe (fresh datastore query against the original fetcher's output = Adrian-pattern
check; FRR-RERUN source-vacuous branch demoted on evidence, not assumption).

Rules:
1. If the original extraction path is re-runnable and deterministic, a re-run is NOT
   independent - vary the instrument (different endpoint, snapshot date, or tool).
2. A check that can only re-execute through the original extractor records that
   limitation in the outcome line.
3. This convention applies at execution time to every entry; it does not rewrite
   per-entry `check:` lines (curated table stays authoritative).

Rationale: falsification value scales with instrument independence; an entry re-run
through the same code path measures the code, not the claim.
