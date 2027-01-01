#!/usr/bin/env python3
"""prediction-registry.py — falsifiable-prediction ledger for the lab archive.

Scans proposals/*.md for prediction-candidate lines (drift detection) and
prints the curated registry of known predictions with deadlines and status.

Design: curated table is authoritative (statuses hand-verified against memos);
the scanner surfaces any prediction-looking line NOT in the curated set, so a
new memo adding a prediction cannot silently escape the registry.

Read-only, stdlib only. Exit 0 always (informational); --json for machine use.

CHECK-INDEPENDENCE CONVENTION (stamped 2026-12-24, backlog #38 / Adrian pattern;
see proposals/registry-independence-convention-2026-12-24.md): when writing or
revising an entry's check line, prefer fresh raw-data re-fetch + fresh
implementation over re-running the claim-producing tool (a shared-extractor check
confirms nothing unless the metric is mechanical - count/percentile/HHI - and the
memo says why extractor bias cannot flip the verdict). Manual source surveys are
the strongest form. Pure tautology class (same tool, unchanged data) is banned.
Full two-axis audit of all PENDING entries 2026-12-24: 5 STRONG, 4 ACCEPTABLE
(shared extractor, mechanical metric), 1 WEAK-ACCEPTABLE (CONSOL-MERGE, blocked;
hand spot-check clause). No check-line rewrites needed.
"""
import glob
import json
import os
import re
import sys

PROPOSALS = os.path.expanduser("~/lab-archive/proposals")

