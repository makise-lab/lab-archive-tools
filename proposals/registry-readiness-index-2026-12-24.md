# Registry Readiness Index — 2026-12-24

**Goal:** one entry point for every falsification execution date. The 12-23→12-24 rehearsal series covered ALL 9 PENDING + 1 BLOCKED registry entries; this memo indexes each entry's due date, executor, prerequisite, rehearsal memo, and user-decision gate so no future execution day requires improvisation or re-derivation.

**Authority order:** `bin/prediction-registry.py` (curated table) > registry deadline_notes > this index > rehearsal memos. If they disagree, the registry wins and this memo gets an addendum.

## A. Time-gated entries (sorted by due date)

### 2027-01-01 trio — KEV-DEC, FRR-RERUN, SC-CONC
- **Executor (one command):** `python3 ~/lab-archive/bin/trio-executor.py` (timeout-hardened 2026-12-24: hung child → rc=124 TMO-tagged FAIL line, report never truncates; `--keep-going` continues past a FAIL).
- **Rehearsal:** trio-check-rehearsal-2026-12-23.md + new-year-trio-plan-2026-12-23.md; dry-run 2026-12-24 4/4 green, ALL baselines reproduced exactly (Dec KEV 51; HHI 0.0264 NOISE; SE1/up +1.10/mo).
- **Prerequisites:** none manual — KEV catalog fetched live by kev-cadence.py; FRR backfill idempotent rc0; SC-CONC reads the live corpus.
- **Expected:** KEV-DEC mechanically resolved early (Dec count already 51 = threshold met 8 d early, monotonic catalog); do NOT flip before 2027-01-01.
- **User gates:** none.

### 2027-02-01 — WIND-P1
- **Executor:** `python3 ~/lab-archive/bin/wind-coupling.py --p1` (rc 0=PASS / 1=FAIL / 2=INCONCLUSIVE; regression 16/16 vs the 12-21 memo).
- **Prerequisite (after 2027-01-31):** re-run `bin/ci-aggregates-fetch.py` AND `bin/svk-frr-backfill.py` so complete 2026-12/2027-01 rows exist on both sides (2026-12 wind row currently PARTIAL → forces INCONCLUSIVE; the tool flags it).
- **Operationalization (PROVISIONAL, literal pre-registration reading):** months Dec-2026+Jan-2027, each evaluated only if wind share >35% (non-qualifying = vacuous); zones SE1+SE2 require=ALL; down-spread ≥ +10.0 EUR-MW strict.
- **Rehearsal:** wind-p1-rehearsal-2026-12-24.md. TENSION on record: the pre-registered "winter baseline elevation" rationale is contradicted by the 12-19 seasonality result (winter = low-spread season) and by in-sample SE2 failure — the check stands as pre-registered, but interpret with the tension in mind.
- **User gate:** `wind-p1-ops-confirm` — ALL-vs-EITHER zones ambiguity (SE2 fragile side). Veto window until 2027-02-01; default stands unless user says EITHER.

### 2027-06-01 — WIND-P2 + WIND-P3 (one pass evaluates both)
- **Prerequisite (after 2027-05-31):** `python3 bin/ci-aggregates-fetch.py && python3 bin/svk-frr-backfill.py` (backfill default 12 covers the entire pinned 2026-12..2027-05 window in one pass; NEITHER fetcher is scheduled anywhere — ingestion is ad-hoc, verified 12-24, so this pass must be run manually).
- **Executor:** `python3 ~/lab-archive/bin/wind-coupling.py --p2p3` (default window 2026-12..2027-05; composite rc 2>1>0; baseline signs regression-verified: +0.650/+0.683/+0.818/−0.536 matching the 12-21 memo exactly).
- **Verdict semantics (pinned):** P2 FALSIFIED iff SE1+SE2+SE3 fd signs ALL negative (literal registry reading); otherwise CONFIRMED w/ partial-persistence note. P3 FALSIFIED iff SE4 fd sign POSITIVE, else CONFIRMED. INCONCLUSIVE rc2 if fd n<3 or any PARTIAL month.
- **Rehearsal:** wind-p2p3-rehearsal-2026-12-24.md.
- **User gate:** `wind-p2p3-fd-vs-level` — P3 judged on fd (P2-consistent, but SE4 fd baseline n.s.) or on level (SE4 baseline significant −0.613 p<.05)? Provisional = fd for both. Decide before 2027-06-01.

