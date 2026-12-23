# Quintuple outcome sheet — 2026-12-23 falsification execution (PRE-FILLED SCAFFOLD)

Date: 2026-12-22 ~16:1x CET | Lane: menu-e | Status: EXECUTED 2026-12-23 08:1x CET (5/5 PASS, 2 vacuous-eligible; preflight GATE-OPEN postpin_recs=12)
Project: quintuple-outcome-sheet (seeded + closed same tick)

## Why this exists

The runbook (falsification-runbook-12-23-2026-12-22.md) carries the checks and baselines,
but outcomes would be scattered across notebook lines and registry edits. This sheet is
the single recording surface: every entry pre-filled with its baseline and decision-impact
mapping, with blank OUTCOME fields for the executor. One file answers "what did the
quintuple prove and which decisions did it move" without re-derivation.

## Executor protocol (read first, in this order)

1. GATE: `python3 ~/lab-archive/bin/corpus-gate.py --target-date 2026-12-23`
   - rc 0 = GATE-OPEN -> judge all five below. rc 1 = GATE-CLOSED -> defer with the
     printed reason; re-check next tick (>=08:00 CET). rc 2 = error -> notebook + report.
2. Time scope: this sheet is executable only at/after 08:00 CET 12-23 (deferral rule).
3. For each entry: run the check, fill OUTCOME, apply the flip procedure (below).
4. One notebook line per entry + one summary line; update state.json atomically
   (tmp + os.replace); post the tick recap.

## Flip procedure (per entry, after judging)

- Edit the entry's "status" field in ~/lab-archive/bin/prediction-registry.py
  (curated table is authoritative): PENDING -> RESOLVED (with outcome recorded in the
  memo referenced by the entry) or keep PENDING + extend deadline_note if falsified
  requires a new window. Backup the file first (cp to .bak-<timestamp>), verify with
  `python3 ~/lab-archive/bin/prediction-registry.py` after editing.
- Falsified entries: do NOT delete the claim; record the falsifying evidence here and
  in the source memo's addendum.

## Entry sheets

### 1. SECTOR-PIN (due 2026-12-23)
- Baseline (12-22 12:55 + 13:0x dry-run): validate-dataset.py 16 findings, all
  sector:str, lines 87-94 of both file copies. Rec 91 is PRE-PIN (appended 07:32,
  pin at 08:1x) — do not attribute it.
- Check: `python3 ~/lab-archive/bin/validate-dataset.py`; count findings on records
  appended AFTER 12-23 07:30.
- PASS: 0 post-pin sector:str findings (baseline 16 may stay; drops only via user repair).
- FALSIFIED: any new post-pin record carries sector as a string.
- OUTCOME: [x] PASS - 0 sector:str on post-pin slice (recs 95-106); baseline 16 all pre-pin; pin holding
- Decision impact: feeds D2 (sector-vocabulary-decision thread) — a post-pin str
  finding means the digest prompt pin is not holding and D2's vocabulary choice must
  include a prompt-side fix; a pass confirms pin efficacy and de-risks D2 execution.

### 2. CONTRACT-PIN (due 2026-12-23)
- Baseline: same validate run — 16 findings, 0 missing-field, 0 other type issues.
- Check: same `validate-dataset.py` run; inspect post-pin records for missing-field or
  new type issues.
- PASS: 0 missing-field and 0 new type issues on post-pin records.
- FALSIFIED: any new missing-field/type issue on a post-pin record.
- OUTCOME: [x] PASS - 0 missing-field / 0 new type issues post-pin; baseline 16 unchanged (user-gated repair)
- Decision impact: validates contract-extract.py's 12/12 pinned matrix as a live
  producer-side control (delivery-chain L1). A falsification here indicts the
  prompt-validator contract itself, not just one field — escalates the
  contract-audit-gate lane from gate to repair.