# Curated registry — authoritative. status: PENDING | RESOLVED | BLOCKED-USER
# deadline: ISO date string or None (event-driven).
REGISTRY = [
    {
        "id": "WIND-P1",
        "statement": "Dec-2026/Jan-2027 wind share >35% months keep SE1/SE2 down-spread at or above ~+10 EUR-MW (winter baseline elevation).",
        "source": "wind-coupling-test-2026-12-21.md",
        "deadline": "2027-02-01",
        "deadline_note": "re-run after 2027-01 completes | OPERATIONALIZATION STAMPED 2026-12-24 (wind-p1-rehearsal step 3, PROVISIONAL - user veto window open until 2027-02-01): executor = single command 'python3 bin/wind-coupling.py --p1' (stdlib, read-only; regression-verified 16/16 vs the 12-21 memo table 2026-12-24). Defaults = literal pre-registration reading: months Dec-2026+Jan-2027, each evaluated only if wind share >35% (non-qualifying month = vacuous); zones SE1+SE2 require=ALL; threshold down-spread >= +10.0 EUR-MW strict. PREREQUISITE after 2027-01-31: re-run bin/ci-aggregates-fetch.py AND bin/svk-frr-backfill.py so complete 2026-12/2027-01 rows exist on BOTH sides (2026-12 wind row currently PARTIAL - tool flags it, forces INCONCLUSIVE). Open question for user (ALL-vs-EITHER zones is the ambiguous point; SE2 is the fragile side per in-sample half-falsification): see open_threads wind-p1-ops-confirm. | GATE ADOPTED 2026-12-26 (backlog #56, wind-structure-check-2026-12-26.md): executor MUST first run 'python3 bin/wind-structure-check.py' (structure-preserving regression gate, baseline pinned 16/16 cells); STRUCTURE-FLIP alarm (rc1 = sign/significance-class change vs baseline) BLOCKS verdict interpretation until adjudicated; magnitude drift = INFO only, not an alarm.",
        "check": "bin/wind-coupling.py --p1 (single command; see deadline_note)",
        "status": "PENDING",
    },
    {
        "id": "WIND-P2",
        "statement": "First-difference coupling sign (SE1/SE2/SE3 positive) persists in the 2026-12..2027-05 window; if all three flip, the 12-month result is window-specific.",
        "source": "wind-coupling-test-2026-12-21.md",
        "deadline": "2027-06-01",
        "deadline_note": "rolling window through 2027-05 | REHEARSED 2026-12-24 (wind-p2p3-rehearsal step 3, PROVISIONAL - user veto window open until 2027-06-01): executor = PREREQUISITE after 2027-05-31: 'python3 bin/ci-aggregates-fetch.py && python3 bin/svk-frr-backfill.py' (backfill default 12 covers the entire pinned window in one pass; neither fetcher is scheduled - ingestion is ad-hoc, verified 12-24), THEN single command 'python3 bin/wind-coupling.py --p2p3' (stdlib, read-only; default window 2026-12..2027-05; baseline signs regression-verified vs the 12-21 memo 12-24). Verdict semantics pinned: FALSIFIED iff SE1+SE2+SE3 fd signs ALL negative (literal 'if all three flip'); otherwise CONFIRMED w/ partial-persistence note; INCONCLUSIVE rc2 if fd n<3 or any PARTIAL month. Composite rc: 2 inconclusive > 1 falsified > 0 confirmed. Open question for user (fd-vs-level for SE4, affects P3 not P2): open_threads wind-p2p3-fd-vs-level. | GATE ADOPTED 2026-12-26 (backlog #56, wind-structure-check-2026-12-26.md): executor MUST first run 'python3 bin/wind-structure-check.py' (baseline pinned 16/16); STRUCTURE-FLIP alarm (rc1) BLOCKS verdict interpretation until adjudicated; mixed-source corpora (scb-fallback rows) are expected to shift magnitudes 0.02-0.07 without structure change - compare STRUCTURE not literals (H-fallback-drift hook: >15pp disagreement triggers source-stratified analysis).",
        "check": "bin/wind-coupling.py --p2p3 after prerequisite fetch pass (single command; see deadline_note)",
        "status": "PENDING",
    },
    {
        "id": "WIND-P3",
        "statement": "SE4 negative coupling sign persists (import-market mechanism, not a wind artifact).",
        "source": "wind-coupling-test-2026-12-21.md",
        "deadline": "2027-06-01",
        "deadline_note": "rolling window through 2027-05 | REHEARSED 2026-12-24 (wind-p2p3-rehearsal step 3, PROVISIONAL - user veto window open until 2027-06-01): same prerequisite + same single command 'python3 bin/wind-coupling.py --p2p3' as WIND-P2 (one pass evaluates both). Verdict semantics pinned PROVISIONALLY: FALSIFIED iff SE4 fd sign POSITIVE, else CONFIRMED; fd used for consistency with P2's first-difference scope even though the SE4 baseline significance was on LEVEL (-0.613 p<.05; fd -0.536 n.s.) - fd-vs-level ambiguity flagged for user (open_threads wind-p2p3-fd-vs-level); under a level reading the executor would instead compare level signs (baseline -0.613). | GATE ADOPTED 2026-12-26 (backlog #56): same wind-structure-check.py prerequisite as WIND-P2 (P3 rides the same --p2p3 pass); STRUCTURE-FLIP blocks verdict interpretation.",
        "check": "bin/wind-coupling.py --p2p3 after prerequisite fetch pass (single command; see deadline_note)",
        "status": "PENDING",
    },
    {
        "id": "KEV-DEC",
        "statement": "December 2026 KEV additions land >=51 (Dec-2026 'highest month' claim holds); if <51 the claim weakens but the YTD trend holds.",
        "source": "kev-cadence-archaeology-2026-12-19.md",
        "deadline": "2027-01-01",
        "deadline_note": "Jan 1+ with the full December catalog. REHEARSAL 2026-12-23: Dec count already 51 (threshold met 8 d early; 'highest month' holds vs Nov 44); counts monotonic -> executor expectation mechanically RESOLVED unless catalog revised; see proposals/trio-check-rehearsal-2026-12-23.md",
        "check": "bin/kev-cadence.py (single command)",
        "status": "RESOLVED",

        "result": "PASS (72 >= 51; highest-month claim holds: Dec-2026 72 vs Nov-2026 44, highest month of 2026; D-2 baseline 57 monotonic to 72 under final catalog 2026.12.30; executor 2027-01-01)",
    },
    {
        "id": "FRR-RERUN",
        "statement": "Reserve-market trend predictions re-tested with 2026-12 in the window (production fetcher picks December up automatically).",
        "source": "reserve-market-trend-test-2026-12-19.md",
        "deadline": "2027-01-01",
        "deadline_note": "after Jan 1, 2027; SOURCE-VACUOUS branch demoted 2026-12-23: datastore probe showed daily FRR observations land with ~0 d lag (mfrr 192 rows/day uniform, afrr intermittent but present every day, schedule published ahead of wall clock) - December window expected to GROW on 01-01; see trio-plan memo addendum. REHEARSAL 2026-12-23: backfill idempotent rc0 (2407->2407, 0 new, Dec incomplete as expected); trend half now TOOLIZED - bin/frr-trend.py reproduces all 12-19 memo numbers (regression-verified incl. window-month-index slope convention); see proposals/trio-check-rehearsal-2026-12-23.md",
        "check": "bin/svk-frr-backfill.py && bin/frr-trend.py (single command; frr-trend default window auto-extends to include 2026-12 once the production fetcher ingests it)",
        "status": "RESOLVED",

        "result": "PASS (December window grew: 32 new rows ingested, 2759->2791 validate 0 problems; trend re-tested with Dec in window (n=13): 12-19 directional results hold — SE1/SE2 down-asymmetry deltas remain positive (+4.62/+3.63 vs pre-Dec +5.75/+4.66, attenuated by Dec dilution of H2 mean), SE3/down aFRR premium 13/13 positive +0.70/mo, SE4/up volume growth persists (+7475 MW/mo vs memo +7676); aFRR-Dec caveat per 12-23 addendum (30-97 auctions/day); hook :64 NOT-FIRED; executor 2027-01-01)",
    },
    {
        "id": "P-GAP",
        "statement": "Absent an outage, >=80% of records enter the corpus at inclusion lag <=2 d (baseline 80.3%, n=76, median 1 d, 2026-12-21).",
        "source": "coverage-inclusion-lag-2026-12-21.md",
        "deadline": None,
        "deadline_note": "event-driven: re-check as the corpus grows (next natural window after 2027-01)",
        "check": "bin/inclusion-lag.py (single command; prints P-GAP PASS/FAIL)",
        "status": "PENDING",
    },
    {
        "id": "NORD-DK-AAR",
        "statement": "DK legal cadence (bekendtgorelse 248545 annual assessments from 2026 + biannual exercise obligation) produces >=1 PUBLISHED public exercise document or sector assessment from Energinet/Energistyrelsen by 2027-12-31; else codified cadence does not by itself restore Layer-A visibility.",
        "source": "nordic-ci-comparison-2026-12-21.md",
        "deadline": "2028-01-01",
        "deadline_note": "check after 2027 closes. REHEARSAL 2026-12-24 (early execution, see proposals/nord-dk-aar-rehearsal-2026-12-24.md): pre-deadline survey - cadence verified verbatim (BEK 260 af 6/3-2025: S86/99 annual RVA first 2026, S89/101 biannual exercises, S90 five-year plan); 5 published artifact classes already exist (public Risk-Preparedness Plan ens.dk/media/26, Final RPP 2026-01-14, Redegorelse for elforsyningsikkerhed 2026, halvarsrapport 2026, ENS exercise vejledning) BUT cadence-attributable status of the first S86/99 RVA (due 2026-03-01) UNCONFIRMED - that distinction is the informative variable. Prediction expected CONFIRMED; status NOT flipped (early-flip discipline). 2028-01-01 check = pinned 4-step protocol in memo sec.5; CONFIRMED iff >=1 published+public document attributable to the S86/99/89/101 cadence.",
        "check": "manual source check: Energinet/Energistyrelsen/Brs published documents (web survey)",
        "status": "PENDING",
    },
    {
        "id": "SC-CONC",
        "statement": "Dec-2026 second-half narrowing (record-domain HHI 0.0323 -> 0.0519, n=43/half) is real: on/after 2027-01-01 a fresh 2-week window shows record-domain HHI >= 0.05; if it reverts toward the 0.032 baseline the narrowing was noise.",
        "source": "source-concentration-audit-2026-12-21.md",
        "deadline": "2027-01-01",
        "deadline_note": "Jan 1+ with a fresh 2-week window. REHEARSAL 2026-12-23: rc0, HHI(recent-14d) 0.0264 n=105 -> NOISE verdict, REHEARSAL BASELINE ONLY (corpus is December-concentrated; on 01-01 the trailing window will contain mostly post-baseline records if the digest keeps appending - the trio-plan vacuity clause >=1 post-baseline record governs)",
        "check": "bin/source-concentration.py --recent-days 14 (prints SC-CONC verdict)",
        "status": "RESOLVED",

        "result": "NOISE (HHI 0.0204 reverts toward 0.032 baseline; second-half narrowing was noise; corpus gate satisfied 79+ post-baseline records in window at 12-31 resweep; falsification PRE-SIGNALLED by 12-25 preflight 0.0231 + D-2 sweep 0.0194 + 12-31 resweep 0.0190, recorded as such per runbook; D-2 baseline 0.0194 recorded; executor 2027-01-01)",
    },
    {
        "id": "CONSOL-MERGE",
        "statement": "After dup-pair-merge execution: citation-index consolidated count rises, orphan count falls.",
        "source": "synthesis-consolidation-memory-economy-2026-12-19.md",
        "deadline": None,
        "deadline_note": "event-driven: next build after merge execution",
        "check": "build line 'citation-index: N recs - consolidated=X thin=Y orphan=Z'",
        "status": "BLOCKED-USER",
        "blocked_on": "dup-pair-merge-decision open thread",
    },
    {
        "id": "CONSOL-CHAIN",
        "statement": "Lab continuity lives in the replayable artifact chain (notebook + state.json + registry + memos + tools), not in any single consolidated document; a coldread-probe failure classifying as 'memo layer carries information the artifact chain does not' falsifies the CLS mapping's direction.",
        "source": "consolidation-synthesis-2026-12-25.md",
        "deadline": None,
        "deadline_note": "event-driven: re-check on any future coldread-probe FAIL; record the failure-class judgment in the notebook at execution time (convention ACCEPTABLE per registry-independence-convention rule 2: mechanical rc metric, probe independent of the memo it probes)",
        "check": "bin/coldread-probe.py (single command; rc0 = chain holds)",
        "status": "PENDING",
    },
    # Added 2027-01-01 14:3x CET (swedish-recount step-2): H21-2 post-merge residual.
    # The pre-merge recount (state/swedish-recount-2027-01-01.json, n=209) found 33
    # distinct events vs the ~31 estimate and 42.4% supplier-mediated (H21-1 holds),
    # but that recount is SELF-REFERENTIAL for H21-2: it used the title/family
    # clustering the hook itself tests. The literal hook form needs merge execution
    # (stable ids as an independent mechanical anchor). Spec:
    # proposals/swedish-recount-h21-2-residual-2027-01-01.md
    {
        "id": "H21-2-POSTMERGE",
        "statement": "After dup-pair-merge execution + stable-id backfill, a recount of memo#21 SE events anchored on stable record ids (NOT title clustering) yields a distinct-event count above 40 (the ~31 estimate low by >30%) -> the clustering method is unreliable and future censuses must wait for stable record ids (hook H21-2, swedish-ci-posture-2026-12-27.md:73, literal form).",
        "source": "swedish-ci-posture-2026-12-27.md",
        "deadline": None,
        "deadline_note": "event-driven: next build after dup-pair-merge execution + bin/stable-id-backfill.py (pre-staged by decision-chain-prestage); pre-merge evidence 2027-01-01: 33 events n=209 (self-referential anchor), predicted NOT-FIRED (merge collapses rows within events, event count structurally merge-invariant)",
        "check": "recount SE events on post-merge corpus with stable-id grouping as anchor (fresh implementation per registry-independence convention: id-anchored grouping, not the title-similarity extractor); FIRE if distinct events > 40; record verdict in memo#21 addendum + hook-verdicts :73 flip",
        "status": "BLOCKED-USER",
        "blocked_on": "dup-pair-merge-decision open thread (user decision; option 1 recommended)",
    },
    # Resolved ledger (kept for completeness; append-only philosophy).
    {
        "id": "SNAP-PREMIUM",
        "statement": "Nov-2026 snapshot: 'aFRR premium positive in every comparable cell'.",
        "source": "reserve-market-trend-test-2026-12-19.md",
        "deadline": None,
        "deadline_note": "resolved 12-month window",
        "check": "trend test result 1",
        "status": "RESOLVED",
        "result": "FALSIFIED (SE1/down negative 11/12 months; Nov +3.19 was a snapshot artifact)",
    },
    {
        "id": "SNAP-ASYM",
        "statement": "Nov-2026 snapshot: 'SE1/SE2 down-asymmetry deepens with VRE growth'.",
        "source": "reserve-market-trend-test-2026-12-19.md",
        "deadline": None,
        "deadline_note": "resolved 12-month window",
        "check": "trend test result 2",
        "status": "RESOLVED",
        "result": "CONFIRMED (H1->H2 spread +5.75/+4.66 EUR-MW)",
    },
    {
        "id": "NOTE-ORPHAN",
        "statement": "Note-layer synthesis memos #5-#13: each memo's cluster entries leave their citation tier.",
        "source": "note-layer-citation-index-2026-12-19.md (+ memo addenda)",
        "deadline": None,
        "deadline_note": "verified same-tick per memo",
        "check": "note-citation-index tier counts",
        "status": "RESOLVED",
        "result": "orphans 38->0 across memos #5-#13 + residual-single-closure; 2 documented false-negative/df artifacts",
    },
    {
        "id": "SECTOR-PIN",
        "statement": "After the Step-2b prompt pin (sector (array), 2026-12-22 08:1x CET), every newly appended digest record carries sector as a list; any new sector:str record falsifies the pin (validate DRIFT rises above the 16-findings 8x2 baseline).",
        "source": "sector-type-interface-fix-2026-12-22.md",
        "deadline": "2026-12-23",
        "deadline_note": "12-23 07:30 digest is the first post-pin run",
        "check": "bin/validate-dataset.py findings vs baseline 16; any rise = new str-sector records",
        "status": "RESOLVED",

        "result": "PASS (0 sector:str on post-pin recs 95-106; baseline 16 all pre-pin lines 87-94; pin holding, D2 de-risked)",
    },
    {
        "id": "CONTRACT-PIN",
        "statement": "After the contract-audit prompt pins (title (string), cve_ids CVE-YYYY-NNNNN shape, omit-clause reworded to empty-array convention, 2026-12-22 09:1x CET), every newly appended digest record carries 0 missing-field and 0 new type issues; validate baseline stays 16 (sector-str x2 files, user-gated) until repaired.",
        "source": "prompt-validator-contract-audit-2026-12-22.md",
        "deadline": "2026-12-23",
        "deadline_note": "12-23 07:30 digest is the first post-pin run (rides the SECTOR-PIN watch)",
        "check": "bin/validate-dataset.py: 0 missing-field issues ever; type-issue count vs baseline 16",
        "status": "RESOLVED",

        "result": "PASS (0 missing-field / 0 new type issues on post-pin recs; baseline 16 unchanged, user-gated repair pending)",
    },
    {
        "id": "BALT-NBCC-SE",
        "statement": "Sweden joins the Nordic-Baltic Cyber Consortium (NBCC) by 2027-07-01; if not, a Nordic-Baltic exclusion line exists that the four-orders thesis never predicted.",
        "source": "baltic-ci-comparison-2026-12-21.md",
        "deadline": "2027-07-01",
        "deadline_note": "NBCC 48-month clock (to ~Jan-2030); 2027-H1 membership decision is the informative window. REHEARSAL 2026-12-24 (early execution, see proposals/balt-nbcc-se-rehearsal-2026-12-24.md): survey run pre-deadline - Sweden IS a documented NBCC member as of 2026-11-30 constituent meeting (Swedish NCSC 2026-12-02 lists SE among the eight; RIA/CERT.LV baseline 2025-12 = seven countries, SE 'expected later'; EU project NBCC-SE 101354453 = funded integration instrument). Prediction expected CONFIRMED; falsification branch already dead on the record. Status NOT flipped (early-flip discipline: 2027-H1 window stays informative). 2027-07-01 check = verify CONTINUED membership per pinned 4-step protocol in the memo (ncsc.se/ria.ee/cert.lv/samsik.dk/EU-portal survey + NBCC-SE progress + no withdrawal announcement); CONFIRMED iff Sweden listed in >=2 independent member-country sources.",
        "check": "manual source check: RIA, CERT.LV, Swedish MCF/DigMCF, NBCC channels (member-list/announcement survey)",
        "status": "PENDING",
    },
    {
        "id": "DEDUP-RECOV",
        "statement": "After the PRE-APPEND DUP CHECK clause (digest prompt, 2026-12-22 08:4x CET), any digest re-coverage append (event already in corpus) must produce a dedup-advisories.jsonl line within one build cycle; if a known re-coverage lands unflagged, the clause or the probe threshold is wrong.",
        "source": "dedup-at-ingest-2026-12-22.md",
        "deadline": "2026-12-23",
        "deadline_note": "12-23 07:30 digest is the first post-pin run; falsification fires only if a re-coverage event actually lands",
        "check": "bin/dedup-probe.py --since 3 (advisory); dedup-advisories.jsonl line after any re-coverage append",
        "status": "RESOLVED",

        "result": "PASS (no post-pin re-coverage append; all 10 advisory pairs pre-pin idx 1-94; advisories file absent = not-a-failure per runbook)",
    },
    {
        "id": "FALSI-WIRE",
        "statement": "The REGISTRY WATCH instruction (tick prompt, 2026-12-22) makes due-date entries execute: on 2026-12-23 (after the 07:30 digest) a tick records registry-recheck execution and an outcome (resolved or deferred-with-rationale) for SECTOR-PIN/CONTRACT-PIN/DEDUP-RECOV; if all three are still PENDING at end of 12-23 with no execution record, the wiring failed.",
        "source": "falsification-delivery-wiring-2026-12-22.md",
        "deadline": "2026-12-23",
        "deadline_note": "first post-digest tick ~07:45-08:00 on 12-23; checks ride the same tick",
        "check": "grep '2026-12-23' lab-notebook.md for registry-recheck/SECTOR-PIN/CONTRACT-PIN/DEDUP-RECOV lines; registry-recheck DUE section empty by 12-24",
        "status": "RESOLVED",

        "result": "PASS (12-23 notebook carries 03:0x deferral-with-rationale + 08:1x execution record for all 5; DUE section empty post-flip)",
    },
    {
        "id": "SUPPLIER-FANOUT",
        "statement": "Supplier fan-out drives the RE-COVERAGE duplication class: in the next digest batch, any new duplicate pair involving a Swedish record shows a supplier/'via leverantör' token in at least one member; a new duplicate pair with no supplier token and no shared-date re-report pattern falsifies the claim.",
        "source": "supplier-breach-clustering-2026-12-22.md",
        "deadline": "2026-12-23",
        "deadline_note": "12-23 07:30 digest is the next ingestion event; fires only if a new dup pair lands",
        "check": "bin/dedup-probe.py --since 3 on new records; inspect any new advisory pair for supplier tokens",
        "status": "RESOLVED",

        "result": "PASS (no new post-pin dup pairs; all Swedish pairs pre-pin: Sundsvall 2/10, Karlskoga 12/21, Polisen 50/69)",
    },
    {
        "id": "R1C-RECHECK",
        "statement": "After the pipe-in-what sanitizer shipped (2026-12-28 14:16 CET), the pipe-in-what class in the R1 notebook-append refusal census sits at ~0; a recurrence at the ~2027-01-04 recheck falsifies 'the convention is structural' - the class returns only via sanitizer bypass (raw shell append), which notebook-lint BYPASS-SUSPECTED then owns.",
        "source": "r1-inversion-recheck memo#31 addendum-3 (F2) + pipe-in-what-sanitizer residual",
        "deadline": "2027-01-04",
        "deadline_note": "~7d post-ship, matching the weekly R1 census cadence; shared residual across pipe-in-what-sanitizer + r1r3-respec projects. WIRED 2026-12-28 15:2x CET by residual-trigger-audit step 2: this was the single dated PROSE-ONLY obligation found by the step-1 audit (scratch/residual-audit.py). Baseline taxonomy: state/r1-inversion-recheck.json (9/11 notebook-append FAILs were pipe-in-what pre-sanitizer).",
        "check": "manual: classify R1 notebook-append refusal/WARN rows in state/alarm-ledger.jsonl dated after 2026-12-28T13:16Z against the state/r1-inversion-recheck.json taxonomy; expectation pipe-in-what class == 0 (WARN sanitizer-repair rows are OK - visible repairs, not refusals)",
        "status": "PENDING",
    },
    {
        "id": "HOOK-AGING",
        "statement": "Hook fleet age >=30d makes lifecycle-aging measurable: re-run bin/hook-lifecycle-census.py at the 2027-01-20 window; at n=10 shape did NOT discriminate outcome (S2 MONITOR, 2026-12-27); if the aged fleet still shows no shape-vs-outcome discrimination, retire the shape taxonomy as a predictive device (keep descriptive only, per backlog #62).",
        "source": "hook-lifecycle-behavior-audit step2 (2026-12-27) + idea_backlog #62; wired 2026-12-30 by sidecar-open-residual-adjudication - the dated residual lived only in backlog prose (residual-trigger-audit 12-28 scanned active_projects, not idea_backlog)",
        "deadline": "2027-01-20",
        "deadline_note": "fleet >=30d from the 12-2x memo seeds; earliest measurable aging window",
        "check": "python3 bin/hook-lifecycle-census.py --today 2027-01-20 (or later); compare B_aging spreads + resolved-shape discrimination vs the 2026-12-27 UNMEASURABLE baseline (state/hook-lifecycle-census.json); adjudicate S2 retirement per backlog #62",
        "status": "PENDING",
    },
    {
        "id": "SRC-TOPO-DUP",
        "statement": "Any FUTURE upstream-class duplication (KEV-style re-listing) will show a shared source domain; any RE-COVERAGE pair will not. EXECUTED 2026-12-29 via source-topology-refresh (new-window idx94-174 adjudication): PREFILTER VERDICT same-date+shared-domain SURVIVES at scale for the upstream class, CVE-overlap channel arbitrates. Registered retroactively 2026-12-30 by scanner-noise-adjudication - the prediction lived in the memo only (bare '## Falsifiable' heading escaped the scanner phrase patterns); same registration-gap class as the 12-22 dedup-at-ingest escape.",
        "source": "proposals/source-topology-census-2026-12-22.md:48; execution evidence state/source-topology-refresh-step2.json + notebook 2026-12-29 10:31 CET",
        "deadline": "2026-12-29",
        "deadline_note": "event-driven ('next digest batch that appends new recs'); executed 12-29 at n=175",
        "check": "python3 bin/prediction-registry.py --json | python3 -c 'import json,sys; d=json.load(sys.stdin); print([e for e in d[\"registry\"] if e[\"id\"]==\"SRC-TOPO-DUP\"])' - must show RESOLVED",
        "status": "RESOLVED",
    },
]