### 2027-07-01 — BALT-NBCC-SE (manual survey)
- **Protocol:** 4-step check pinned in balt-nbcc-se-rehearsal-2026-12-24.md (RIA, CERT.LV, Swedish MCF/DigMCF, NBCC channels).
- **Early baseline (2026-12-24 survey):** Sweden IS a documented NBCC member as of the 2026-11-30 Copenhagen constituent meeting (Swedish NCSC 2026-12-02 lists SE among the eight, "formellt etablerat"; EU project NBCC-SE 101354453 Samsik-led = funded integration instrument). Prediction expected CONFIRMED early; falsification branch already dead on the record.
- **Status discipline:** NOT flipped — early-flip preserves the 2027-H1 informative window.

### 2028-01-01 — NORD-DK-AAR (manual survey)
- **Protocol:** 4-step check pinned in nord-dk-aar-rehearsal-2026-12-24.md (Energinet/Energistyrelsen/Brs published documents).
- **Cadence verified verbatim:** BEK 260 af 6/3-2025 s86/99 annual RVA first 2026, s89/101 biannual exercises, s90 five-year plan. 5 published artifact classes exist today (public Risk-Preparedness Plan, Final RPP 2026-01-14, Redegorelse 2026, halvarsrapport, ENS vejledning).
- **Informative variable:** first cadence-attributable RVA (due 2026-03-01) publication UNCONFIRMED. Expected CONFIRMED; status NOT flipped.

## B. Event-driven entries

- **P-GAP** — `python3 ~/lab-archive/bin/inclusion-lag.py` (prints PASS/FAIL; baseline 80.3% ≤2 d, n=76, median 1 d). Re-check as the corpus grows; no fixed date.
- **CONSOL-MERGE** — BLOCKED on `dup-pair-merge-decision` (user). Check = build line "citation-index: N recs — consolidated=X thin=Y orphan=Z". Current numbers on the 106-rec corpus: full merge set = 10 advisory pairs, 94→84 arithmetic in dup-pair-merge-consolidated-2026-12-18.md addendum.

## C. Standing disciplines (do not re-derive on execution day)

1. **Registry watch first:** every tick runs `python3 ~/lab-archive/bin/registry-recheck.py`; DUE entries execute the same tick (automatable via `--run`).
2. **Deferral rule:** checks scoped to after the 07:30 digest are not executed before 08:00 CET same day (pre-digest corpus diff is vacuous).
3. **Early-flip rule:** a rehearsal may record an early baseline but does NOT flip status until the due window opens.
4. **Independence convention:** checks re-derive through fresh instrumentation where possible (registry-independence-convention-2026-12-24.md; 5 STRONG / 4 ACCEPTABLE entries audited).
5. **2027-01-01 day:** one command (`trio-executor.py`), structured report, fail-loud unless `--keep-going`.

## D. Verification (this memo)

- All 8 referenced plan/rehearsal/convention memos exist in proposals/ (ls-verified 2026-12-24 08:2x CET).
- Registry `--list` output (9 PENDING + 1 BLOCKED + 8 RESOLVED = 18 entries) matches this index entry-for-entry.
- Both user-gate threads exist in state.json open_threads (wind-p1-ops-confirm, wind-p2p3-fd-vs-level) with veto windows recorded.
- trio-executor dry-run 2026-12-24: 4/4 green rc0 (recorded in trio-executor-timeout-hardening notebook line, 06:47).

*Memo shipped by the 08:15 CET autonomy tick (menu-b synthesis, capstone of the rehearsal series). Append-only; corrections via addendum.*