### 3. DEDUP-RECOV (due 12-23)
- Baseline: dedup-probe.py --since 3 -> single cluster {78,91} sim 0.70 (Mitel,
  PRE-PIN, will still show tomorrow — judge only NEW appends). dedup-advisories.jsonl
  ABSENT (expected; absence alone is not failure).
- Check: `python3 ~/lab-archive/bin/dedup-probe.py --since 3`; if a known event was
  re-appended post-pin, a dedup-advisories.jsonl line must exist within one build cycle.
- PASS: no un-advised post-pin re-coverage (or no re-coverage event at all — vacuous
  pass is acceptable but note it as such; a vacuous pass does not burn the window
  because the corpus-gate already confirmed the digest ran).
- FALSIFIED: known re-coverage appended post-pin with no advisory line.
- OUTCOME: [x] PASS (vacuous-eligible) - no post-pin re-coverage append; all 10 advisory pairs pre-pin (idx 1-94); probe --since 3 = 0 clusters
- Decision impact: feeds D4 (dup-pair-merge-consolidation thread) — validates the
  RE-COVERAGE detector before the user approves the 10-drop merge; a pass is the
  precondition D4's addendum assumes.

### 4. FALSI-WIRE (due 12-23)
- Baseline: tick prompt REGISTRY WATCH + deferral rule probed LIVE 15:31; 15:47 tick
  recorded registry watch (0 due) — wiring already demonstrated once today.
- Check (meta): confirm the 12-23 tick recorded registry execution and an outcome
  (resolved or deferred-with-rationale) for SECTOR-PIN/CONTRACT-PIN/DEDUP-RECOV.
  `grep -c 'tick | registry' ~/lab-notebook.md` before/after is sufficient evidence.
- PASS: execution + outcome recorded for all three (or deferral-with-rationale).
- FALSIFIED: all three still PENDING at end of 12-23 with no execution record.
- OUTCOME: [x] PASS - notebook 12-23 carries deferral-with-rationale (03:0x) + execution record (08:1x); DUE empty post-flip
- Decision impact: none directly — this is the delivery-chain meta-check (L3 executor
  judging its own recording behavior). Its outcome certifies that tomorrow's OTHER
  four outcomes are trustworthy records.

### 5. SUPPLIER-FANOUT (due 12-23)
- Baseline: 12/94 supplier-mediated; {78,91} PRE-PIN and non-Swedish (excluded).
  Swedish supplier set 12-17..18: PayEx, Polisen pair + 12-18 cluster (see
  supplier-breach-clustering memo).
- Check (manual step, procedure from runbook 15:31 addendum): for any NEW advisory
  pair, grep both member titles for 'leverantör'/'supplier'/'via ' tokens + vendor-name
  check against the Swedish supplier set.
- PASS: every new dup pair involving a Swedish record shows a supplier token in at
  least one member (or no new Swedish dup pair at all).
- FALSIFIED: a new dup pair with no supplier token and no shared-date re-report pattern.
- OUTCOME: [x] PASS (vacuous-eligible) - no new post-pin dup pairs; all Swedish pairs pre-pin (2/10, 12/21, 50/69)
- Decision impact: validates the fan-out claim (RE-COVERAGE generator) that motivates
  D4's re-coverage handling; also feeds the actor-vocab D1 thread only if the pair's
  actor strings drift.

## Recording conventions

- Notebook line per entry: `<date> <time> CET | tick | registry | <ENTRY> outcome:
  <PASS|FALSIFIED|VACUOUS-PASS|DEFERRED> — <evidence one-liner> | <decision moved>`
- state.json: flip the matching active_projects next_step; append recent line.
- Discord recap: one line summarizing gate status + outcomes count.

## Definition of done (for this scaffold)

- [x] All five entries pre-filled with baseline, check, criteria, decision-impact.
- [x] Executor protocol + flip procedure written.
- [x] Indexed (notebook + changelog); mirror synced.
- [ ] (12-23) All five OUTCOME fields filled by the executor.