# Scanner: prediction-candidate line patterns.
PATTERNS = [
    re.compile(r"^\s*-\s*P\d+:"),                       # P1: ... bullet
    re.compile(r"pre-registered", re.I),
    re.compile(r"falsifiable prediction", re.I),
    re.compile(r"re-check Jan|recheck|re-run after|after Jan 1", re.I),
    # Added 2026-12-22 falsification-coverage-audit: the dedup memo's bare
    # '## Falsifiable' heading / 'Falsifiable:' line escaped 'falsifiable
    # prediction'. Catch the section-header and inline-label classes too.
    re.compile(r"^\s*#+\s*\**falsifiable\**\s*$", re.I | re.M),
    re.compile(r"^\s*\**falsifiable\**\s*:", re.I),
]
# Lines already represented by the curated set (source file must match).
CURATED_SOURCES = {e["source"] for e in REGISTRY}

# --- Benign demotion layer (2026-12-30, scanner-noise-adjudication step-2) ---
# The 15:0x census (state/scanner-noise-adjudication-step1.json) adjudicated
# all 52 uncurated hits: 19 TOOL-MENTION + 12 PROSE-MENTION + 3 HEADING-ECHO
# benign; 18 genuine kept visible (13 RESOLVED-IN-MEMO regression set, 2
# REGISTERED-SUCCESSOR, 2 HOOK-COVERED, 1 EXECUTED-UNREGISTERED->SRC-TOPO-DUP).
# Demoted hits are COUNTED AND PRINTED SEPARATELY, never silently dropped.
# Rule 1 (generic): tool-name mentions demote ONLY non-prediction-form lines;
# strict forms (- P#: bullet, ## heading, Falsifiable: label) stay visible so
# the 12-22 bare-heading escape class keeps firing even when a tool is named.
TOOL_MENTION = re.compile(
    r"registry[- ]?recheck|prediction[- ]registry|cron[- ]health|"
    r"hook[- ]verdicts|dedup[- ]probe|falsification[- ]board|"
    r"hook-inventory|binder-refresh|[A-Za-z0-9_-]+\.py\b", re.I)
STRICT_FORM = re.compile(
    r"^\s*-?\s*\**P\d+\s*:|^\s*#+|^\s*\**falsifiable\**\s*:", re.I)
# Rule 2 (exact): (basename, stripped-line prefix 60) pairs adjudicated
# PROSE-MENTION / HEADING-ECHO in the census. Keyed on text prefix, not line
# number: a memo edit makes a stale entry fail visibly (the hit resurfaces).
BENIGN_LINES = {
    ("baltic-ci-posture-2026-12-21.md", "for any new falsifiable prediction."),  # PROSE-MENTION :63
    ("berger-replication-instrument-artifacts-2026-12-23.md", "Adrian & Matthews confirmed through their *own* amplifier ch"),  # PROSE-MENTION :23
    ("contract-source-2026-12-22.md", "## Falsifiable"),  # HEADING-ECHO :47
    ("dedup-paraphrase-recall-2026-12-24.md", "- IDF-weighted containment (the pre-registered candidate) is"),  # PROSE-MENTION :35
    ("digest-source-join-2026-12-21.md", "None required. Optional: re-run after each month completes f"),  # PROSE-MENTION :44
    ("drift-trajectory-archaeology-2026-12-29.md", "## 4. Pre-registered prediction (step 1, F3 of step-1) and b"),  # HEADING-ECHO :25
    ("falsification-coverage-audit-2026-12-22.md", "require the phrase \"falsifiable prediction\"; the dedup memo "),  # PROSE-MENTION :11
    ("registry-readiness-index-2026-12-24.md", "- **Rehearsal:** wind-p1-rehearsal-2026-12-24.md. TENSION on"),  # PROSE-MENTION :20
    ("registry-recheck-runbook-2026-12-21.md", "# registry-recheck-runbook \u2014 2026-12-21"),  # HEADING-ECHO :1
    ("supplier-fanout-rescan-2026-12-25.md", "clusters (the 12-22 memo's falsifiable prediction direction:"),  # PROSE-MENTION :6
    ("synthesis-delivery-chain-taxonomy-2026-12-22.md", "required the literal phrase 'falsifiable prediction', so bar"),  # PROSE-MENTION :32
    ("synthesis-delivery-chain-taxonomy-2026-12-22.md", "or count). The pre-11:47 registry was a CS-without-US schedu"),  # PROSE-MENTION :83
    ("synthesis-fence-theorem-enforcement-2026-12-22.md", "\"orphans 0\" assertion without a recheck cadence is an unfals"),  # PROSE-MENTION :76
    ("tick-telemetry-2026-12-22.md", "self-contained, menu-e class. Telemetry should be re-run aft"),  # PROSE-MENTION :57
    ("year-end-lab-retrospective-2026-12-24.md", "- The window is a program set, not 51 one-offs. Grouping (de"),  # PROSE-MENTION :79
}


def scan():
    """Return (hits, demoted): prediction-candidate (file, lineno, line)
    triples, split into signal hits and benign-demoted hits."""
    hits, demoted = [], []
    for path in sorted(glob.glob(os.path.join(PROPOSALS, "*.md"))):
        base = os.path.basename(path)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                for i, line in enumerate(f, 1):
                    if any(p.search(line) for p in PATTERNS):
                        s = line.strip()
                        if ((base, s[:60]) in BENIGN_LINES
                                or (TOOL_MENTION.search(s)
                                    and not STRICT_FORM.search(s))):
                            demoted.append((base, i, s[:160]))
                        else:
                            hits.append((base, i, s[:160]))
        except OSError:
            pass
    return hits, demoted


def main():
    as_json = "--json" in sys.argv
    hits, demoted = scan()
    # Drift detection: hits in files NOT covered by the curated registry.
    uncurated = [h for h in hits if h[0] not in CURATED_SOURCES]
    demoted_uncurated = [h for h in demoted if h[0] not in CURATED_SOURCES]
    pending = [e for e in REGISTRY if e["status"] == "PENDING"]
    blocked = [e for e in REGISTRY if e["status"] == "BLOCKED-USER"]

    if as_json:
        print(json.dumps({
            "registry": REGISTRY,
            "scanner_hits": len(hits),
            "benign_demoted": len(demoted),
            "uncurated_hits": [{"file": f, "line": i, "text": t} for f, i, t in uncurated],
            "benign_demoted_uncurated": [{"file": f, "line": i, "text": t} for f, i, t in demoted_uncurated],
        }, indent=1))
        return 0

    print("prediction-registry: %d entries (%d PENDING, %d BLOCKED-USER, %d RESOLVED)"
          % (len(REGISTRY), len(pending), len(blocked),
             len(REGISTRY) - len(pending) - len(blocked)))
    print()
    print("== PENDING / BLOCKED ==")
    for e in pending + blocked:
        dl = e["deadline"] or "(event)"
        extra = (" [blocked: %s]" % e["blocked_on"]) if e.get("blocked_on") else ""
        print(" %-13s due %s%s" % (e["id"], dl, extra))
        print("   %s" % e["statement"])
        print("   check: %s | src: %s" % (e["check"], e["source"]))
    print()
    print("== RESOLVED (ledger) ==")
    for e in REGISTRY:
        if e["status"] == "RESOLVED":
            print(" %-13s %s" % (e["id"], e.get("result", "")))
    print()
    print("scanner: %d prediction-candidate lines in proposals/; %d in files outside the curated registry"
          " (+%d benign-demoted, census 2026-12-30)"
          % (len(hits), len(uncurated), len(demoted_uncurated)))
    for f, i, t in uncurated[:10]:
        print("  DRIFT? %s:%d %s" % (f, i, t))
    if len(uncurated) > 10:
        print("  ... and %d more" % (len(uncurated) - 10))
    return 0


if __name__ == "__main__":
    sys.exit(main())