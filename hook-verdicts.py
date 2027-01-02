#!/usr/bin/env python3
"""hook-verdicts.py — step 3 of hook-registry-census.

Condition-level adjudication of every falsification hook extracted by
hook-inventory.py (step 1). The curated VERDICTS table below is AUTHORITATIVE
(same convention as prediction-registry.py): each inventory item gets a status,
an extracted condition (observable event + window + verdict rule), a `live`
flag (is it still awaiting a falsification event?), and a note.

This tool:
  1. loads state/hook-inventory.json (step-1 extraction)
  2. joins it with the curated VERDICTS table
  3. cross-checks coverage both directions (inventory item without verdict,
     verdict without inventory item) and reports any drift
  4. writes state/hook-verdicts.json (atomic: tmp + os.replace)
  5. prints a summary: counts by status, the LIVE-hook list (answers "which
     falsification hooks are still live?" in one command), and any
     extraction-coverage findings.

Status vocabulary:
  FIRED            - falsification condition observed; resolved
  FIRED-PARTIAL    - section with multiple hooks; >=1 sub-hook fired
  FIRED-ADJACENT   - adjacent (not exact) form of the condition observed
  NOT-FIRED        - checked, condition did not occur; closed
  PENDING          - condition not yet observed; still live
  PENDING-UNPINNED - hook's precondition (a pin/convention) never satisfied
  SUPERSEDED       - preliminary form replaced by a later final form
  EXTRACTION-FP    - not a self-contained hook (fragment/heading/index/DoD ref)

Exit codes: 0 = coverage complete (every item has a verdict, no orphans),
            1 = coverage drift detected (items missing verdicts / orphan verdicts),
            2 = inventory file missing.
"""
import json
import os
import sys
from datetime import datetime, timezone

STATE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "state")
INV_PATH = os.path.join(STATE_DIR, "hook-inventory.json")
OUT_PATH = os.path.join(STATE_DIR, "hook-verdicts.json")

# ---------------------------------------------------------------------------
# CURATED VERDICT TABLE (authoritative). Keyed by "<file>:<line>".
# status, condition (observable event + window + verdict rule), live, note.
# ---------------------------------------------------------------------------
VERDICTS = {
    # --- actor-vocab-drift ---
    "actor-vocab-drift-2026-12-22.md:30": dict(
        status="PENDING-UNPINNED", live=True,
        condition="IF digest prompt pins Option-C actor convention (precondition) THEN any subsequent actor-bearing append carrying a victim/vendor/observer string falsifies the pin; fix lane escalates to a post-append normalize hook.",
        note="Precondition false: the full Option-C convention (actors = adversarial party only) was never pinned (lives only in the memo). NOTE-REFRESH 2027-01-01 11:2x CET: prior claim 'prompt still reads actors (array, may be empty)' was STALE (decaying-inherited-trace class, memo#73 H73-1) - prompt f4e3df0aaee7 now reads 'actors (array, may be empty; canonical names - fold spelling variants of the same actor, e.g. the ARTEX family to ARTEX, keeping descriptors in title/summary)' = partial pin (canonical folding only, NOT adversarial-only). MEASURED at n=209: 41/52 (79%) actor-bearing appends since 12-23 carry non-adversarial strings (vendors/observers/agencies/CISOs); 6 carry inline role qualifiers ('(observer)', '(vendor)', '(telemetry)', '(disclosure)', '(CISO)', '(subcontractor)') = de facto inline role-tagging direction (Option-B-like) emerging WITHOUT a schema change - feeds the actor-normalization-decision open thread. Strict-form precondition still false; hook cannot fire until the adversarial-only pin lands. Open user thread."),

    # --- actor-vocab-drift STEP2 memo (2026-12-26 09:4x backfill) ---
    "actor-vocab-drift-2026-12-26.md:60": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'estimate - the falsification hook below is the real test.'",
        note="Caveats-section fragment pointing at the hooks below; not self-contained. Real hooks live at :70 and :74."),
    "actor-vocab-drift-2026-12-26.md:70": dict(
        status="NOT-FIRED", live=False,
        condition="Re-run bin/actor-vocab-drift.py at >= 172 records; if heaps_beta_full < 0.7 or a clear plateau appears in the window table, the no-saturation reading is FALSIFIED and the decay argument for R1 loses its quantitative leg.",
        note="Shipped 09:4x CET 12-26 with the STEP2 synthesis memo. TESTED 2026-12-29 ~08:50 CET at n=175 (digest crossed the 172 gate): heaps_beta_full=1.0489 (>=0.7) and no window plateau (readiness check_A SURVIVES) -> NOT-FIRED; no-saturation reading survives; memo#44 H44-1 pre-registered prediction (SURVIVE at crossing) confirmed. RE-TESTED 2027-01-01 11:1x CET at n=209: corpus-172-readiness emitted PLATEAU-SIGNAL from the raw-count test, adjudicated WINDOW-TRUNCATION ARTIFACT (actor-vocab-drift.py final window min(start+w,n-1) = 9 recs at corpus edge vs 20-21 elsewhere; rate-normalized 0.333/rec = 81% of prior mean 0.413/rec, above the 50% falsification bar; beta 1.2279 >= 0.7 holds). Tool fixed same tick: check_a now rate-normalizes window sizes (corpus-172-readiness.py 11:0x patch); 3-path dogfood (live SURVIVES / synthetic full-size flat tail PLATEAU-SIGNAL fires / synthetic uniform silent). Hook stays NOT-FIRED.",),
    "actor-vocab-drift-2026-12-26.md:74": dict(
        status="NOT-FIRED", live=False,
        condition="If a corpus re-run at >= 172 records fails to reproduce the 49-distinct baseline on the first 142 records, the arrival-order axis is fragile and every number in the memo must be re-derived.",
        note="Instrument-stability hook; fires only if append-only history changed under the instrument. TESTED 2026-12-29 at n=175: first142_distinct=49 reproduces the 49-distinct baseline exactly (readiness check_B SURVIVES) -> NOT-FIRED; arrival-order axis not fragile.",),

    # --- alarm-ledger-instrument (section A/B/C + fragments) ---
    "alarm-ledger-instrument-2026-12-25.md:76": dict(
        status="FIRED-PARTIAL", live=False,
        condition="A: any gate printing WARN/FAIL with NO ledger line for the same build falsifies wiring. B: ledger gate-count diverging from the gate-existence matrix falsifies inventory. C: a ledger-based census disagreeing with a notebook-regex census falsifies one method; adjudicate before trusting either.",
        note="Closeout 14:04 CET: A (--gaps) ran clean, B (gate matrix) no-vanish PASS. C fired: alarm-census-crosscheck (12:16) found 5/6 structural + 1 GENUINE divergence (validate DRIFT-16-findings never narrated), adjudicated in favour of the ledger. Section composite FIRED-PARTIAL (only sub-hook C fired)."),
    "alarm-ledger-instrument-2026-12-25.md:48": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'its cross-check (falsification hook C below).'",
        note="Prose fragment referencing hook C; not self-contained. Real hooks live at :76 (section) and the crosscheck instrument."),
    "alarm-ledger-instrument-2026-12-25.md:103": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'twin works on real pathology... Falsification hook A check deferred to the'",
        note="Fragment deferring hook A; not a standalone condition."),
    "alarm-ledger-instrument-2026-12-25.md:124": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) '--gaps (falsification hook A:'",
        note="Fragment; hook A lives at :76."),
    "alarm-ledger-instrument-2026-12-25.md:131": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'then hook-C cross-check vs any future census. Falsification hook A'",
        note="Fragment; hooks live at :76."),

    # --- alarm-yield-census ---
    "alarm-yield-census-2026-12-25.md:14": dict(
        status="NOT-FIRED", live=False,
        condition="IF Step 2 finds yield ~= 100% for every gate THEN the alarm set is uniformly informative.",
        note="Measured yield 54% (13/24), NOT ~100% -> antecedent false, hypothesis resolved against. Closed."),
    "alarm-yield-census-2026-12-25.md:122": dict(
        status="FIRED-PARTIAL", live=False,
        condition="DoD falsification hook: any gate-family at raw yield 0.00 partially falsifies the DoD.",
        note="5 gate-families at raw yield 0.00; recorded in memo close-out. Fired (partial)."),
    "alarm-yield-census-2026-12-25.md:147": dict(
        status="FIRED", live=False,
        condition="Refined hook: watch for a rung-3 check that is permanently self-satisfying (the failure mode to watch).",
        note="FIRED: the SELF-REFERENCE FP class is the confirmed instance - 6/7 FA alarm lines are instruments tripping on the lab's own output (alarm-yield close-out). Rung-3 self-satisfaction observed."),
    "alarm-yield-census-2026-12-25.md:152": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'Falsification hooks: (a) \"yield ~= 100% for every gate\" -'",
        note="Restatement of hook (a) already tracked at :14. Duplicate fragment."),

    # --- baseline-clobber-guard ---
    "baseline-clobber-guard-2026-12-25.md:38": dict(
        status="PENDING", live=True,
        condition="A future live-baseline ROSE with cause 'fixture contamination' falsifies the write-site layer.",
        note="Split out of heading-only :37 by hook-inventory hardening (backlog #50, 16:05 CET). Guard shipped 14:18 CET AFTER the #2 clobber (13:00 build, fixture run 12:31:43Z). No post-guard fixture-contamination ROSE observed. Live."),
    "baseline-clobber-guard-2026-12-25.md:40": dict(
        status="PENDING", live=True,
        condition="A caller broken by verdict 'guard' (expects a baseline write from a fixture scan) falsifies the non-fatal design.",
        note="Split out of heading-only :37 by hook-inventory hardening (backlog #50). No post-guard caller breakage observed. Live."),
    "baseline-clobber-guard-2026-12-25.md:42": dict(
        status="PENDING", live=True,
        condition="The stamp compare uses Path.resolve(); a symlinked notebook path that resolves differently false-positives the provenance check.",
        note="Split out of heading-only :37 by hook-inventory hardening (backlog #50). No symlink false-positive observed. Live."),

    # --- consolidation-synthesis ---
    "consolidation-synthesis-2026-12-25.md:9": dict(
        status="EXTRACTION-FP", live=False,
        condition="(DoD line) 'Definition of done: final memo shipped + mirror gh-api verified + falsification hook'",
        note="DoD reference, not the hook itself."),
    "consolidation-synthesis-2026-12-25.md:64": dict(
        status="SUPERSEDED", live=False,
        condition="(preliminary) a future cold-read failure that a single-memo ... [replaced by FINAL at :126]",
        note="Preliminary form superseded by the FINAL hook at :126 (registered CONSOL-CHAIN)."),
    "consolidation-synthesis-2026-12-25.md:119": dict(
        status="EXTRACTION-FP", live=False,
        condition="(heading) '## Step 2 - FINAL prediction + falsification hook'",
        note="Section heading; the hook is at :126."),
    "consolidation-synthesis-2026-12-25.md:126": dict(
        status="PENDING", live=True,
        condition="A future coldread-probe failure whose root cause classifies as 'the memo layer carries information the artifact chain does not' falsifies the mapping's direction.",
        note="Registered as CONSOL-CHAIN (event-driven) in prediction-registry.py; check = bin/coldread-probe.py (rc0 = chain holds). Not yet due; blocked on event."),

    # --- default-credential-longtail ---
    "default-credential-longtail-2026-12-18.md:83": dict(
        status="PENDING", live=True,
        condition="Any future digest record dedicated to a default-credential or IoT-edge compromise closes the gap and re-opens this lane.",
        note="Corpus check 15:5x CET: 132 recs, 0 default-credential / IoT-edge hits (post-12-18 and overall). Condition not observed; lane stays closed. Live."),

    # --- gate-coverage-map ---
    "gate-coverage-map-2026-12-24.md:63": dict(
        status="EXTRACTION-FP", live=False,
        condition="(pointer) 'detectors (lint OTHER, state-lint) - falsification hooks recorded 12:47/13:16.'",
        note="Pointer sentence, not a hook."),
    "gate-coverage-map-2026-12-24.md:116": dict(
        status="PENDING", live=True,
        condition="Row C re-open trigger: a 3rd post-adoption state shape defect (contract-hole escalation, per the 13:16 hook) re-opens the decision.",
        note="The 14:04 raw unvalidated write left 3 contract defects (2x next_step None, backlog int-id vs str-contract) that state-write validate REFUSED. Candidate trigger, but the '3rd' ordinal is not cleanly established against prior defects. Live, ambiguous."),
    "gate-coverage-map-2026-12-24.md:127": dict(
        status="FIRED", live=False,
        condition="Project-level completeness: any future failure class observed in the notebook that appears in NEITHER the 21 guarded labels NOR rows A-D/U1/U2 falsifies the map's completeness; it gets added as row 22+ and the project reopens for one tick.",
        note="FIRED 12-25 16:2x CET: baseline-pollution class (12-24 16:00 canary, 12-25 12:31 fixture recurrence) and alarm-self-reference FP class (6/7 FA lines, census 10:32) both observed outside the map. Formal adjudication in STEP 4 addendum: rows 25-26 added, adoption-bypass specimens confirmed covered by rows 7/8/9/C, project reopened one tick and closed with the addendum. Resolved."),

    # --- handoff-reconstruction-test ---
    "handoff-reconstruction-test-2026-12-24.md:56": dict(
        status="FIRED", live=False,
        condition="If a future tick adds a new persistent surface (state file, site page, gate) and the probe does NOT cover it, the probe's 10/10 is stale; the question set must grow with the surface.",
        note="FIRED 12-25 07:38 CET: probe lagged 8 memos + 4 tools unprobed; repaired same tick 16/16 rc0 (NB L1132). Resolved."),
    "handoff-reconstruction-test-2026-12-24.md:86": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'synced; notebook logged -> project CLOSED. Falsification hook stands: a'",
        note="Fragment; the standing hook lives at :56."),

    # --- notebook-activity-profile ---
    "notebook-activity-profile-2026-12-24.md:57": dict(
        status="PENDING", live=True,
        condition="Any future role-drift alarm firing on a post-12-23 line [with the specific profiled cause] falsifies the profile.",
        note="Condition not observed since pinning. Live."),

    # --- notebook-append-journal ---
    "notebook-append-journal-2026-12-25.md:28": dict(
        status="PENDING", live=True,
        condition="A bypass append that is later content-repaired leaves a journal gap at the repair timestamp (detector fires between bypass and next tool append) - expected, that is the signal.",
        note="Split out of heading-only :27 by hook-inventory hardening (backlog #50, 16:05 CET). Live by design (expected-behaviour prediction)."),
    "notebook-append-journal-2026-12-25.md:31": dict(
        status="PENDING", live=True,
        condition="If a purely tool-mediated pipeline (append -> lint) ever fires BYPASS-SUSPECTED, the tolerance/epoch logic is wrong.",
        note="Split out of heading-only :27 by hook-inventory hardening (backlog #50). ADJUDICATED 16:05 CET: the 15:50 CET BYPASS-SUSPECTED firing (nb mtime 14:50:13Z vs last journal 14:31:41Z) was a RAW non-tool write (no journal entry exists for it) - true positive, detector logic intact, NOT falsified. Live."),
    "notebook-append-journal-2026-12-25.md:33": dict(
        status="PENDING", live=True,
        condition="Repair-tool writes (patch/write_file) will fire the detector until the next tool append - known-and-accepted; if noisy, add a repair-journal instead of widening tolerance.",
        note="Split out of heading-only :27 by hook-inventory hardening (backlog #50). Known-and-accepted class. Live."),

    # --- notebook-split-line-repair ---
    "notebook-split-line-repair-2026-12-24.md:41": dict(
        status="FIRED-ADJACENT", live=False,
        condition="If a future tick finds a date/time-split line newer than 12:01 CET 2026-12-24, the notebook-append guard is being bypassed (or has a hole for pre-formed timestamps).",
        note="FIRED-ADJACENT 12-25 13:01 CET: post-12:01-guard bypass via literal-backslash-n concat (NB L1153); the exact date/time-split form did NOT recur. Adjacent firing recorded. Resolved."),

    # --- orphan-state-cleanup ---
    "orphan-state-cleanup-2026-12-25.md:68": dict(
        status="PENDING", live=True,
        condition="Any future tick/build finding a LIVE consumer of the 3 files falsifies the consumer scan (files are load-bearing).",
        note="Split out of heading-only :66 by hook-inventory hardening (backlog #50). 12:46 step1 re-run: 0 CONSUMER-ORPHAN. Live."),
    "orphan-state-cleanup-2026-12-25.md:71": dict(
        status="PENDING", live=True,
        condition="If R1 executes and the next dissolution-check run still lists the 3 files as on-disk ORPHAN-DEAD, the move was incomplete.",
        note="Split out of heading-only :66 by hook-inventory hardening (backlog #50). R1 not yet executed (awaits user decision). Live."),

    # --- state-surface-contract-repair ---
    "state-surface-contract-repair-2026-12-24.md:69": dict(
        status="PENDING", live=True,
        condition="(a) backlog-audit printing a WARN line whose text is a Python exception name (not a verdict) = normalization regressed; (b) projects-staleness reporting 0 exempt while >=1 project text contains 'dormant'/'CLOSED' = EXEMPT_RE wiring broke.",
        note="Conditions not observed since pinning. Live."),

    # --- state-write-adoption-bypass ---
    "state-write-adoption-bypass-2026-12-25.md:50": dict(
        status="PENDING", live=True,
        condition="(1) any future tick writing a non-str `recent` entry AND state-lint passing it clean = read-side gate hole; (2) fix-recent-shape losing information = serialization unsound.",
        note="The 08:18 dict was flagged (gate works); no clean-pass of a non-str recent observed. The 14:04 raw-write defects were caught by the WRITE-side (state-write validate refused), not a read-side clean-pass. Conditions live."),

    # --- state-write-contract ---
    "state-write-contract-2026-12-24.md:60": dict(
        status="FIRED", live=False,
        condition="If a future tick finds state.json in a shape state-write would have refused AND that write did NOT go through the tool -> adoption failed (bypass); if it went through the tool and still landed bad -> the contract itself is incomplete.",
        note="FIRED (bypass branch) 12-25 14:04 CET: the raw unvalidated write left state.json with 2x next_step None + backlog int-id (shapes state-write would refuse) and did NOT go through the tool -> adoption bypass confirmed; repaired 14:18. Resolved."),

    # --- surface-drift-guard ---
    "surface-drift-guard-2026-12-25.md:59": dict(
        status="PENDING", live=True,
        condition="A future site-only edit that survives a build UNDETECTED falsifies the mtime+hash comparison.",
        note="Split out of heading-only :58 by hook-inventory hardening (backlog #50). The 13:17 card-16 site-only edit was DETECTED (reverted by deploy_static), not survived undetected. Live."),
    "surface-drift-guard-2026-12-25.md:61": dict(
        status="PENDING", live=True,
        condition="If deploy_static() ever gains a delete/reconcile direction (site->src), ORPHAN-SITE-ONLY semantics change.",
        note="Split out of heading-only :58 by hook-inventory hardening (backlog #50). No delete/reconcile direction observed. Live."),
    "surface-drift-guard-2026-12-25.md:64": dict(
        status="PENDING", live=True,
        condition="A new build-derived page missing from DERIVED would raise a false ORPHAN-SITE-ONLY alarm.",
        note="Split out of heading-only :58 by hook-inventory hardening (backlog #50). No false alarm observed. Live."),

    # --- synthesis-presence-efficacy-ladder ---
    "synthesis-presence-efficacy-ladder-2026-12-25.md:68": dict(
        status="PENDING", live=True,
        condition="Monotone subsumption is falsified by any future incident where a rung-N check passes while a rung-(N-1) failure goes undetected, or by a new failure class the ladder does not predict. A ninth instance in the OPPOSITE direction is the first real test.",
        note="Memo shipped 12-25 with 8 confirming instances. No opposite-direction (rung-N pass masking a rung-(N-1) failure) instance observed since. The 14:32 audit-regex blind spot is another CONFIRMING instance, not opposite. Awaiting the 9th. Live."),
    "synthesis-presence-efficacy-ladder-2026-12-25.md:108": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'the world's state. This refines the falsification hook: the failure mode to'",
        note="Truncated refinement fragment of the :68 hook."),

    # --- synthesis-series-index ---
    "synthesis-series-index-2026-12-18.md:214": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'Falsification hooks: H-layer-roster-drift (any synthesis-* stem on disk absent'",
        note="Roster-addendum recap line restating the two layer-map hooks; not self-contained. Real hooks live at synthesis-series-layer-map-2026-12-26.md:49 and :52."),
    "synthesis-series-index-2026-12-18.md:197": dict(
        status="EXTRACTION-FP", live=False,
        condition="(index line) memo #15 entry restating 'falsification hook = any future rung-N pass masking a rung-(N-1) failure.'",
        note="Index/addendum line restating the :68 ladder hook. Not a new hook."),
    "synthesis-series-index-2026-12-18.md:198": dict(
        status="EXTRACTION-FP", live=False,
        condition="(index line) memo #15 ADDENDUM restating 'watch for rung-3 checks that are permanently self-satisfying.'",
        note="Index line mis-extracted as a hook (step-2 verdict confirmed). Carries the refined self-satisfaction hook tracked at alarm-yield-census:147."),

    # --- synthesis-series-layer-map STEP4 (2026-12-26 09:4x backfill) ---
    "synthesis-series-layer-map-2026-12-26.md:49": dict(
        status="PENDING", live=True,
        condition="If any synthesis-* stem on disk is absent from the index roster addendum, the hub is stale again (rerun: compare ls proposals/synthesis-*.md stems against the addendum list).",
        note="Shipped 09:16 CET 12-26 STEP4; backfilled 09:4x after hook-inventory grew 86->92. Live."),
    "synthesis-series-layer-map-2026-12-26.md:52": dict(
        status="PENDING", live=True,
        condition="If a future memo joins the ENFORCEMENT or MEMORY chain without citing the index, the star convention has a silent defector (check: member in-degrees from memo-citation-graph --stats hub list).",
        note="Shipped 09:16 CET 12-26 STEP4; backfilled 09:4x. Live."),

    # --- synthesis-series-layer-map addendum 2026-12-27 (citation-graph-refresh-12-27) ---
    "synthesis-series-layer-map-2026-12-26.md:90": dict(
        status="PENDING", live=True,
        condition="If a future live graph run shows synthesis-layer internal edges diverging >20% from the corrected baseline (56 internal / 37 star / 19 m2m) WITHOUT a corresponding memo ship, the addendum counts are stale again.",
        note="Pinned 2026-12-27 07:0x CET with citation-graph-refresh step2. Corrected baseline measured from state/memo-citation-graph.json; the 12-26 '~7 m2m' was approximate."),
    "synthesis-series-layer-map-2026-12-26.md:94": dict(
        status="PENDING", live=True,
        condition="If any future non-synthesis memo pair forms an m2m citation chain (like #23 -> #21+#22) that the index roster does NOT get an addendum line for, the star convention has a silent gap outside the synthesis layer.",
        note="Pinned 2026-12-27 07:0x CET. F1: first outside-layer chain observed 12-27 (supplier-clock-coupling cites swedish-ci-posture + incident-temporal-structure)."),

    # --- tool-smoke-suite ---
    "tool-smoke-suite-2026-12-25.md:68": dict(
        status="PENDING", live=True,
        condition="A future hourly build where tool-smoke goes silent [and the silence goes unnoticed] falsifies the suite's visibility.",
        note="Not observed since pinning; tool-smoke has been firing (the 13:00-build FAIL was noticed). Live."),
    "tool-smoke-suite-2026-12-25.md:80": dict(
        status="PENDING", live=True,
        condition="Falsification hooks unchanged: a future build where the tool-smoke line [is missing/silent].",
        note="Same family as :68. Live."),

    # --- trio-preflight-0101 ---
    "trio-preflight-0101-2026-12-25.md:58": dict(
        status="NOT-FIRED", live=False,
        condition="If a KEV catalog correction REMOVES December entries before Jan 1 such that the count drops below 51, the monotonicity argument is wrong and KEV-DEC reopens.",
        note="Split out of heading-only :57 by hook-inventory hardening (backlog #50). Time-gated 2027-01-01; pre-assessed KEV-DEC PRE-RESOLVED (57>=51). Live. ADJUDICATED 2027-01-01: Dec count 72 >= 51, no catalog correction removed entries; condition unmet."),
    "trio-preflight-0101-2026-12-25.md:61": dict(
        status="NOT-FIRED", live=False,
        condition="If the Jan-1 SC-CONC window reads >=0.05 while today's dry run read 0.0231, the 7-day gap moved concentration; note the corpus-growth confound.",
        note="Split out of heading-only :57 by hook-inventory hardening (backlog #50). Time-gated 2027-01-01; dry-run 0.0231 vs baseline 0.0323 recorded. Live. ADJUDICATED 2027-01-01: window HHI 0.0204 < 0.05; no concentration shift; condition unmet."),
    "trio-preflight-0101-2026-12-25.md:64": dict(
        status="NOT-FIRED", live=False,
        condition="If, on/after 2027-01-01, the FRR-RERUN re-run (svk-frr-backfill + frr-trend) shows the December 2026 window still empty or unchanged after the production fetcher has run, the 'December window expected to GROW' premise is falsified; reopen the demoted SOURCE-VACUOUS branch.",
        note="Pinned 2026-12-26 by falsification-calendar step 3 to close the FRR-RERUN coverage gap (memo had covered only 2/3 trio entries). Time-gated 2027-01-01; names FRR-RERUN -> condition-match watch edge. Live. ADJUDICATED 2027-01-01: December window grew (32 rows ingested, 2759->2791); GROWTH premise held."),

    # --- falsification-calendar (H1/H2 pinned in the step-1 memo) ---
    "falsification-calendar-2026-12-25.md:31": dict(
        status="FIRED", live=False,
        condition="If step 2 shows ANY pending registry entry with zero watchers under the extended join, the 'watch exists elsewhere' claim is falsified for that entry; record as coverage gap.",
        note="FIRED 2026-12-25 16:5x: FRR-RERUN found with zero watchers under the extended join; recorded as coverage gap per the hook's own instruction (not papered over). KEV-DEC branch CONFIRMED (condition-match edge found). Gap closed 2026-12-26 by pinning trio-preflight:64."),
    "falsification-calendar-2026-12-25.md:34": dict(
        status="PENDING", live=True,
        condition="If a hook-verdicts refresh drops a live hook whose memo is a registry source, the calendar must change on the next run; a calendar unchanged across a verdict refresh falsifies the join wiring.",
        note="Pinned 2026-12-25 step 1. Verification owed by falsification-calendar step 3: verdict refresh + calendar re-run must visibly change output (live_hook_count, watch edges, coverage)."),

    # --- hook-registry-census (prose mentions in Goal/DoD, not pinned hooks) ---
    "hook-registry-census-2026-12-25.md:7": dict(
        status="EXTRACTION-FP", live=False,
        condition="(Goal prose) Make the lab's falsification hooks queryable.",
        note="Prose mention of the phrase in the Goal section, not a pinned hook. Newly extracted after the memo landed post-14:48-build inventory. FP."),
    "hook-registry-census-2026-12-25.md:9": dict(
        status="EXTRACTION-FP", live=False,
        condition="(Goal prose) falsification hooks are still live? in one command",
        note="Prose mention in Goal section, not a pinned hook. FP."),
    "hook-registry-census-2026-12-25.md:82": dict(
        status="EXTRACTION-FP", live=False,
        condition="(DoD prose) One command answers which falsification hooks are still live?",
        note="Prose mention in the DoD section, not a pinned hook. FP."),

    # --- hook-extraction-hardening (self-referential: this memo's own hooks) ---
    "hook-extraction-hardening-2026-12-25.md:50": dict(
        status="PENDING", live=True,
        condition="If the hardened extractor LOSES any key the 36-item inventory had (other than the 5 intentional heading->list-item replacements), the refactor regressed.",
        note="Set-diff vs pre-change snapshot run at ship time: only the 5 intentional replacements removed, 16+3 keys added, 0 unexpected losses. Condition not fired. Live."),
    "hook-extraction-hardening-2026-12-25.md:53": dict(
        status="PENDING", live=True,
        condition="If hook-verdicts.py ever reports coverage != COMPLETE against the current inventory, the verdict table and extractor have drifted apart.",
        note="Build-gate drift alarm wired non-fatal covers this. Live."),
    "hook-extraction-hardening-2026-12-25.md:56": dict(
        status="PENDING", live=True,
        condition="If a future memo's hook list is extracted with WRONG line attribution (continuation-join bug), the item text will not match the memo at that line.",
        note="Spot-checkable. Live."),
    "hook-extraction-hardening-2026-12-25.md:7": dict(
        status="EXTRACTION-FP", live=False,
        condition="(Goal prose) Make bin/hook-inventory.py extract every pinned falsification hook as its own item",
        note="Prose mention in Goal, not a pinned hook. FP."),
    "hook-extraction-hardening-2026-12-25.md:9": dict(
        status="EXTRACTION-FP", live=False,
        condition="(Goal prose) bold/plain heading forms mentioned in Goal",
        note="Prose mention in Goal, not a pinned hook. FP."),

    # --- registry-watch-completion step 1: P-GAP pin (coverage-inclusion-lag) ---
    "coverage-inclusion-lag-2026-12-21.md:148": dict(
        status="PENDING", live=True,
        condition="If inclusion-lag.py prints FAIL (fewer than 80% of records entering at lag <=2 d) at the first post-growth re-check, the P-GAP premise is falsified; a second consecutive FAIL converts outage-artifact to structural decay.",
        note="Pinned 2026-12-26 by registry-watch-completion step 1 to close the falsification-calendar P-GAP gap (was registry-only, 0 watch edges). Names P-GAP -> condition-match watch edge. Event-driven; re-check after corpus growth. Live."),

    # --- registry-watch-completion step 2: pins at source memos (2026-12-26) ---
    "wind-coupling-test-2026-12-21.md:133": dict(
        status="PENDING", live=True,
        condition="WIND-P1: if the 2027-01-31 prerequisite fetch leaves 2026-12 or 2027-01 PARTIAL on either side (SE/FI wind shares), --p1 returns INCONCLUSIVE and the window closes vacuously (SOURCE-VACUOUS class).",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (WIND-P1 was registry-only, 0 watch edges). Names WIND-P1 -> condition-match watch edge. Time-gated 2027-01-31. Live."),
    "wind-coupling-test-2026-12-21.md:137": dict(
        status="PENDING", live=True,
        condition="WIND-P2: if --p2p3 after the 2027-05-31 prerequisite pass returns INCONCLUSIVE (fd n<3 or PARTIAL month) the window closes vacuously; all-three-negative fd result is the entry's own falsification branch.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (WIND-P2). Names WIND-P2 -> condition-match watch edge. Time-gated 2027-05-31. Live."),
    "wind-coupling-test-2026-12-21.md:141": dict(
        status="PENDING", live=True,
        condition="WIND-P3: if --p2p3 executes under the fd reading while wind-p2p3-fd-vs-level thread is unresolved, the verdict is provisional; hook watches thread resolution before 2027-06-01 execution.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (WIND-P3). Names WIND-P3 -> condition-match watch edge. Time-gated 2027-06-01. Live."),
    "nordic-ci-comparison-2026-12-21.md:129": dict(
        status="PENDING", live=True,
        condition="If at the 2028-01-01 check the first S86/99 RVA (due 2026-03-01) is still UNCONFIRMED on cadence-attributability, attribution must be resolved before any CONFIRMED/NOT verdict or the verdict is vacuous on the informative variable.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (NORD-DK-AAR). Names NORD-DK-AAR -> condition-match watch edge. Time-gated 2028-01-01. Live."),
    "baltic-ci-comparison-2026-12-21.md:132": dict(
        status="PENDING", live=True,
        condition="If >=2 independent member-country sources drop Sweden from the NBCC member list before 2027-07-01, membership lapsed - the exclusion-line branch revives as live falsification, entry flips NOT-CONFIRMED.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (BALT-NBCC-SE). Names BALT-NBCC-SE -> condition-match watch edge. Event-driven before 2027-07-01. Live."),
    "synthesis-consolidation-memory-economy-2026-12-19.md:98": dict(
        status="PENDING", live=True,
        condition="If the dup-pair-merge decision thread stays open 30+ days past its brief, decision-decay class applies (~1 new pair per 11 recs) and the option set must be re-scored against the newer corpus.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (CONSOL-MERGE decision-decay branch). Names CONSOL-MERGE -> condition-match watch edge. Event-driven. Live."),
    "synthesis-consolidation-memory-economy-2026-12-19.md:102": dict(
        status="PENDING", live=True,
        condition="If the first post-merge build shows the consolidated record count NOT rising (dup pairs still present), the entry's own check falsifies the merge premise directly.",
        note="Pinned 2026-12-26 by registry-watch-completion step 2 (CONSOL-MERGE merge-execution branch). Names CONSOL-MERGE -> condition-match watch edge. Event-driven. Live."),
    "energy-data-fallback-2026-12-26.md:104": dict(
        status="PENDING", live=True,
        condition="Falsification hook (pinned): H-fallback-drift - if a future fetcher run produces scb-fallback rows whose wind-share for a month where EC rows ALSO exist differs by >15 percentage points, the two sources disagree beyond reconstruction noise and the mixed-source window needs an explicit source-stratified analysis before any WIND-Px verdict.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "energy-data-fallback-2026-12-26.md:62": dict(
        status="PENDING", live=True,
        condition="H1: If SCB repaths/renames ElEO or drops the Elomrade dim, the DORIS GET on the URL above returns non-200 or the meta loses 'Elomrade' — detectable by re-running the meta probe before the 2027-06 executor.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "energy-data-fallback-2026-12-26.md:65": dict(
        status="PENDING", live=True,
        condition='H2: If the legacy-filter query shape starts returning 400 (API migration), the verified recipe in Finding 2 breaks — re-verify shape before wiring.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "energy-data-fallback-2026-12-26.md:67": dict(
        status="PENDING", live=True,
        condition='H3: If energy-charts recovers before 2027-06 and serves the P2/P3 window, the fallback is demoted to cross-check role (recorded, not deleted).',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "falsification-board-2026-12-26.md:30": dict(
        status="PENDING", live=True,
        condition='H1 (board-render-staleness): if the calendar JSON schema changes (timeline entry field renamed/dropped) and falsify.html still renders all rows after the next hourly build, the renderer is silently dropping fields — check row content vs calendar JSON, not just row count.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "falsification-board-2026-12-26.md:34": dict(
        status="PENDING", live=True,
        condition='H2 (registry-flip-propagation): when registry-watch flips an entry status (e.g. KEV-DEC resolved 2027-01-01), falsify.html must show the new status after the next build; a stale status = the render or the calendar re-run skipped. Detectable by diffing falsify.html status cells across builds.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "ledger-census-build-wiring-2026-12-26.md:34": dict(
        status="PENDING", live=True,
        condition='H1: a future build whose output lacks the ledger-census line (silence falsifies the wiring - same semantics as the tool-smoke wiring hook).',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "ledger-census-build-wiring-2026-12-26.md:36": dict(
        status="PENDING", live=True,
        condition="H2: the --summary line's non-OK count diverging from a direct grep -c of non-OK ledger rows falsifies the summary counter.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "link-rot-repair-2026-12-26.md:38": dict(
        status="PENDING", live=True,
        condition='H-repair-reversal: any future memo-link-sweep run that still reports a REAL-ROT-CAND row WITHOUT a verdict in state/link-rot-resolution.json falsifies this repair pass (the sweep surface grew past what was triaged).',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "link-rot-repair-2026-12-26.md:41": dict(
        status="PENDING", live=True,
        condition='H-wayback-fragility: if the two pinned wayback replays (fingrid 20220705, ncsc 20241006) stop serving 200 on the archive.org replay endpoint, the durable-cite class fails and the adjudication must be revisited. Replay behavior verified 08:2x CET: both 200 over https; the ncsc http variant ...',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "link-rot-repair-2026-12-26.md:53": dict(
        status="EXTRACTION-FP", live=False,
        condition='PROJECT CLOSED. Falsification hooks stand: H-repair-reversal (any ANNOTATED-NO-SNAPSHOT root returning 200 on the cited path re-opens the annotation) and H-wayback-fragility (CDX-empty verdicts re-checked at the next sweep; if snapshots appear, upgrade ANNOTATED to RESOLVED-WAYBACK).',
        note='Restatement of the pinned hooks at :38/:41 of the same memo (PROJECT-CLOSED summary line); not a new hook.'),
    "memo-citation-graph-2026-12-26.md:43": dict(
        status="PENDING", live=True,
        condition='H-graph-parser-miss: after any new memo ships, re-running the tool with n_nodes != count of proposals/*.md falsifies the node-set parser.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "memo-citation-graph-2026-12-26.md:45": dict(
        status="PENDING", live=True,
        condition='H-resolver-regression: a future re-run reporting true-dangling-cand > 0 with no newly-added dangling citations falsifies the classification ladder (wrap-fragment/external-exists branches broken).',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "memo-citation-graph-2026-12-26.md:65": dict(
        status="PENDING", live=True,
        condition="**H-build-warn-while-grown:** if the hourly build prints 'memo-citation-graph: WARN' while the memo/notebook corpus has grown since the last OK build, the wiring or the graph tool regressed (the tool must degrade gracefully on a growing corpus).",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "memo-citation-graph-2026-12-26.md:69": dict(
        status="PENDING", live=True,
        condition='**H-summary-silence:** if a build prints no memo-citation-graph line at all (neither summary nor WARN) while ledger-census and notebook-index lines are present, the wiring block was dropped or short-circuited.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "memo-link-sweep-2026-12-26.md:61": dict(
        status="PENDING", live=True,
        condition='H-sweep-staleness: if state/memo-link-sweep.json generated stamp is >14 days old at the next sweep-seeded tick, the instrument went unwired — re-run or dissolve the claim.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "memo-link-sweep-2026-12-26.md:64": dict(
        status="PENDING", live=True,
        condition='H-candidate-silence: if a future sweep flips any BLOCKED/DEAD/MOVED-CAND classification with no memo line explaining it, the convention (candidates never auto-edited) was bypassed.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "notebook-index-2026-12-26.md:50": dict(
        status="PENDING", live=True,
        condition='**H-index-stale:** if a tick consumes the index for an anti-thrash check and the index mtime is older than the newest notebook line it should cover, the incremental check is broken (source-meta comparison failed).',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "notebook-index-2026-12-26.md:53": dict(
        status="PENDING", live=True,
        condition='**H-index-miss:** any future notebook line matching a query that the index demonstrably should have returned (verified by direct grep) falsifies the lenient-parser coverage claim.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "notebook-index-2026-12-26.md:75": dict(
        status="PENDING", live=True,
        condition="Falsification hooks (both directions of the same alarm): if a future build prints `notebook-index: WARN` while the notebook grew, the incremental trigger is broken; if the line's rebuilt=True appears every hour with no notebook edit, the mtime/size trigger is over-sensitive.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "registry-watch-completion-2026-12-26.md:69": dict(
        status="PENDING", live=True,
        condition="Falsification hook: if a future verdict-table edit drops the entry-id prefix from a condition that the source memo names, the calendar's condition-match count for that entry falls back to source-memo — detectable by diffing edge_class_counts between runs.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "wind-structure-check-2026-12-26.md:37": dict(
        status="PENDING", live=True,
        condition='H-structure-blindness: if a future wind-coupling output change moves ONLY magnitudes (no sign/sig change), this tool must stay rc0 — a rc1 there would mean the structure definition leaked into literals.',
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "wind-structure-check-2026-12-26.md:40": dict(
        status="PENDING", live=True,
        condition="H-parse-completeness: any wind-coupling output-format change that drops cells below 16 must be caught by the pin step's cell count (the 06:5x defect shape), not pass silently.",
        note='Verdict-table entry added 2026-12-26 08:5x CET tick (coverage-drift repair: hook pinned in memo by its shipping tick, table entry missing; inventory extraction hardened 12-25).'),
    "dead-link-vantage-classification-2026-12-26.md:30": dict(
        status="PENDING", live=True,
        condition='HC-1: if Google DoH ever resolves api.fingrid.fi or api.svk.se again, the MOVED/NO-EVIDENCE verdicts revert to transient-DNS. Re-run: `python3 bin/dead-link-vantage.py` (if promoted to tool) or the DoH one-liner in this memo.',
        note='Verdict-table entry added 2026-12-26 12:0x CET tick (coverage-drift repair: HC hooks pinned in the 10:48 memo but table entries missed; same class as the 08:48/09:48 backfills). CONDITION RESTORED VERBATIM 2026-12-27 16:4x CET (truncation-detector-hardening step1 census: prefix-scan flagged PARTIAL - condition was a strict prefix of the single-line source, dropped the Re-run tail; sentence-boundary cut evaded the TRUNCATED_TAIL vocab regex, same blind-spot class as registry-watch:69).'),
    "dead-link-vantage-classification-2026-12-26.md:31": dict(
        status="PENDING", live=True,
        condition='HC-2: if Wayback CDX for rkrattsbaser.gov.se goes stale >90 d AND VM TCP still times out, reclassify DEAD.',
        note='Verdict-table entry added 2026-12-26 12:0x CET tick (coverage-drift repair; see :30 note).'),
    "dead-link-vantage-classification-2026-12-26.md:32": dict(
        status="PENDING", live=True,
        condition='HC-3: if the sweep tool is re-run and rkrattsbaser/derilinx still classify DEAD, the tool needs a cert-tolerant + Wayback-aware reclassification pass before its DEAD class is trusted again. (Partially consumed: bin/sweep-dead-split.py shipped 11:29 with cert-tolerant + Wayback-aware classes; residual = rkrattsbaser/derilinx rows in any future memo-link-sweep DEAD class.)',
        note='Verdict-table entry added 2026-12-26 12:0x CET tick (coverage-drift repair; see :30 note).'),
    "physical-layer-blindspot-census-2026-12-26.md:55": dict(
        status="PENDING", live=True,
        condition='H1 blindspot-ratio: if a future census finds >=1 of the 12 events representable in the current taxonomy {sweden,government,vuln} without stretch, the 0/12 claim falsifies.',
        note='Pinned at step 2 (2026-12-26 12:0x CET tick) as the census memo directs; draft hooks in the 11:55 memo moved to the curated table.'),
    "physical-layer-blindspot-census-2026-12-26.md:58": dict(
        status="PENDING", live=True,
        condition='H2 FP-class: if the corrected census is re-run with word-boundary regexes and still reports 0/12, the FP-correction note was noise, not signal.',
        note='Pinned at step 2 (2026-12-26 12:0x CET); keeps the GIC~WebLogic correction auditable.'),
    "category-scope-2026-12-18.md:125": dict(
        status="EXTRACTION-FP", live=False,
        condition='Prose cross-reference at memo line 125 to the H1/H2 hooks pinned at physical-layer-blindspot-census-2026-12-26.md:55/58; not a self-contained hook of its own.',
        note='Coverage-drift repair #5 (2026-12-26 14:5x CET tick): the 12:0x addendum text was itself extracted as a hook item one tick after the verdict table was finalized - the addendum-about-pin class; the pinned H1/H2 verdicts at :55/:58 are the live ones.'),

    # --- coverage-drift repair #6 (2026-12-26 16:4x CET tick): 11 items shipped
    #     today without pins; pinned here per the physical-layer-synthesis STEP3
    #     plan + residue backfill. ---
    "physical-layer-synthesis-2026-12-26.md:16": dict(
        status="EXTRACTION-FP", live=False,
        condition='DoD-sentence fragment "a measurement (not an assertion); falsification hooks pinned; series-index" - not self-contained.',
        note='The DoD line at memo :15 mentions "falsification hooks pinned"; the real hooks are H17-1/2/3 at :55/:59/:64 (re-pin 2026-12-27: memo header edit shifted lines +1).'),
    "physical-layer-synthesis-2026-12-26.md:55": dict(
        status="PENDING", live=True,
        condition='H17-1 chain-completeness: if any artifact #1-#7 in the STEP-1 inventory is found to contain a physical-layer claim NOT covered by the memo inventory, the chain inventory is stale (rerun: grep notebook for physical-layer event notes vs the census event list).',
        note='Pinned at STEP 3 (2026-12-26 16:4x CET tick) as the memo directs; draft hooks at :54/:58/:63 moved to the curated table.'),
    "physical-layer-synthesis-2026-12-26.md:59": dict(
        status="PENDING", live=True,
        condition='H17-2 coupling-survival: if a future corpus growth makes any physical-layer event archivable under the CURRENT taxonomy {sweden,government,vuln} without a category decision (e.g. a digest incident both vuln-shaped AND physical), the 0/12 measurement is falsified and the representation-capacity claim weakens to "mostly unarchivable".',
        note='Pinned at STEP 3 (2026-12-26 16:4x CET tick).'),
    "physical-layer-synthesis-2026-12-26.md:64": dict(
        status="PENDING", live=True,
        condition='H17-3 decision-decoupling: if the user approves R1 role=vessel but the category-scope thread stays parked and a later tick shows vessel events STILL unarchivable, the coupling claim is confirmed in the strong form (role alone insufficient). Fires on observation, not action.',
        note='Pinned at STEP 3 (2026-12-26 16:4x CET tick).'),
    "sidecar-coverage-gate-2026-12-26.md:49": dict(
        status="PENDING", live=True,
        condition='H1 wiring: if a future digest batch adds a new actor string and the next hourly build prints NO sidecar-coverage line, the build-archive wiring is broken.',
        note='Residue backfill (2026-12-26 16:4x CET tick): memo shipped 14:17 with hooks unpinned; the 13:17 DRIFT-branch dogfood proved the wiring once, this hook keeps it honest.'),
    "sidecar-coverage-gate-2026-12-26.md:51": dict(
        status="PENDING", live=True,
        condition='H2 matching-bug: if the tool reports CLEAN while a hand count of corpus actors vs sidecar keys disagrees, the normalization/matching is buggy (VARIANT-CAND containment requires len>=4 and one-way substring - check misses there first).',
        note='Residue backfill (2026-12-26 16:4x CET tick).'),
    "sidecar-coverage-gate-2026-12-26.md:54": dict(
        status="PENDING", live=True,
        condition='H3 24h-SLA: a WARN ledger row with gate="sidecar-coverage" never followed by an adjudication within 24h means the detect-without-enforce pattern has moved one layer (alarm exists, executor does not) - same class as the 12-22 falsification-delivery-wiring finding.',
        note='Residue backfill (2026-12-26 16:4x CET tick); this is the memo\'s standing check.'),
    "state-backup-ring-2026-12-26.md:49": dict(
        status="PENDING", live=True,
        condition='H1 ring-integrity: at any build, `state-backup.py --verify` rc0. A build where verify FAILs while the build itself rc0\'d = wiring defect.',
        note='Residue backfill (2026-12-26 16:4x CET tick); H1 was operationalized in tool-smoke LOCAL manifest at STEP 2 (15:31), this verdict keeps the memo-side hook trackable. 2027-01-01 15:1x CET: ENFORCEMENT LANDED (restore-readiness-wiring step-2, 14:56) - build-archive.py now runs state-backup --verify non-fatal at every build; first in-build eval = 15:00 build VERIFY rc0 (journalctl: "state-backup: VERIFY newest=state-20270101-140028-784677 keys=5; shapes match live"). Audit F1 gap (condition satisfied only outside builds) closed. Hook stays PENDING as standing integrity claim.'),
    "state-backup-ring-2026-12-26.md:51": dict(
        status="NOT-FIRED", live=True,
        condition='H2 corrupt-capture: break state.json between builds -> next build\'s ring contains a -CORRUPT member AND the corrupt/ dir grows. If corrupt/ stays empty after a known-bad write, the branch is dead.',
        note='Residue backfill (2026-12-26 16:4x CET tick). 2027-01-01 15:1x CET adjudicated NOT-FIRED (restore-readiness-wiring step-2/3): falsification condition TESTED and did not fire - known-bad write planted 13:47 CET, corrupt/ grew 0->1 (state-20270101-134709-233126-CORRUPT.json) + CORRUPT ring member stamped, verify-rc1 path named the newest parseable restore candidate. Branch ALIVE, not dead per its own clause.'),
    "state-backup-ring-2026-12-26.md:54": dict(
        status="FIRED-PARTIAL", live=True,
        condition='H3 restore-fidelity: after any real restore, key counts of the restored file == pre-incident values from the notebook line that logged it.',
        note='Residue backfill (2026-12-26 16:4x CET tick). 2027-01-01 15:1x CET adjudicated (restore-readiness-wiring step-3): the hook\'s precondition FIRED - the 12-30 10:0x parse-failure rescue was a real restore (journal raw-write 2026-12-30T09:00:55Z note "restore-from-ring-backup state-20261230-090024-089583.json"; notebook :1446 "restored intact ... validate rc0"). Fidelity PARTIALLY verifiable: validated at restore time by state-write validate rc0 (shape check) + "restored intact", but the recording line never logged per-key counts numerically, and ring member state-20261230-090024 has since rotated out of the 72-member ring -> strict key-count equality NOT retroactively executable. RESIDUAL: any future restore record must log per-key counts in the notebook line so H3 becomes fully checkable at the next real restore.'),
    "memo-staleness-census-2026-12-24.md:89": dict(
        status="PENDING", live=True,
        condition='If a future brief-numbers-check.py --all-memos run reports NO-CLAIMS for surface #3, the "(N docs)" claim regex was silently dropped.',
        note='Residue backfill (2026-12-26 16:4x CET tick): hook predates the 13:46 all-memos run; that run reported STALE-by-22 on all 3 surfaces (not NO-CLAIMS), so the condition has not fired. The 13:46 notebook line already records the NO-CLAIMS=regex-dropped reading.'),
    # --- drift-recurrence-census memo #18 (2026-12-27) ---
    "drift-recurrence-census-2026-12-27.md:60": dict(
        status="PENDING", live=True,
        condition="H18-1: if the next writer-behavior class gets write-time enforcement and still recurs at pre-instrument rate over 14d, the refinement is FALSIFIED.",
        note="Split from the :58 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 03:3x CET with memo #18 step-3. Individual hooks live."),
    "drift-recurrence-census-2026-12-27.md:65": dict(
        status="PENDING", live=True,
        condition="H18-2: if an UNINSTRUMENTED class shows zero recurrence while a similar instrumented class keeps recurring, the instrument-causality reading is falsified.",
        note="Split from the :58 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 03:3x CET with memo #18 step-3. Individual hooks live."),
    "drift-recurrence-census-2026-12-27.md:69": dict(
        status="FIRED", live=False,
        condition="H18-3: sidecar-actor class (INCONCLUSIVE <13h) — a post-instrument hand-repair by 2026-12-28 14:17 CET moves it to DETECTION-CAUGHT/PREVENTION-ABSENT; a clean H3 24h SLA makes it a second clean-record example.",
        note="FIRED (branch 1) 2026-12-28 11:5x CET, ahead of the 14:17 deadline: the 5th drift occurrence is post-instrument and hand-repaired - digest batches grew the corpus (12-28 07:30: 153->166 recs, 22 new actor strings); the gate DETECTED it (hourly WARN DRIFT 49/58 = 84.5% alarm-ledger rows) = DETECTION-CAUGHT; the repair was hand-performed same-tick 12-28 07:4x CET (roles 49->71, coverage CLEAN rc0, drift_correction_20261228) with no write-time enforcement = PREVENTION-ABSENT. Class moves to DETECTION-CAUGHT/PREVENTION-ABSENT; writer-behavior count grows. The clean-record branch is moot (a hand repair occurred inside the window). Evidence: notebook 12-26 14:17 (instrument), 12-28 07:4x (repair); alarm-ledger sidecar-coverage rows."),
    "synthesis-series-index-2026-12-18.md:233": dict(
        status="EXTRACTION-FP", live=False,
        condition='(fragment) index addendum text "Falsification hooks H17-1 (chain-completeness), H17-2..." - an index reference to already-pinned hooks, not self-contained.',
        note='Pinned 2026-12-27 03:3x CET: memo #17 addendum line surfaced as inline extraction after inventory regen; real hooks live in the memo at :55/:59/:64 (re-pinned this tick after the 12-26 header edit shifted lines +1).',),
    # --- instrument-shape-audit memo #19 (2026-12-27) ---
    "instrument-shape-audit-2026-12-27.md:72": dict(
        status="PENDING", live=True,
        condition="H19-1: if a DETECTION-ONLY-classified gate is later shown to have a cheap programmatic writer that would have enforced it, the F2 correction is FALSIFIED (WB/WI line = target fragility, not writer-existence).",
        note="Split from the :70 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:2x CET with memo #19 step-3. Individual hooks live."),
    "instrument-shape-audit-2026-12-27.md:78": dict(
        status="PENDING", live=True,
        condition="H19-2: if a new writer-behavior recurrence appears within 14 days on a gate listed ENFORCED in the memo#19 table, the ENFORCED verdicts are mislabelled and the table must be re-adjudicated before trusting memo#18 on new gates.",
        note="Split from the :70 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:2x CET with memo #19 step-3. Individual hooks live."),
    "instrument-shape-audit-2026-12-27.md:84": dict(
        status="PENDING", live=True,
        condition="H19-3: if a user decision (vocab Option-C pin or dup-merge) changes NO gate enforcement verdict, the user-decision-gated branch is hollow and those gaps are procedural.",
        note="Split from the :70 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:2x CET with memo #19 step-3. Individual hooks live."),
    # --- consolidation-retention-policy memo #20 (2026-12-27) ---
    "consolidation-retention-policy-2026-12-27.md:67": dict(
        status="PENDING", live=True,
        condition="H20-1: if any TIER 0 surface (open_thread, registry entry, live hook) is later found silently DROPPED rather than archived after a state-write incident, the tier-0 classification is FALSIFIED (the drop must appear as a diff against state-archive.jsonl).",
        note="Split from the :65 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:3x CET with memo #20 step-2. Individual hooks live."),
    "consolidation-retention-policy-2026-12-27.md:72": dict(
        status="PENDING", live=True,
        condition="H20-2: if a FROZEN alarm-ledger row from before 2026-12-01 re-classifies as TRANSIENT/NOVEL on a later census run, the FROZEN-archive recommendation is unsafe (consolidation happened too early).",
        note="Split from the :65 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:3x CET with memo #20 step-2. Individual hooks live. ADJUDICATION 2026-12-28 12:3x CET: the 2026-12-01 date is a cohort boundary, not a check deadline; event-horizon.py section 7 now excludes boundary-marker dates ('from before'/'since'/'prior to'/'earlier than'/'preceding'), so this event-driven hook no longer prints a false OVERDUE row (tracked 19->18). Falsification pinned at source: any PENDING hook with a real unmarked future deadline absent from the horizon = classifier over-broad."),
    "consolidation-retention-policy-2026-12-27.md:76": dict(
        status="PENDING", live=True,
        condition="H20-3: if the hourly build timer stalls >72h and a subsequent corruption is unrecoverable (no good snapshot in ring), F2 single-point claim is confirmed and decoupling the retention clock from the build clock becomes mandatory.",
        note="Split from the :65 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 04:3x CET with memo #20 step-2. Individual hooks live."),

    # --- binder-numbers-derivation addendum 4 (2026-12-27) ---
    "pending-decision-brief-2026-12-22.md:196": dict(
        status="PENDING", live=True,
        condition="H-binder-deriv-1: if bin/binder-refresh.py --full ever derives a d4-corpus-count that disagrees with bin/corpus-gate.py's count on the same corpus, one of the two instruments is wrong; adjudicate before trusting either (mirror of alarm-ledger-instrument hook C).",
        note="Pinned at addendum-4 append (05:3x CET 12-27) together with bin/binder-refresh.py step-2 ship."),
    # --- swedish-ci-posture memo #21 (2026-12-27) ---
    "swedish-ci-posture-2026-12-27.md:68": dict(
        status="PENDING", live=True,
        condition="H21-1: if a future corpus recount shows supplier-mediated events BELOW 30% at event level, F1 (~40% vendor-chain headline) is FALSIFIED as a title-similarity clustering artifact.",
        note="Split from the :66 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 06:0x CET with memo #21 step-3. Individual hooks live."),
    "swedish-ci-posture-2026-12-27.md:73": dict(
        status="PENDING", live=True,
        condition="H21-2: if the dup-pair-merge executes and the merged corpus yields a distinct-event count above 40 (estimate ~31 low by >30%), the clustering method is unreliable and future censuses must wait for stable record ids.",
        note="Split from the :66 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 06:0x CET with memo #21 step-3. Individual hooks live. | 2027-01-01 14:3x swedish-recount step-2: PRE-MERGE recount adjudicated NOT-FIRED (33 distinct events <= 40 at n=209; state/swedish-recount-2027-01-01.json) BUT self-referential (clustering = the tested method); literal form needs merge execution + stable ids. Residual wired as registry entry H21-2-POSTMERGE (BLOCKED-USER on dup-pair-merge-decision); executable spec proposals/swedish-recount-h21-2-residual-2027-01-01.md; predicted NOT-FIRED (event count structurally merge-invariant). Status stays PENDING - precondition (merge execution) unmet."),
    "swedish-ci-posture-2026-12-27.md:78": dict(
        status="PENDING", live=True,
        condition="H21-3: if any future IMY/CERT-SE publication names a NON-Swedish primary regulator with binding force on Swedish CI, F3 (regulator = voice, not pathway) is falsified for the post-2026 period.",
        note="Split from the :66 section bundle 2026-12-27 08:0x CET (hook-bundle-split step2); bundle originally pinned 2026-12-27 06:0x CET with memo #21 step-3. Individual hooks live."),

    # --- incident-temporal-structure (memo #22, section-bundled) ---
    "incident-temporal-structure-2026-12-27.md:76": dict(
        status="NOT-FIRED", live=False,
        condition="H22-1: if a future burst day (corpus >= 172 recs) classifies as NEITHER add-day (KEV/letter page present) NOR replay-day (recap markers / same-day dup pairs dominant), the reporting-clock thesis is falsified for that burst.",
        note="Re-pinned 2026-12-27 06:5x CET: the former :74 section-bundle verdict split into three individual list-item verdicts after the extractor began classifying H22-1/2/3 as separate items. H22-1 operationalizes step-1 H-ITS-1 (same >=172-recs recheck condition). TESTED 2026-12-29 at n=175: CHECK C SURVIVES - all 8 burst days (12-15,17,18,21,22,23,24,27) classify ADD or REPLAY, none OTHER; H-ITS-1 :65 arrival-fragility reproduced (first142=49) -> NOT-FIRED; reporting-clock thesis survives the crossing.",),
    "incident-temporal-structure-2026-12-27.md:79": dict(
        status="PENDING", live=True,
        condition="H22-2: if a future snapshot shows dedup VMR > raw VMR (duplicates become burst-concentrated rather than spread), F3 (dup-does-not-explain-bursts) is falsified.",
        note="Split from the :74 section bundle, 2026-12-27 06:5x CET."),
    "incident-temporal-structure-2026-12-27.md:81": dict(
        status="PENDING", live=True,
        condition="H22-3: if re-audit reverses the 12-22/12-24 provenance split (12-24 showing primary institutional sources, or 12-22 replay-dominant), F2 is falsified.",
        note="Split from the :74 section bundle, 2026-12-27 06:5x CET."),
    # --- supplier-clock-coupling (memo #23) ---
    "supplier-clock-coupling-2026-12-27.md:55": dict(
        status="NOT-FIRED", live=False,
        condition="H23-1: if a corpus re-run (>= 172 recs, same window as H-ITS-1) shows the supplier-mediated share on ADD days more than 15pp BELOW the share on OTHER days, the clock-robustness verdict is FALSIFIED and memo #21 F1 must carry a clock caveat.",
        note="Pinned 2026-12-27 06:5x CET with memo #23. Current spread ADD 38-42% vs OTHER 25-33% (flat-to-higher on ADD); arms at the same >=172-recs digest-cadence recheck as H-ITS-1/H22-1. TESTED 2026-12-29 at n=175: CHECK D SURVIVES - supplier-share ADD 10.8% vs OTHER 10.0% (+0.8pp; falsification needs >15pp BELOW) -> NOT-FIRED; clock-robustness verdict survives, no memo#21 F1 clock caveat needed.",),
    # --- drift-trajectory-archaeology (memo #44) ---
    "drift-trajectory-archaeology-2026-12-29.md:49": dict(
        status="NOT-FIRED", live=False,
        condition="H44-1R: the batch AFTER n=166 shows marginal drift rate either >=1.0 (spike persists = structural) or <=0.5 (one-off batch artifact); intermediate (0.5-1.0) requires per-class adjudication before any saturation claim.",
        note="TESTED 2026-12-29 ~07:4x CET at n=175: marginal=3/9=0.33 -> the <=0.5 branch fired: the 12-28 spike (marginal 1.31) was a ONE-OFF BATCH ARTIFACT; the structural-persistence branch (>=1.0) did NOT fire. F3 heaps_beta prediction confirmed separately (heaps_beta_full=1.0489 >= 0.7, SURVIVE)."),
    "drift-trajectory-archaeology-2026-12-29.md:50": dict(
        status="PENDING", live=True,
        condition="H44-2R: sector_unmapped accounts for >=80% of issues in every batch since 12-22 and 92% of window growth; ANY batch with actor-class majority (>50% of new issues) FALSIFIES.",
        note="Refined 2026-12-29 07:02 CET replacing falsified H44-2 (the 12-28 spike decomposed sector 82% / actor 18%). TESTED at the 166->175 batch: d_actor=0, d_sv=0, d_su=+3 -> sector 100%; evidence 8/8 sector-majority. Per-batch standing hook; arms on every subsequent digest batch."),
    "drift-trajectory-archaeology-2026-12-29.md:51": dict(
        status="PENDING", live=True,
        condition="H44-3: vocab-drift actor clustering produces weak-token false merges at a non-trivial rate (2 of 3 new clusters in the 12-28 spike batch); any actor-side inference from cluster COUNTS must be variant-audited first (per-cluster member inspection, not count citation). FALSIFIED if a count-cited actor-side inference survives variant audit with zero false merges.",
        note="New 2026-12-29 07:02 CET (tool-defect class #2, from the spike decomposition). First application 2026-12-29 ~07:4x CET: the H44-2R batch decomposition used per-entry set-diffs (not count citation) - consistent with the rule. Standing methodological hook."),
    # --- ai-role-census (memo #45) ---
    "ai-role-census-2026-12-29.md:40": dict(
        status="PENDING", live=True,
        condition="H45-1R: the corpus actor-vocab keeps the assisted/tool vs agent/agency distinction (F2 boundary: agency claim separates AGENT-ACTOR from ATTACK-TOOL) stable across batches; FALSIFIES if any future batch merges the two wordings inside one actor string.",
        note="Pinned 2026-12-29 ~08:2x CET with memo #45 FINAL. Refined from draft H45-1 (step-1). Baseline: boundary held across all 3 weekly windows, 0 merges observed at n=175 (step-2 adjudications idx168/idx172 enforced the boundary on the corpus itself). Arms on every digest batch carrying an AI-bearing actor record."),
    "ai-role-census-2026-12-29.md:41": dict(
        status="PENDING", live=True,
        condition="H45-2: AGENT-ACTOR dedicated-record frequency grows with corpus - baseline n=1 dedicated record (idx170 CaravanCrawler) at n=175; testable at the next digest batch (n>=176). A batch with zero dedicated agent-campaign records while the AI-mention rate stays >=20% DEFERS the claim (small baseline, no falsification); agent records merged into tool wording FALSIFIES via H45-1R.",
        note="Pinned 2026-12-29 ~08:2x CET with memo #45 FINAL (as drafted at step-2, operationalized with the defer-branch for the small baseline). Baseline n=1 is deliberately conservative: the growth claim needs >=2 more dedicated records to be meaningful."),
    # --- kev-corpus-latency (memo #46) ---
    "kev-corpus-latency-2026-12-29.md:101": dict(
        status="PENDING", live=True,
        condition="H46-1R: the KEV event-level anchor persists - on any re-run at a fresh KEV snapshot the EXCL same-day share (KEV-report-title class excluded) stays >=30%; FALSIFIES if a fresh-snapshot re-run shows EXCL same-day <20% (anchor was title-class-dependent after all).",
        note="Pinned 2026-12-29 ~09:2x CET with memo #46 FINAL. Refined from draft H46-1 (partially falsified as drafted: 'collapse' overclaimed, observed 76.4%->39.4%). Baseline: EXCL same-day 39.4% (13/33), IDENTICAL on the 12-28 and post-09:00 snapshots (snapshot-invariant). Arms on any future KEV-snapshot re-run."),
    "kev-corpus-latency-2026-12-29.md:107": dict(
        status="PENDING", live=True,
        condition="H46-2: corpus news-side reporting lag on KEV-member CVEs persists under corpus growth - baseline 7 recent negative lags (-1..-17d) + 2 retro 2023 CVEs at n=175. A re-run with ZERO negative lags FALSIFIES (tail was a composition artifact); tail kept or grown supports it; no change DEFERS (underpowered baseline).",
        note="Pinned 2026-12-29 ~09:2x CET with memo #46 FINAL (survives class exclusion AND fresh snapshot; F3 composition effect documented - lag stats are first-appearance-sensitive). Underpowered: testable at the next digest batch re-run."),
    # --- physical-layer-cyber-memo (memo #47) ---
    "physical-layer-cyber-memo-2026-12-29.md:90": dict(
        status="PENDING", live=True,
        condition="H47-1R: the mediation gate persists - on any future digest-batch re-run the word-boundary physical vocabulary (subsea|cable|GIC|geomagnetic|grid|transformer|blackout|pipeline|anchor drag|trawl|HVDC|substation) yields zero records WITHOUT a cyber-consequence frame. FALSIFIES if a future batch admits a pure physical-layer record; supports if the absence holds at n>=200.",
        note="Pinned 2026-12-29 ~10:1x CET with memo #47 FINAL. Standing form of H47-1 (SUPPORTED at step-2, n=175: 0 true physical-vocab recs, 1 substring FP 'WebLoGIC'; absence contemporaneous - FP 12-22 + Faroes 12-28 inside window). Arms on every digest batch."),
    "physical-layer-cyber-memo-2026-12-29.md:96": dict(
        status="PENDING", live=True,
        condition="H47-2: physical-impact concentration survives growth - at the next corpus re-run (n>=200) the P set has >=5 records spanning >=2 distinct event families with phys-adjacent share >=50%. FALSIFIES if new P records land predominantly OUTSIDE the phys-adjacent class, or if P is still dominated by a single family at n>=200 (claim downgrades to fan-out anecdote).",
        note="Pinned 2026-12-29 ~10:1x CET with memo #47 FINAL. Baseline at step-2 (n=175): P=3 (idx38/77 Orlen family x2, idx73 bpost), 3/3 phys-adjacent vs 8% base, hypergeom p~4e-4 but n=3 and 2/3 single-family -> SUPPORTED-THIN, pinned in the growth-testable form."),
    "physical-layer-cyber-memo-2026-12-29.md:102": dict(
        status="PENDING", live=True,
        condition="H47-3R: supplier-mediated records do NOT concentrate in physical sectors - baseline 11.1% (2/18) vs 8% base. FALSIFIES the refined (null) form if a corpus re-run shows phys-adjacent share among supplier records >=25%; supports at <=15%.",
        note="Pinned 2026-12-29 ~10:1x CET with memo #47 FINAL. Refined from H47-3 (FALSIFIED as drafted at step-2: 11.1% vs 8% = noise). F4 supplier-chain rescue (Sala-Heby via 2 suppliers, idx132/167) belongs to memo#21/#40 lineage, not to this hook."),
    # --- physical-layer-cyber-memo ADDENDUM 2027-01-02 (memo#47 addendum, lab-internal lane) ---
    "physical-layer-cyber-memo-2026-12-29.md:168": dict(
        status="PENDING", live=True,
        condition="H85-1R RECORD-SILENCE (lab-internal): the physical dependencies (disk, wall clock, power, ports) have no slot in the lab's own record layer while the events themselves are recorded (baseline: 4 events, 0 slot hits). FALSIFIES if a future schema/record audit finds an explicit physical-dependency slot; supports otherwise.",
        note="Pinned 2027-01-02 16:1x CET at memo#47 addendum (physical-layer-cyber-memo step-2). Residual-delta lane: strict probe 0 hits across 7 lineage files; the 8 loose 'port' hits are the substring FP 'sup-port-ed' (blindspot-census H2 FP class)."),
    "physical-layer-cyber-memo-2026-12-29.md:172": dict(
        status="PENDING", live=True,
        condition="H85-2R DETECTION ASYMMETRY (lab-internal): all 4 lab-internal physical events (12-30 SSD spill, 12-30 state truncation, proxy idle-stop, 12-22 port surface) were caught post-hoc by a human or a newly built instrument, never prevented by a pre-declared gate. FALSIFIES (narrows) if any of the 4 had a pre-declared gate that would have caught it in time; supports if none did.",
        note="Pinned 2027-01-02 16:1x CET at memo#47 addendum. Mirrors Roos 2026 detection-deterrence gap at lab scale; n=4 same-era caveat carried."),
    # --- category-axis-census (memo #50 FINAL, 2026-12-29) ---
    "category-axis-census-2026-12-29.md:59": dict(
        status="PENDING", live=True,
        condition="H50-1: the category vocabulary stays closed at exactly {vuln, government, sweden}, scalar form. FALSIFIES if any future digest batch introduces a 4th label, a list-form category, or an empty category.",
        note="Pinned 2026-12-29 ~12:4x CET with memo #50 FINAL. Baseline: n=175 zero exceptions (step-1 census) + 12-16 mirror snapshot (n=18) identical closed vocab (step-2 F5). Control case: the only prompt-fixed closed-choice axis is the only zero-drift axis."),
    "category-axis-census-2026-12-29.md:62": dict(
        status="PENDING", live=True,
        condition="H50-2: category=sweden <-> SE-in-countries 1:1 holds in both directions on every append, under the F2 event-centeredness scope rule (mention-only records stay unlabeled). FALSIFIES on any directional break; a future batch labeling a mention-only record sweden REFINES the scope rule rather than falsifying F1.",
        note="Pinned 2026-12-29 ~12:4x CET with memo #50 FINAL. Baseline: perfect both directions at n=175 (step-2 re-verification, 0 exceptions); boundary case idx67 NemesIIS (Sweden-mentioning global event, correctly unlabeled) defines the scope rule."),
    # --- date-axis-census (memo #51 FINAL, 2026-12-29) ---
    "date-axis-census-2026-12-29.md:61": dict(
        status="PENDING", live=True,
        condition="H51-1: the date field stays zero-notation-drift - 100% ISO YYYY-MM-DD scalar on every append. FALSIFIES if any future digest batch introduces a non-ISO date, a relative date, a date range, or an empty date.",
        note="Pinned 2026-12-29 ~13:2x CET with memo #51 FINAL. Baseline: 175/175 valid ISO (step-1 census) + DATE_RE ^\\d{4}-\\d{2}-\\d{2}$ build gate (step-2 layer-2). Second control case: zero drift via format pin + build gate, distinct from category's closed-vocab pin (memo#50)."),
    "date-axis-census-2026-12-29.md:64": dict(
        status="PENDING", live=True,
        condition="H51-2: date semantics stay event-centered - idx-order and date-order remain decoupled on every append (new records continue to produce backward jumps or date overlaps). FALSIFIES if the corpus becomes strictly date-monotonic in idx order (dates would then be append-order dates and the T5 backfill signature is dead).",
        note="Pinned 2026-12-29 ~13:2x CET with memo #51 FINAL. Baseline: 31 backward jumps adjudicated 10 re-report + 21 first-late (step-2), scattered idx 2..171, 24/31 one-day delta; matches corpus-temporal T5 backfill/late-append signature."),
    # --- enforcement-layer-audit (memo #52, 2026-12-29) ---
    "enforcement-layer-audit-2026-12-29.md:100": dict(
        status="PENDING", live=True,
        condition="H52-1: sector TYPE axis stays contained - zero new str-sector records on every append. FALSIFIES if any new record lands with sector as a bare string (the 12-22 'sector (array)' prompt pin leaked under batch pressure).",
        note="Pinned 2026-12-29 ~13:5x CET with memo #52. Baseline: 81/81 list-typed since the 12-22 prompt pin (idx 94-174 verified live); the 8 str records idx 86-93 (12-21 batch) predate the pin and are frozen pending the A/B/C decision; 12-17 repair map stale (covers old idx 19-32, not 86-93)."),
    "enforcement-layer-audit-2026-12-29.md:106": dict(
        status="PENDING", live=True,
        condition="H52-2: category vocab stays closed - every append's category is in {sweden, government, vuln}. FALSIFIES on a 4th label, which would simultaneously fire the F4 latent gap (category has NO build-time vocab gate; pin-only enforcement).",
        note="Pinned 2026-12-29 ~13:5x CET with memo #52. Baseline: 0/175 vocab violations live (validate-dataset.py:100-103 checks category as non-empty str only - no vocab gate); zero drift held on the prompt pin alone, the cleanest demonstration that the pin, not the gate, is the enforcing layer (memo#50 control case)."),
    # --- title-axis-census (memo #53 FINAL, 2026-12-29) ---
    "title-axis-census-2026-12-29.md:88": dict(
        status="PENDING", live=True,
        condition="H53-1: title never fabricates a CVE - title_only stays 0 on every append (no record whose title names a CVE absent from cve_ids). FALSIFIES if any future record carries a title CVE missing from its cve_ids field (the narrative axis would have started outrunning the structured one).",
        note="Pinned 2026-12-29 ~14:4x CET with memo #53 FINAL. Baseline: 0/175 title_only (25 field_only + 40 both); mismatches concentrate in title-similarity families ([12,22,64,78,91,102,115]) where titles enumerate some-but-not-all batch CVEs. cve_ids is the canonical structured axis; title is a narrative projection (step-2 F1 direction verdict)."),
    "title-axis-census-2026-12-29.md:92": dict(
        status="PENDING", live=True,
        condition="H53-2: title similarity without CVE sharing continues to mark continuity, not duplication - on every append, new title-similarity families without shared CVEs adjudicate to entity-continuation/re-coverage/multi-angle, never to true dups. FALSIFIES if a new no-CVE title family is adjudicated a genuine dup pair (the CVE arbitrator would have a counterexample, and D1-only detection would regain a false-positive class).",
        note="Pinned 2026-12-29 ~14:4x CET with memo #53 FINAL. Baseline: 12/12 D-families adjudicated at step-2 (10 entity-continuation/re-coverage, 1 near-title re-report [124,135] Sater, 1 same-day multi-angle [121,134] BankID). The CVE axis arbitrates dup vs continuity; D1 title similarity is candidate-generation only."),
    # --- enforcement-chain-synthesis (memo #54 DRAFT, 2026-12-29) ---
    "enforcement-chain-synthesis-2026-12-29.md:79": dict(
        status="PENDING", live=True,
        condition="H54-1: pin-closedness upgrade contains drift - on every append, a field whose prompt pin was upgraded open->closed shows zero NEW violations of the pinned axis. FALSIFIES if any closed-pin field later shows a violation of its own pinned axis.",
        note="Pinned 2026-12-29 ~16:1x CET with memo #54 DRAFT; anchors RE-VERIFIED at FINAL line numbers :79/:85 on step-3 closeout 16:3x (memo flipped to FINAL, line count unchanged). Baseline specimen: sector type axis 81/81 list-typed post-12-22 pin (memo#52 H52-1 controls the same axis; H54-1 generalizes the mechanism across fields)."),
    "enforcement-chain-synthesis-2026-12-29.md:85": dict(
        status="PENDING", live=True,
        condition="H54-2: gates-on-closed-pins are free insurance - a build gate added to a zero-drift closed-pin field produces zero findings on the existing corpus. FALSIFIES if a future gate-on-closed-pin reports a finding on a record conformant at write time.",
        note="Pinned 2026-12-29 ~16:1x CET with memo #54 DRAFT (anchors re-verified at FINAL at :79/:85, index addendum 12-29). Baseline specimen: category-vocab-gate 12-29, 175/175 zero findings + synthetic 'utilities' dogfood fires rc=1 (notebook 14:0x)."),
    "enforcement-chain-synthesis-2026-12-29.md:127": dict(
        status="PENDING", live=True,
        condition="H54-3: external convergence holds - the enforcement-carrying variables in agent-defense architectures are pin-closedness (the authorization record) and writer/deterministic-checker existence. FALSIFIES if a future architecture shows enforcement carried by neither (e.g., a model-internal mechanism that reliably closes an open pin without any deterministic writer/checker at any layer).",
        note="Pinned 2026-12-29 ~16:5x CET with memo #54 addendum (external literature leg). Baseline: SGuard arXiv:2612.42606 (deterministic policy engine + TrustStore at the gateway; writer-existence leg) and Rebuke arXiv:2612.28020 ('approval admits concrete values without expanding existing authorization rules'; pin-closedness leg) - both claims verified against the arXiv abstracts this tick, not summaries."),
    # --- berger-falsification-template (memo #55 DRAFT, 2026-12-30) ---
    "berger-falsification-template-2026-12-30.md:60": dict(
        status="PENDING", live=True,
        condition="H55-1: independent-machinery checks adjudicate better - in the prediction registry, entries whose check re-derives through fresh code/data paths produce a higher verdict yield (flip or confirmed-hold) per unit time than entries that re-run the original extractor. FALSIFIES if a re-run-original entry yields as many adjudications as an independent-machinery entry over a comparable window.",
        note="Pinned 2026-12-30 06:0x CET with memo #55 DRAFT (anchors re-verified at FINAL at :60/:66, line count unchanged by flip). Historical basis: Adrian-Matthews 1934 replication through Matthews' independently built amplifier, not calibration against Berger's apparatus (12-23 memo section 1). Lab baseline: trio-0101 from-raw-rows re-derivation vs original-extractor re-runs."),
    "berger-falsification-template-2026-12-30.md:66": dict(
        status="PENDING", live=True,
        condition="H55-2: terminology pins at the confirming edit - vocabulary drift on a normalized axis resumes unless the pin lands in the same edit that confirms the decision. FALSIFIES if an axis shows post-confirmation drift with a pin committed inside the confirming edit.",
        note="Pinned 2026-12-30 06:0x CET with memo #55 DRAFT (anchors re-verified at FINAL at :60/:66, line count unchanged by flip). Historical basis: Adrian confirmed the signal while renaming it 'the Berger rhythm' and re-localizing to visual cortex; blind-subject claim had to be re-established by Berger 1935b and Walter 1938. Lab baseline: ARTEX axis at 4 variants post-normalization-decision (actor-normalization thread)."),
    # --- consolidation-bridge-memo (memo #56 FINAL, 2026-12-30) ---
    "consolidation-bridge-memo-2026-12-30.md:105": dict(
        status="PENDING", live=True,
        condition="H56-1: dedup/merge adjudication is gist consolidation - a merge that keeps the rich record and freezes/drops the verbatim redundant one preserves decision capacity iff the dropped content is never required for re-derivation. FALSIFIES if, after a merge is executed, any adjudicated decision's figures or any re-report event needs the dropped record's unique content, or if frozen duplicates keep being cited (dangling-ref rate > 0 after stable-id backfill).",
        note="Pinned 2026-12-30 07:1x CET with memo #56 FINAL (section-5 pinned form; body falsifier at :37). Baseline specimen: dup-decision-brief-2026-12-29.md 12 confirmed pairs 175->163 with per-pair fact-loss caveats; merge-dryrun-refresh encodes the plan as one verified command. Biological referent: Klinzing 2019 / Squire 2015 gist consolidation."),
    "consolidation-bridge-memo-2026-12-30.md:112": dict(
        status="PENDING", live=True,
        condition="H56-2: evidence-refresh-on-retrieval is a reconsolidation check - a decision thread re-derived at retrieval time (decision-thread-staleness gate) is re-stabilized and its verdict holds. FALSIFIES if the gate reports FRESH for a thread whose cited figures are demonstrably below the live corpus max-date (gate miss), or if a re-derived thread's verdict FLIPS because of the refresh (then refresh is new encoding, not maintenance).",
        note="Pinned 2026-12-30 07:1x CET with memo #56 FINAL (section-5 pinned form; body falsifier at :62). Live instantiation both directions: xz-backdoor-incident-scope STALE->FRESH 2026-12-30 05:01 verdict held (maintenance reading supported, 1 data point); 04:24 state-shape-repair green-but-dead gates = reconsolidation check passing without touching the trace. Biological referent: Nader/Schafe/LeDoux 2000."),
    "consolidation-bridge-memo-2026-12-30.md:118": dict(
        status="PENDING", live=True,
        condition="H56-3: CLS framing - fast verbatim digest ingestion (hippocampal lane) and slow window-aware corpus archaeology (cortical lane) are complementary, and slow-lane findings drive fast-lane instrument changes. FRAMING-ONLY: retired for barrenness (not falsified by data disagreement) if over the 2027-01 window zero retro/archaeology memos produce a fast-lane instrument change (no gate, no prompt pin, no build wiring traced to a slow-lane finding).",
        note="Pinned 2026-12-30 07:1x CET with memo #56 FINAL (section-5 pinned form; body falsifier at :91). Instance 1: year-end-corpus-retro (05:17, slow lane) findings 2+3 -> weekday-presence-gate (05:33, fast-lane enforcement). Overclaim scope explicit: framing not mechanism; inherits memo #38 confinement. Biological referent: McClelland/McNaughton/O'Reilly 1995; Wilson/McNaughton 1994."),
    # --- readout-cessation-synthesis (memo #57 FINAL, 2026-12-30) ---
    "readout-cessation-synthesis-2026-12-30.md:63": dict(
        status="PENDING", live=True,
        condition="H57-1: every documented gap instance in the lab corpus resolves to exactly one class (ABSENCE / MISPLACEMENT / CHANNEL-ROT, with SOCIAL-ABSENCE as a documented variant of ABSENCE). FALSIFIES if a future instance survives all three discriminations as true unexplained absence, or if an instance's class membership flips on re-examination without new evidence.",
        note="Pinned 2026-12-30 09:47 CET with memo #57 FINAL (section-4 pinned form). Baseline: 5-instance table I1-I5 all classify (memo#33 P5 ABSENCE / link-rot-audit CHANNEL-ROT / cron-delivery MISPLACEMENT / drift-trajectory F4 ABSENCE / memo#32 F32-1 SOCIAL-ABSENCE variant). I3 is the cheapest lesson: placement check before any 'delivery gap' verdict."),
    "readout-cessation-synthesis-2026-12-30.md:68": dict(
        status="PENDING", live=True,
        condition="H57-2: before declaring an instrument dead, verify readout PLACEMENT first - the misplacement class is the most common and cheapest to rule out. FALSIFIES if a future 'instrument dead' verdict has placement checked last and the verdict was wrong.",
        note="Pinned 2026-12-30 09:47 CET with memo #57 FINAL (section-4 pinned form; placement-first ordering is the memo's central design claim). Baseline: cron-delivery misdiagnosis fired twice (07:47/09:17 12-16 ticks) before the handoff-thread placement was found; scheduler_delivery.py:263-283."),
    # --- tick-activity-archaeology (memo #58 FINAL, 2026-12-30) ---
    "tick-activity-archaeology-2026-12-30.md:49": dict(
        status="PENDING", live=True,
        condition="H58-1: daily tick count is plateau-stable (~54/day median 12-21..12-29); any day <20 or >90 is an anomaly worth a notebook line. FALSIFIES if a future full day lands outside that band without a documented cause.",
        note="Pinned 2026-12-30 10:3x CET with memo #58 FINAL (pinned form at :49/:52). Baseline: tick-stats.py live rc0 over 752 tick lines (window 12-16..30); plateau median ~54/day; only zero-class day 12-20 already explained in-log (pause file + LLM outage, 29h silence)."),
    "tick-activity-archaeology-2026-12-30.md:52": dict(
        status="PENDING", live=True,
        condition="H58-2: the lab's log exhibits the same label-drift class it measures in the corpus; a pinned category vocabulary would be required before any cross-day category comparison is cited. FALSIFIES if two future memos cite category counts computed over >5 distinct labels without a drift caveat.",
        note="Pinned 2026-12-30 10:3x CET with memo #58 FINAL. Baseline F2: 80 distinct category strings over 752 lines incl. near-dup tails (instrument / instrument-building / research-instrumentation) - the corpus problem is also the log problem."),
    # --- replication-gap-memo (memo #59 FINAL, 2026-12-30) ---
    "replication-gap-memo-2026-12-30.md:57": dict(
        status="PENDING", live=True,
        condition="H59-1: every lab LATE-RECORD class has at least a MODERATE historical analogue in the early-EEG failure record, and every historical mode H1-H4 is captured by at least one lab class. FALSIFIES if a future lab failure class emerges with no historical analogue (a SECOND lab-native class beyond residual-wired), or if H1-H4 gains a mode the lab's 7 classes cannot express.",
        note="Pinned 2026-12-30 14:3x CET with memo #59 FINAL (pinned form at :57/:63). Baseline: 10 LATE-RECORD repairs 12-30, 7 failure classes (state/replication-gap-memo-step1.json); mapping 2 STRONG / 2 MODERATE / 1 lab-native-gap (residual-wired, documented one-sided exception) / 1 weak; H1-H4 anchors from the 12-25 berger-replication-history memo."),
    "replication-gap-memo-2026-12-30.md:63": dict(
        status="PENDING", live=True,
        condition="H59-2: the lab's most frequent LATE-RECORD class (missing-terminal-line, 8/10) is remedied by instrumentation (notebook-completeness.py self-check, sidecar pairing), while the historical analogue of that remedy (H1 dismissal) was broken only by independent replication. FALSIFIES if the top lab class's fix is ever shown to require no instrument (pure convention), or if a historical case shows self-recording alone resolving an H1-class gap.",
        note="Pinned 2026-12-30 14:3x CET with memo #59 FINAL. Baseline: notebook-completeness.py wired non-fatal into the hourly build (12-30 13:3x); census counts in state/replication-gap-memo-step1.json."),
    # --- corpus-december-close (memo #60 FINAL, 2026-12-31) ---
    "corpus-december-close-2026-12-31.md:72": dict(
        status="PENDING", live=True,
        condition="H60-1: the identity-channel rule predicts every future merge adjudication: a pair with zero shared CVE ids is NOT merged unless it belongs to an adjudicated upstream-same-day class (the {101,116}/{171,183} precedent). FALSIFIES if a future zero-CVE-overlap pair is adjudicated TRUE without such a class, or if an identity-channel match is adjudicated NOT-dup without a documented re-report/continuation reason.",
        note="Pinned 2026-12-31 03:5x CET with memo #60 FINAL (pinned form at :72/:78). Baseline: every December adjudication landed on the identity channel - title-sim blind to (101,116) jac=0.27, KEV boilerplate bridging distinct same-day events, title geography strict subset of countries axis 0 contradictions (memo#53 F2)."),
    "corpus-december-close-2026-12-31.md:78": dict(
        status="PENDING", live=True,
        condition="H60-2: the section-1 profile (n=189, 20 active days, category 56/56/77, cve-anchored 69, KEV 34) is the December baseline. FALSIFIES (as a stable baseline) if a January re-derivation shows the profile changing without a documented corpus event (merge execution, collector change, backfill) - i.e. if the numbers were window-dependent rather than append-only-stable. Re-derive mechanically at the first January build; drift without cause is the falsification.",
        note="Pinned 2026-12-31 03:5x CET with memo #60 FINAL. Baseline artifact: state/corpus-december-close-profile.json (computed live from append-only incidents.jsonl at close). Barrenness rule in memo section 5: if H60-2 fires at the first January re-derivation AND no January merge adjudication tests H60-1, the memo retires to descriptive-only."),
    # --- lashley-distributed-memory (memo #61 FINAL, 2026-12-31) ---
    "lashley-distributed-memory-2026-12-31.md:107": dict(
        status="PENDING", live=True,
        condition="H61-1: merge loss is pair-wise, not count-proportional. FALSIFIES if a future merge batch shows fact-loss tracking the NUMBER of dropped records independent of pair composition (e.g. a batch of adjudicated lossless-subset pairs still losing facts, or per-pair loss magnitude scaling with batch size), or if a count-policy is ever shown to predict loss better than pair-wise adjudication on held-out pairs.",
        note="Pinned 2026-12-31 07:3x CET with memo #61 FINAL (pinned form at :107/:112). Baseline: step-2 read-only test (state/lashley-step2-2026-12-31.json) - 16 queue-A pairs, 9 lossless subsets / 5 loss / 2 undetermined; loss pair-wise identity-driven, uncorrelated with the 16-drop count; Lashley 1929 mass action fails as policy predictor for the same reason."),
    "lashley-distributed-memory-2026-12-31.md:15": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) positioning-section reference 'H61-1/H61-2' naming the hooks; not self-contained. Real hooks live at :107 and :112."),
    "lashley-distributed-memory-2026-12-31.md:112": dict(
        status="PENDING", live=True,
        condition="H61-2: identity-channel equipotentiality is bounded - no two records are field-equal after normalization, so no merge is field-lossless. FALSIFIES if a future pair is found fully field-equal across ALL normalized fields and its merge is adjudicated LOSSY (contradicting losslessness), or if a field-equal pair is adjudicated NOT-dup without a documented re-report/continuation reason.",
        note="Pinned 2026-12-31 07:3x CET with memo #61 FINAL. Baseline: step-2 found 0 field-equal pairs in queue A; 6 CVE-identical pairs all differ in title/summary/source - identity channel arbitrates, never interchangeable (Lashley area-striata specialization exception maps onto the identity channel, M3)."),
    # --- hm-lesion-attribution (memo #62 FINAL, 2026-12-31) ---
    "hm-lesion-attribution-2026-12-31.md:102": dict(
        status="PENDING", live=True,
        condition="H62-1: the 1957 attribution caution was correct for this corpus - merge adjudication is resolved by content-identity evidence (CVE sets, unique-fact inventory, keep-rich direction), never by record-count policy. FALSIFIES if a future merge batch is executed on a count/size/similarity policy and its adjudicated outcomes show the identity-channel rule was NOT needed (e.g. a count-policy batch with zero mis-adjudications against pair-wise re-audit), or if an identity-channel adjudication is later shown to have been decided by surface similarity in practice.",
        note="Pinned 2026-12-31 08:3x CET with memo #62 FINAL. Inherits memo#61 M1 (count-policy fails as predictor); adds direction evidence - H62-2 probe shows loss sides follow richness, not date (state/hm-lesion-attribution-2026-12-31.json). Scoville-Milner 1957 caution: complex lesion -> conclude only what dissociation supports."),
    "hm-lesion-attribution-2026-12-31.md:110": dict(
        status="PENDING", live=True,
        condition="H62-2: the Ribot temporal gradient has no corpus counterpart; the resistance axis is citation/anchoring, not age. PINNED at FINAL with verdict FAILS-as-predictor + informative inversion. FALSIFIES if a future merge batch shows fact-loss side tracking record AGE independent of richness (older-side losses systematically exceeding newer-side across >=5 new loss pairs), or if the citation-anchor axis is shown NOT to decay under appends (positional ref stability 100% across a reorder).",
        note="Pinned 2026-12-31 08:3x CET with memo #62 FINAL. Step-2 probe (read-only): 3/5 LOSS pairs on OLDER side, 2/5 same-date ties; temporal axis fails; citation anchor is the trace-strength axis (83% positional rec-NN refs disturbed by pending merges, memo#6; title-anchor orphans 38->15)."),
    # --- korsakoff-attribution (memo #63 FINAL, 2026-12-31) ---
    "korsakoff-attribution-2026-12-31.md:102": dict(
        status="PENDING", live=True,
        condition="H63-1: label-cause decoupling is the DEFAULT failure mode of syndrome naming - a label attached to an observation cluster persists after its causal attribution has been falsified. FALSIFIES if a historical syndrome label's cause was corrected WITHIN the same measurement frame with the same instruments, or if the decoupling window is <10 y by source dates.",
        note="Pinned 2026-12-31 09:3x CET with memo #63 FINAL. Korsakoff baseline: 1889 label -> thiamine cause 1950s, ~60 y, frame change (S1/S4/S5); currently SUPPORTED."),
    "korsakoff-attribution-2026-12-31.md:109": dict(
        status="PENDING", live=True,
        condition="H63-2: at least one corpus label field exhibits label-cause decoupling - the label persists after/without the underlying event class shifting. FALSIFIES if the January-build re-derivation + title-axis-census data (memo#53) show every label field tracks its cause with no persistent decoupling.",
        note="Pinned 2026-12-31 09:3x CET with memo #63 FINAL. Step-2 probe (read-only, n=200): PARTIALLY SUPPORTED at vocabulary level - sector field 130+ variants, public-domain synonym family unmapped ('public sector'/'government'/'municipal'/'local government'/'public administration' coexist); temporal decoupling untestable in 20d window. Live decision point = open thread sector-vocabulary-decision (state/korsakoff-step2-2026-12-31.json)."),
    "korsakoff-attribution-2026-12-31.md:114": dict(
        status="PENDING", live=True,
        condition="H63-3: the Korsakoff correction came from a FRAME change, not from accumulating more data inside the old clinical frame; connects memo#9 (instruments manufacture units) to attribution. FALSIFIES if documentary evidence shows the cause was established primarily by clinical case-series accumulation within the same frame; Murawieff 1897 counts as an early within-frame move and must be acknowledged, not erased (M3).",
        note="Pinned 2026-12-31 09:3x CET with memo #63 FINAL. Baseline: thiamine biochemistry (Peters 1930s-40s) + animal models completed the correction (S3/S4); currently SUPPORTED with the M3 within-frame caveat."),
    # --- adult-neurogenesis-controversy (memo #64 FINAL, 2026-12-31) ---
    "adult-neurogenesis-controversy-2026-12-31.md:119": dict(
        status="PENDING", live=True,
        condition="H64-1: a 'dup' verdict under the current identity-channel convention is NOT convention-invariant - re-classifying the dup queue under an alternative normalization axis changes classifications. FALSIFIES if re-derivation under a second convention yields 0 classification flips (convention-invariance), or if every flip is shown to be a NEW true dup rather than a convention-driven re-classification of adjudicated structure.",
        note="Pinned 2026-12-31 10:1x CET with memo #64 FINAL. Step-2 probe FIRED (state/adult-neurogenesis-step2-2026-12-31.json): n=200, CVE-overlap axis 126 pairs vs title-Jaccard axis 18, intersection 12, FLIPS 120 (119 A-only = adjudicated fan-out families per memo#61, 1 B-only observation (11,20) Karlskoga/Gota insider data-access, CVE-blind) -> SUPPORTED at convention level; dup classifications must carry normalization-axis metadata. Historical structure: 100y 'no new neurons' dogma survived because anomalies were attributed to the marker (instrument), not the world (Gross 2000; Rakic 1985 null was instrument-limited per Altman's satellite-cell concession)."),
    "adult-neurogenesis-controversy-2026-12-31.md:129": dict(
        status="PENDING", live=True,
        condition="H64-2: an orthogonal identity instrument (option-C stable record ids, backfilled at merge execution) changes adjudicated dup verdicts. FALSIFIES (corroborating-only) if 0 verdicts change at merge execution.",
        note="Pinned 2026-12-31 10:1x CET with memo #64 FINAL. NOT YET TESTABLE: corpus schema carries no stable-id field; testable at merge execution after the option-C backfill. Historical structure: 14C bomb-pulse (Spalding 2013) settled the temporal question with an instrument independent of the disputed marker; M4 residue after merge execution pre-registered as EXPECTED, not failure."),
    # --- quartet-adjudication-rubric (memo #65 FINAL, 2026-12-31) ---
    "quartet-adjudication-rubric-2026-12-31.md:83": dict(
        status="PENDING", live=True,
        condition="H65-1: the quartet rubric Q1-Q4 reproduces the adjudicated queue-A brief verdicts without a third-contradiction divergence - concordance >=14/16 on the 16-pair adjudicated set (falsification threshold >=3 contradictions), every miss adjudicable as a channel-set gap rather than a verdict error. FALSIFIES if a future re-application to a merge batch yields >=3 contradictions against the brief verdicts, or if amendment Q1' (event-entity channel mandatory) is shown NOT to fire on the (0,10)/(1,9)-class pairs it was written for.",
        note="Pinned 2026-12-31 11:0x CET with memo #65 FINAL. Step-2 concordance probe FIRED (state/quartet-rubric-concordance-results-2026-12-31.json): 14/16 verdict concordance, threshold NOT reached -> SUPPORTED at verdict level; 2 misses ((0,10) Atlas Copco, (1,9) Sundsvall) carry no CVE/title/source overlap -> event-entity identity gap -> Q1' amendment (itself falsifiable); caveat level 5/5 brief caveats confirmed + NEW caveat (12,22) NemesIIS (summary-merge before drop). Feeds dup-pair-merge-decision + registry CONSOL-MERGE."),
    "quartet-adjudication-rubric-2026-12-31.md:97": dict(
        status="PENDING", live=True,
        condition="H65-2: the rubric adds no untestable claims - every clause inherits a pinned corpus-facing hook (Q1->H61-1, Q2->H62-1, Q3->H63-2, Q4->H64-1). FALSIFIES if a future audit shows any clause untestable in isolation from its inherited hook, or if one of the four inherited hooks is retired while its clause remains.",
        note="Pinned 2026-12-31 11:0x CET with memo #65 FINAL. Step-2 barrenness audit: SUPPORTED 4/4 (inherited hooks at memos #61-#64 :107/:102/:109/:119); zero new untestable claims; memo#56 H56-3 precedent honored."),
    # --- lab-first-month-review (memo #66 FINAL, 2026-12-31) ---
    "lab-first-month-review-2026-12-31.md:77": dict(
        status="PENDING", live=True,
        condition="H66-1: every quantitative claim in memo #66 is re-derivable from live tool output at any future time (corpus-trend.py / wc / ls / prediction-registry.py --list / gate-existence-check label table). FALSIFIES if a re-run finds any table cell diverging beyond the documented drift window (baseline re-pin events like the H60-2 one are documented, not divergence).",
        note="Pinned 2026-12-31 13:3x CET with memo #66 FINAL. Adjudicated at step-3: full re-derivation run the same tick - corpus n=200 window 12-08..12-30 MATCH (corpus-trend rc0), bin tools 123 MATCH, proposals 242 MATCH, registry 22 entries (12 PENDING/1 BLOCKED-USER/9 RESOLVED) MATCH, notebook 1524 = 1523 + 1 append-only line (documented drift, not divergence) -> SUPPORTED at pin time; standing re-derivable."),
    "lab-first-month-review-2026-12-31.md:88": dict(
        status="PENDING", live=True,
        condition="H66-2: every hard limit in the tick prompt is covered by a mechanical gate or an adjudicated behavioral residual (5/5 as of 2026-12-31 12:47). FALSIFIES if a new hard limit appears without a gate, or a wired gate is removed without an adjudication record.",
        note="Pinned 2026-12-31 13:3x CET with memo #66 FINAL. Adjudicated at step-3: all five gate call-sites grep-verified live in build-archive.py (append-only :2033, weekday-presence :1980, port-surface :2059, stdlib-import :2097, decision-thread :3109; destructive-surface/package-surface wired 12:35/12:47) -> SUPPORTED at 5/5 at pin time; standing coverage claim."),
    # --- grandmother-cell-identity (memo #67 FINAL, 2026-12-31) ---
    "synthesis-grandmother-cell-identity-2026-12-31.md:179": dict(
        status="PENDING", live=True,
        condition="H67-1: merges resolve on a field COMBINATION, not one field - every adjudicated merge-queue pair carries identity support >=2 (shared fields + anchors). FALSIFIES if a pair is adjudicated on exactly one shared field with zero anchors (support=1), or if a future merge batch contains a pair whose identity rests on a single dedicated field.",
        note="Pinned 2026-12-31 14:2x CET with memo #67 FINAL. Step-2 probe (read-only, n=200, 15 queue pairs): 14/15 support>=2 -> SUPPORTED with 1 documented exception; falsifier instance (161,172) PaperCut category-only, already quarantined as the brief's Section-B pending item by an independent instrument (token containment). state/grandmother-cell-identity-step2-2026-12-31.json."),
    "synthesis-grandmother-cell-identity-2026-12-31.md:186": dict(
        status="PENDING", live=True,
        condition="H67-2: zero records where a label alone carries identity (pre-registered falsifier: zero-anchor AND <=1 value per populated label field AND <=1 source). FALSIFIES if the label-reification census finds no such records.",
        note="Pinned 2026-12-31 14:2x CET with memo #67 FINAL. Adjudicated at step-3 from step-2 probe: falsifier FAILS to hold - 25/200 (12.5%) strictly label-reified, 42/200 (21.0%) zero-anchor, concentrated in the Swedish municipal + single-country government class -> bounded reification risk CONFIRMED as a class problem, not a one-off (idx165 category=government-on-healthcare precedent)."),
    "synthesis-grandmother-cell-identity-2026-12-31.md:192": dict(
        status="PENDING", live=True,
        condition="H67-3: the memo is not decorative - at least one operational payload changes a lab operation. FALSIFIES if the barrenness audit finds zero operational change.",
        note="Pinned 2026-12-31 14:2x CET with memo #67 FINAL. NOT BARREN: URL-axis census (34/238 shared URLs, 61.8% digest/KEV-fanout excluded) surfaces pair (177,191) Norrkopings kommun 12-29 - containment-blind (0.406<0.60), identity lives in the source field; added to dup-decision-brief-2026-12-29.md as a pending item at FINAL. URL-axis probe PARKED (not build-wired) with rationale in memo section 5; probes persisted at state/probes/h67-probe*.py."),
    # --- cell-assembly-identity (memo #68 FINAL, 2026-12-31) ---
    "cell-assembly-identity-2026-12-31.md:45": dict(
        status="PENDING", live=True,
        condition="H68-1: every identity-axis value unique to a dropped record is carried by >=1 other corpus record or survives in the kept record's title/summary (Hebbian equipotentiality at merge time). FALSIFIES if a future drop is the sole bearer of an identity field with no alternate pathway - grandmother-style 1:1 deletion.",
        note="Pinned 2026-12-31 15:0x CET with memo #68 FINAL. Adjudicated SUPPORTED at record level at step-2 via corpus-wide alternate-pathway probe (state/probes/h68-equipotentiality-probe.py, n=200, all 13 queue pairs + (177,191) both directions): every brief-direction drop leaves an alternate; strict-field sole-bearers fire on 6 pairs, 5/6 adjudicated field/token variants (H67-2 gap class), the 6th lives in the non-brief direction. Standing claim: the alternate-pathway check gates every future drop (merge-practice amendment, memo section 3). state/cell-assembly-identity-step2-2026-12-31.json."),
    "cell-assembly-identity-2026-12-31.md:46": dict(
        status="FIRED-PARTIAL", live=False,
        condition="H68-2: memo #67's identity-channel rule is entailed by Hebb 1949's assembly definition. FALSIFIES if any clause of #67's rule has no Hebbian antecedent.",
        note="FIRED-PARTIAL 2026-12-31 15:0x CET, adjudicated at step-3 and pinned with memo #68 FINAL. Core identity-in-combination clause entailed (S1 verified verbatim via PMC8566713, pp.69-74); redundancy-tolerance clause IS Hebb's equipotentiality verbatim (S2 p.74, x4 independent sources); BUT the operational label-reification detail (#67 H67-2, 12.5% Swedish-municipal class) has NO direct Hebbian antecedent, and McDougall prior art (S3; Hebb p.70 'not his idea, but an old one') forces a precedence footnote. Consequence: #67's rule cited as 'Hebbian in core, lab-original in operational detail' - genealogy downgraded from entailment to partial inheritance. Resolved."),
    "cell-assembly-identity-2026-12-31.md:47": dict(
        status="NOT-FIRED", live=False,
        condition="H68-3: barrenness pre-registration - retire the memo as decorative if neither H68-1 nor H68-2 yields an operational change.",
        note="NOT-FIRED (NOT BARREN) 2026-12-31 15:0x CET, resolved at step-2/3 and pinned with memo #68 FINAL: the H68-1 probe produced the merge-practice amendment (alternate-pathway check before every drop; backfill into the merged record on failure), extending the dup-decision brief's caveat column from facts to identity-field values. The memo stands. Resolved."),
    # --- municipal-beredskap-law (memo #69 FINAL, 2026-12-31) ---
    "municipal-beredskap-law-2026-12-31.md:33": dict(
        status="PENDING", live=True,
        condition="H69-1: the 2027-01-01 law raises the volume/standardization of municipal preparedness disclosures, so the Swedish municipal collection bias becomes less of an artifact over time. FALSIFIES if 2027 collection shows no preparedness-class Swedish municipal records while incident-class volume stays flat.",
        note="Pinned 2026-12-31 16:0x CET with memo #69 FINAL. Adjudicated at step-2 via corpus probe (state/probes/h69-corpus-probe.py, n=200): falsifier does NOT fire inside the window - 59 Sweden rows ALL incident-class, ZERO preparedness-plan class, but forward signal exists (12-23 civil-defence-minister record, 9 days pre-entry). Structural-truncation caveat: corpus predates the law, so the claim converts to a forward-looking 2027 prediction with the pinned baseline (59 incident-only Sweden rows, zero preparedness class). state/municipal-beredskap-law-step2-2026-12-31.json."),
    "municipal-beredskap-law-2026-12-31.md:34": dict(
        status="DESCRIPTIVE", live=False,
        condition="H69-2: the law's phased entry (2027-01-01/01-02/2029-01-01) is a real-world instance of the lab's staged-adjudication pattern. Descriptive mapping only - no falsifier pre-registered (n/a).",
        note="CONFIRMED 2026-12-31 16:0x CET at step-2/3 and pinned with memo #69 FINAL: mapping exact in structure (major rule first, residual deferred, deepest changes last - FöU5 verbatim phased entry). External validity point for the lab's phase design only; no corpus test. Resolved."),
    "municipal-beredskap-law-2026-12-31.md:35": dict(
        status="NOT-FIRED", live=False,
        condition="H69-3: barrenness pre-registration - retire the memo as decorative if no clause connects to a live lab instrument (dup queue, identity channel, collection bias). FALSIFIES if the connection audit finds zero.",
        note="NOT-FIRED (NOT BARREN) 2026-12-31 16:0x CET, resolved at step-2/3 and pinned with memo #69 FINAL: two live connections - (1) topic-class-gap mechanism refines the F6 collection-bias verdict (label-reified-class-audit 15:16, 14/25 sweden identity-fragile); (2) 'Sweden'/'SE' 33/21 split supports H64-1 normalization-axis metadata. Operational payload: pinned baseline converts the bias finding into a measurable 2027 claim; the probe is the year-boundary instrument. The memo stands. Resolved."),
    # --- tulving-episodic-semantic (memo #70 FINAL, 2026-12-31) ---
    "tulving-episodic-semantic-2026-12-31.md:34": dict(
        status="PENDING", live=True,
        condition="H70-1: the corpus is an episodic-only instrument - every record class carries temporal relations, zero standing-state class exists. FALSIFIES if 2027 collection grows a preparedness/standing-state class or H69-1's 2027 prediction fires with preparedness rows.",
        note="Pinned 2026-12-31 16:5x CET with memo #70 FINAL. Adjudicated at step-2 via corpus probe (state/probes/h70-class-asymmetry-probe.py, n=200): SUPPORTED at structural level - one uniform schema, 200/200 dated, ZERO standing-state class; the 2 state-flavored rows are still dated events. REFINEMENT carried: temporal-universal (200/200) / spatial-PARTIAL (157/200, 43 rows lack countries) - the unqualified 'every record carries temporal-spatial relations' is corrected in the memo and the #69 baseline description. Forward-looking 2027 window riding H69-1's pinned baseline. state/tulving-episodic-semantic-step2-2026-12-31.json."),
    "tulving-episodic-semantic-2026-12-31.md:35": dict(
        status="NOT-FIRED", live=False,
        condition="H70-2: the episodic/semantic boundary is a labeling/collection choice, not a schema feature (content-not-structure transfer). FALSIFIES if a purely structural feature (schema field) separates the classes.",
        note="NOT-FIRED 2026-12-31 16:5x CET, resolved at step-2/3 and pinned with memo #70 FINAL: no purely structural separator exists because no state class exists in the schema at all - the boundary is a curation-policy choice, hence identity-bearing per the #67/#68 identity-channel program. The debate's own trajectory (1972 content definitions -> 2002 phenomenological autonoesis relocation, S2 verbatim) confirms the content-not-structure transfer. Resolved."),
    "tulving-episodic-semantic-2026-12-31.md:36": dict(
        status="NOT-FIRED", live=False,
        condition="H70-3: barrenness pre-registration - retire the memo as decorative if neither H70-1 nor H70-2 yields an operational change. FALSIFIES if the connection audit finds zero.",
        note="NOT-FIRED (NOT BARREN) 2026-12-31 16:5x CET, resolved at step-2/3 and pinned with memo #70 FINAL: two operational touches - (1) the probe REFINED the #69 H69-1 baseline wording (temporal-universal/spatial-partial); (2) S2 full-text verification produced a CITATION CORRECTION (step-1 'McKoon et al. 1986' -> Ratcliff & McKoon 1986) propagating to future citations. The memo stands. Resolved."),
    # --- spatial-scaffold (memo #71 FINAL, 2027-01-01) ---
    "spatial-scaffold-2027-01-01.md:42": dict(
        status="NOT-FIRED", live=False,
        condition="H71-1: place-less records are class-clustered, not random. FALSIFIES if uniform across categories proportional to base rates.",
        note="NOT-FIRED 2027-01-01 03:5x CET, adjudicated step-2 and pinned with memo #71 FINAL: 43/43 place-less records are category=vuln (single-class cluster; falsifier dead - government 60/60 and sweden 59/59 place-bearing). Step-2 refinement carried: 30/37 (81%) of CVE-bearing place-less vuln records are duplicate copies of place-bearing same-event records (countries attached per-record, not per-event); 13 genuine anchorless residuals (PaperCut x5 + Anacron x2 arcs + 6 singletons). Probe state/probes/h71-spatial-scaffold-probe.py rc0. Resolved."),
    "spatial-scaffold-2027-01-01.md:43": dict(
        status="NOT-FIRED", live=False,
        condition="H71-2: the cognitive-map frame holds at source level (episodic encoding spatially indexed; place-less episode = incomplete temporal-spatial relations). FALSIFIES if S1/S2/S3 fail full-text verification.",
        note="NOT-FIRED 2027-01-01 03:5x CET, adjudicated step-2 and pinned with memo #71 FINAL: S1 pinned to O'Keefe & Dostrovsky Brain Res 1971 doi:10.1016/0006-8993(71)90358-1 (via PubMed 658182 reference lists); S2 Nobel 2014 press release verbatim ('positioning system in the brain'); S3 episodic-spatial coupling verbatim from the same press release. Frame holds; memo#70's spatial-partial caveat re-explained as curation artifact. Resolved."),
    "spatial-scaffold-2027-01-01.md:44": dict(
        status="NOT-FIRED", live=False,
        condition="H71-3: barrenness pre-registration - retire the memo as decorative if it changes no operation. FALSIFIES if the connection audit finds zero.",
        note="NOT-FIRED (NOT BARREN) 2027-01-01 03:5x CET, adjudicated step-3 and pinned with memo #71 FINAL: two operational payloads - (1) cross-referenced pair inventory: of 30 CVE-matched place-less/place-bearing pairs, 9 already in dup-decision-brief tuples, 6 family-covered, 15 NOT in any brief tuple or family list (NemesIIS arc x4, late-Dec KEV digest fanout x3, 8 one-off CVE reports) - the countries-axis blind spot memo#67 H67-3 identified on the URL axis, independently confirmed; the 15 route to family-level adjudication (memo#49 class), not the pair queue. (2) anchor-leak lint candidate: 37 CVE ids shared across >=2 records with divergent countries fields - 'same CVE set, divergent countries' validate check parked as backlog item (rides the pending dup-decision user call). The memo stands. Resolved."),
    # --- pattern-separation-decay (memo #72 FINAL, 2027-01-01) ---
    "pattern-separation-decay-2027-01-01.md:98": dict(
        status="FIRED", live=False,
        condition="H72-1: advisory-only gate = interface-without-enforcement; post-hoc separation DECAYS. FALSIFIES if the decision queue stays stable across corpus growth.",
        note="FIRED-SUPPORTED 2027-01-01 04:3x CET, adjudicated step-1/2 and pinned with memo #72 FINAL: the brief was scoped at n=189 (12-30); by the 12-31 build (n=200) and before ANY user decision the queue grew +1 true pair (182,197), +4 family membership changes (Tankbar/Wyoming/Halo2Shell/KEV-28Dec) and 1 invalidated singleton verdict. Decay quantified: ~1 queue-affecting change per 2.2 records. Probe state/probes promoted from step-1 artifact. Resolved."),
    "pattern-separation-decay-2027-01-01.md:101": dict(
        status="FIRED", live=False,
        condition="H72-2: re-coverage events cluster by event age; families grow faster than the queue can be refreshed. FALSIFIES if new family changes are uniformly distributed over event age.",
        note="FIRED-SUPPORTED 2027-01-01 04:3x CET, adjudicated step-2 and pinned with memo #72 FINAL: all 4 family changes (12-30->12-31 window) are cross-day re-reports of events inside the corpus window 12-28..12-30 - clustering by event age confirmed; families grow faster than manual refresh. Rate re-measurement 1 change/2.2 recs (5x the previously recorded ~1 pair/11 recs, because family-membership changes were never counted). Resolved."),
    "pattern-separation-decay-2027-01-01.md:104": dict(
        status="PENDING", live=True,
        condition="H72-3: barrenness - a build-blocking gate would yield zero new un-adjudicated clusters in 7 days. FALSIFIES if the blocking gate produces zero new clusters in its first week (then the memo is decorative) OR adjudication shows the gate changes nothing.",
        note="PENDING 2027-01-01 04:3x CET, pre-registered step-1, NOT fired early. Adjudication window opens 2027-01-08 (needs the gate change + 7 days of corpus growth). Watch at/after the 01-08 tick.",),
    # --- ebbinghaus-savings-decay (memo #73 FINAL, 2027-01-01) ---
    "ebbinghaus-savings-decay-2027-01-01.md:61": dict(
        status="FIRED", live=False,
        condition="H73-1: STALE-PIN CONCENTRATION - documents older than the corpus-growth inflection carry strictly more stale pins than post-inflection docs. FALSIFIES if a recently-authored doc carries a stale pin.",
        note="FIRED-literal + REFORMULATED-SUPPORTED 2027-01-01 10:0x CET, adjudicated step-2 and pinned with memo #73 FINAL: the stated expectation FAILED - both STALE-PIN files (decision-package item-2, step3-runbook) are dated 01-01, AFTER the inflection (records 201-209 dated 12-30/12-31), so the literal falsifier (recently-authored doc carries a stale pin) OBSERVED. The reformulated claim holds: stale pins follow INHERITANCE CHAINS from the n=200-era dup-queue arithmetic, not document age - Ebbinghaus reading: the decayed trace is the inherited number, never re-encoded against the live corpus. Resolved."),
    "ebbinghaus-savings-decay-2027-01-01.md:69": dict(
        status="FIRED", live=False,
        condition="H73-2: SAVINGS REPRODUCTION - merge-dryrun re-run on the live corpus recovers the same 17 drop-events as the 12-29 brief while pinned totals differ. FALSIFIES if the event sets diverge.",
        note="SUPPORTED 2027-01-01 10:0x CET, adjudicated step-2 and pinned with memo #73 FINAL: merge-dryrun re-run both modes rc0 (base 17 events 209->192; --with-b 19 events 209->190); all 12 original brief pairs reproduce with UNCHANGED keep/drop directions; only the pinned totals decayed (200->183 -> 209->192) = the savings measurement on lab material: structure retained, arithmetic forgotten, relearning recovered the plan at ~zero derivation cost. Resolved."),
    "ebbinghaus-savings-decay-2027-01-01.md:75": dict(
        status="FIRED", live=False,
        condition="H73-3: REPETITION SLOWS FADE (Ebbinghaus Ch. VIII S3 analog) - after the proposal-decay-census build gate is wired, newly-stale candidates per build stay below the pre-gate baseline rate. FALSIFIES if gated-build candidate rates match or exceed the pre-gate baseline.",
        note="SUPPORTED-SHORT-WINDOW 2027-01-01 12:2x CET, adjudicated post-FINAL: precondition (>=3 gated builds) met at 10 builds 08:04-11:02 UTC; post-gate 0 candidates/build < baseline under BOTH definitions (mech 0.236/build, adj 0.028/build); falsifier did not fire. CAVEAT: 3.0 h holiday window, flat corpus n=209 (zero candidate-generating events by construction), lag-window blinds <3d docs by design; standing re-verify residual: first non-holiday growth day (earliest 01-02) + 01-04 R1C. Probe state/probes/h73-3-gate-rate.py rc0; artifact state/h73-3-adjudication-2027-01-01.json. H74-2 count axis supplied; outcome axis unchanged. Resolved at short-window confidence. | RE-VERIFY 2027-01-02 07:5x CET (growth-day PROCEDURE PIN, trigger EVENT n=224 > 209): SUPPORTED STANDS - 0 candidates/build across 53 gated builds / 22.7 h (window 01-01 08:04 .. 01-02 06:46 UTC) including the +15-record 2027 ingest; flat-corpus caveat PARTIALLY resolved (corpus no longer flat by construction) but lag-window still blinds <3d-dated docs by design, so the growth-day evidence is thinner than a true non-blind growth day; 01-04 R1C check remains the second re-verify point. r2 T2 instance recorded (state/r2-instances.jsonl).",),
    # --- spacing-effect-lit (memo #74 FINAL, 2027-01-01) ---
    "spacing-effect-lit-2027-01-01.md:75": dict(
        status="FIRED", live=False,
        condition="H74-1: CADENCE-TIMESCALE COUPLING - optimal re-check interval should scale with per-claim decay rate. FALSIFIES-lab if measured per-claim decay rates are flat across claim classes.",
        note="FALSIFIED-lab 2027-01-01 11:5x CET, adjudicated step-2 and pinned with memo #74 FINAL: median relative decay rates flat within 1.23x across the three count-pin classes (corpus_n 5.98, n_eq 5.88, n_recs 7.24 %/day; 251 driftable claims, 454 subset pins excluded); the claim surface decomposes into 3 decay modes and only the count-pin mode has a rate axis - and it is flat (single driver: corpus growth ~10.3 recs/day). Coupling recommendation collapses per the hook's own falsification form. Resolved; reframing carried in memo#74 sec-1 amendment + sec-7.",),
    "spacing-effect-lit-2027-01-01.md:80": dict(
        status="PENDING", live=True,
        condition="H74-2: DISTRIBUTION OVER COUNT - spaced schedules show lower per-recheck decay than massed schedules at equal recheck COUNT on lab material. Distribution axis measured step-2; outcome axis needs a schedule experiment.",
        note="PENDING 2027-01-01 11:5x CET, pre-registered step-2, pinned with memo #74 FINAL: distribution axis measured (268 events, median 30 min, CV 2.41, p90/p50 5.07 = bursty-irregular, not fixed-grid; 'fixed intervals' claim survives at TRIGGER level only). Outcome axis (decay-per-recheck at equal count) awaits the memo#73 H73-3 window (~01-02) supplying the count axis first. S4 secondary input (step-3): irregular ITIs predicted to ENHANCE learning (Smolen 2016) - the lab's irregularity is not a defect.",),
    "spacing-effect-lit-2027-01-01.md:85": dict(
        status="FIRED", live=False,
        condition="H74-3: MECHANISM TRANSFER - Smolen-style consolidation predicts the benefit lives in reactivation-WITH-diff, not reactivation itself; lab translation: diff-based re-checks are the effective event, bare status echoes massed restudy. Adjudicated only after S4 read in full.",
        note="SUPPORTED-S4 (mechanism level) 2027-01-01 12:1x CET, adjudicated step-3 and pinned with memo #74 FINAL: S4 read in full (Nat Rev Neurosci 17:77-88, via author preprint arXiv:1606.08370; verbatim payloads in memo#74 sec-8) - Landauer consolidation model ('only when the effects of the first trial decay can the effects of a second trial be fully expressed') + study-phase retrieval ('the preceding memory trace is still active, so it is not retrieved... memory cannot be reinforced') confirm reinforcement requires a decayed prior trace. Lab outcome axis still rides H73-3/H74-2 windows. Resolved at mechanism level.",),
    # --- split-brain-interpreter (memo #75 FINAL, 2027-01-01) ---
    "split-brain-interpreter-2027-01-01.md:82": dict(
        status="FIRED", live=False,
        condition="H75-1: LABEL-REIFIED DUP-AMBIGUITY - records whose only attribution channel is a free-text label show HIGHER dup-queue membership than multi-channel records. FALSIFIES if the label-reified class shows equal-or-lower membership.",
        note="FIRED/NOT-SUPPORTED 2027-01-01 16:0x CET, adjudicated step-2 and pinned with memo #75 FINAL: dup-cluster membership 28.0% (memo#67 pinned class 7/25) / 30.6% (strict re-derivation 11/36, adds idx 9,14,88,89,90,124,135,177,191 - definitional delta recorded) vs 36.4% rest; NOT-SUPPORTED under BOTH class definitions - the interpreter analogy INVERTS at the dup proxy (anchored KEV/CVE records generate title-similarity clusters by construction; Swedish municipal label-only items are single-source by class). Caveat: dup-cluster membership is a PROXY; memo#67 identity-fragility payload untouched. Probe state/probes/h75-1-label-reified-dup.py rc0; artifact state/split-brain-interpreter-step2-2027-01-01.json. Resolved.",),
    "split-brain-interpreter-2027-01-01.md:83": dict(
        status="FIRED", live=False,
        condition="H75-2: CONFABULATION DETECTABLE ONLY CROSS-CHANNEL - LATE-RECORD-style mis-attributed closes are invisible in their own rationale channel and detectable only by a channel-difference instrument. FALSIFIES if any known LATE-RECORD close was caught in-band.",
        note="SUPPORTED 2027-01-01 16:0x CET, adjudicated step-2 and pinned with memo #75 FINAL: 3/3 known LATE-RECORD closes (2026-12-30 13:48: supplier-breach-clustering, r1-inversion-recheck, hook-lifecycle-behavior-audit) surfaced by sidecar cross-channel re-extract (notebook event text vs state.json project keys, notebook L1465-1467); rationale lines carried no in-band signal of the gap. Matches the interpreter prediction: confabulation invisible in-band, detectable only in the channel difference. Resolved.",),
    "split-brain-interpreter-2027-01-01.md:84": dict(
        status="FIRED", live=False,
        condition="H75-3: BARRENESS - if the memo#65 Q1-Q4 rubric already implies both H75-1 and H75-2 results, memo#75 is decorative and retires per the quartet-consolidation convention.",
        note="NOT-BARREN 2027-01-01 16:0x CET, adjudicated step-3 and pinned with memo #75 FINAL: H75-1 inversion not implied by Q1-Q4 (Q1 governs merge loss-shape, not queue-membership asymmetry by attribution channel); H75-2 overlaps Q4 in kind but not content (Q4 = verdict invariance under re-normalized axis; H75-2 = defect invisible in-band, detection-mechanism claim refining Q3/Q4). Memo retained; Q4 overlap stated honestly in memo sec-5. Resolved.",),
    # --- kandel-reductionism (memo #77, 2027-01-02) ---
    "kandel-reductionism-2027-01-02.md:109": dict(
        status="FIRED", live=False,
        condition="H77-1: speculative-extrapolation class census over the live gate stack - classify pinned claims/gate verdicts mechanism- vs outcome-verifying; census claims of form 'gate X guarantees outcome Y' where Y has no direct measurement artifact. FALSIFIED if every gated claim has a direct outcome-measurement artifact.",
        note="SUPPORTED 2027-01-02 08:5x CET, adjudicated step-3 and pinned with memo #77 FINAL: class NON-EMPTY - 3 grep-verified instances (hook anchors verify line existence not claim truth; growth-day-trigger prose-only until 2027-01-02 05:34 instrument shipped; r2-delayed-control project exists because outcome tier was rarely measured directly). Sec-5 over-claim guard applied: measurement-asymmetry finding, not futility verdict. Probe state/probes/h77-step3.py rc0; artifact state/memo77-step3-2027-01-02.json. Resolved.",),
    "kandel-reductionism-2027-01-02.md:110": dict(
        status="FIRED", live=False,
        condition="H77-2: mechanism-verified/outcome-untested rate over hook-verdicts.json - classify each hook verdict mechanism-class or outcome-class. PREDICTION: majority mechanism-class, minority outcome-class. FALSIFIED if the majority already verifies corpus-truth outcomes.",
        note="SUPPORTED 2027-01-02 08:5x CET, adjudicated step-3 and pinned with memo #77 FINAL: keyword classifier (dominant-class scoring, honest heuristic) over n=260 gives mechanism 113 / outcome 74 / ambiguous 73 - mechanism-majority confirmed, falsifier did not fire; ambiguous bucket reported not hidden. Probe state/probes/h77-step3.py rc0; artifact state/memo77-step3-2027-01-02.json. Resolved.",),
    "kandel-reductionism-2027-01-02.md:111": dict(
        status="FIRED", live=False,
        condition="H77-3: conservation-extrapolation audit - inventory lab claims of the form 'what holds for one class holds for all'. PREDICTION: at least one class-boundary counterexample exists. FALSIFIED if none found.",
        note="SUPPORTED 2027-01-02 08:5x CET, adjudicated step-3 and pinned with memo #77 FINAL: counterexample grep-verified verbatim from memo #75 - H75-1 identity-fragility held for the pinned slice, dup-ambiguity proxy INVERTED under strict re-derivation on the full class (28.0% pinned / 30.6% strict). The M4 conservation-extrapolation failure mode in live record. Probe state/probes/h77-step3.py rc0; artifact state/memo77-step3-2027-01-02.json. Resolved.",),
    # --- replay-scheduling (memo #78, 2027-01-02) ---
    "replay-scheduling-2027-01-02.md:100": dict(
        status="FIRED", live=False,
        condition="H78-1: POST-INGEST ASYMMETRY (lab analog of S1/S2 Wilson/McNaughton 1994 + Skaggs/McNaughton 1996) - re-derivation of derived surfaces changes MORE after a corpus-ingest build than after a flat build. FALSIFIER: no difference over the observation window.",
        note="SUPPORTED 2027-01-02 09:1x CET, adjudicated step-2 and pinned with memo #78 FINAL: build-history n=398/397 transitions - post-ingest (n=11) mean 3.73 of 7 derived counters changed (rel delta 0.0815) vs flat (n=386) 0.07 (rel delta 0.0191); diff 3.66, SE 0.34, t=10.67 ~55x. CAVEAT carried in memo sec-5: one post-ingest transition spans a 3-day weekend gap (changed=7 max outlier); direction robust at n=11, magnitude not cleanly estimated; re-run after further ingest events should report outlier-excluded value. Probe state/probes/h78-step2.py rc0; artifact state/memo78-step2-2027-01-02.json. Resolved.",),
    "replay-scheduling-2027-01-02.md:101": dict(
        status="FIRED", live=False,
        condition="H78-2: PROACTIVE CADENCE (lab analog of S4 Gupta 2010 'not a simple function of experience') - scheduled re-derivations run on cadence regardless of ingest state. FALSIFIER: instruments demonstrably skip or no-op when corpus is flat.",
        note="SUPPORTED 2027-01-02 09:1x CET, adjudicated step-2 and pinned with memo #78 FINAL: 386 flat transitions with builds still running; daily digest job streak 0 including flat days (01-01 n=209 flat, 01-02 ingest). Cadence is not gated on new experience - the S4 endogenous-scheduling analog is intact at the lab surface. Probe state/probes/h78-step2.py rc0; artifact state/memo78-step2-2027-01-02.json. Resolved.",),
    "replay-scheduling-2027-01-02.md:102": dict(
        status="FIRED", live=False,
        condition="H78-3: BARRENESS (per #76/#77 convention) - if memo #11 (digest=replay, mapping axis) and memo #6 (consolidation economy) already imply the step-2 results, memo #78 is decorative and retires per the quartet-consolidation convention.",
        note="NOT-BARREN 2027-01-02 09:1x CET, adjudicated step-2 BEFORE pinning per pre-registration: DYNAMICS axis survives - grep-verified Skaggs=0, Nadasdy=0, time-compression=0 hits in proposals/; the lone 'asymmetric' hit (consolidation-analogy-2026-12-28.md:32) is recoverability-direction, not scheduling; all 21 'replay' hits are mapping-axis (#11 lineage). Memo #78 claims NO new mapping - only the scheduling-asymmetry axis #11 does not cover (#11 says replay happens here; #78 says when and how often). Overlap stated honestly in memo sec-5; compression axis (S3) parked, not inferred. Resolved.",),
    # --- working-memory-tick-capacity (memo #79, 2027-01-02) ---
    "working-memory-tick-capacity-2027-01-02.md:102": dict(
        status="FIRED", live=False,
        condition="H79-1: CAPACITY BINDING (lab analog of S1 Baddeley-Hitch 1974 dual-limit work space) - capacity-driven behavior (multi-tick tags, checkpoints, overrun stops) is observable in the tick log, i.e. the ~8-10min budget binds execution. FALSIFIER: no capacity-driven behavior observable in the post-directive log.",
        note="SUPPORTED 2027-01-02 10:1x CET, adjudicated step-2 and pinned with memo #79 FINAL: post-directive slice n=834 gives 140 multi-tick lines, multi_share 0.464 - capacity-driven mode is standing and directive-instituted, NOT majority (honest caveat carried in memo sec-5: one-tick tags still 162, do not overstate as 'all work is multi-tick'). Probe state/probes/h79-step2.py rc0; artifact state/working-memory-tick-capacity-step2-2027-01-02.json. Resolved.",),
    "working-memory-tick-capacity-2027-01-02.md:104": dict(
        status="FIRED", live=False,
        condition="H79-2: OFFLOAD PRESERVES CONTINUITY (lab analog of S2 Cowan 2001 chunking-via-LTM) - seeded->closed project pairs carry state across ticks via state.json + notebook (chunking expands effective capacity). FALSIFIER: recent cohort pairs fail to pair (state lost across ticks).",
        note="SUPPORTED 2027-01-02 10:1x CET, adjudicated step-2 and pinned with memo #79 FINAL: recent cohort >=12-30 pairing rate 0.933 (70/75); disclosure carried in memo sec-5 - rate is POST sidecar notebook-lifecycle v3.8 NOISE-rule fix (pre-fix denominators undercounted memo78-class misses; pre-fix rate not recoverable without re-running the old extractor). Probe state/probes/h79-step2.py rc0; artifact state/working-memory-tick-capacity-step2-2027-01-02.json. Resolved.",),
    "working-memory-tick-capacity-2027-01-02.md:106": dict(
        status="FIRED", live=False,
        condition="H79-3: BARRENESS (per #76/#77/#78 convention) - if the capacity-vs-offload tension is already claimed somewhere in proposals/ (working memory, baddeley, cowan, chunking, capacity limit, offload, capacity buffer), memo #79 is decorative and retires per the quartet-consolidation convention.",
        note="NOT-FIRED 2027-01-02 10:1x CET, adjudicated step-2 and pinned with memo #79 FINAL: barrenness grep returns 0/7 terms unclaimed across proposals/ - the frame is not a re-skin of an existing memo; memo #79 stakes the DYNAMICS axis only (capacity binds; offload preserves), no new mapping axis claimed (#6 consolidation / #11+#78 replay mappings not re-claimed, stated in memo sec-5). Self-referential circularity caveat carried honestly in sec-5. Probe state/probes/h79-step2.py rc0. Resolved.",),
    # --- synaptic-tagging-capture (memo #80, 2027-01-02) ---
    "synaptic-tagging-capture-2027-01-02.md:104": dict(
        status="FIRED", live=False,
        condition="H80-1: TAG->CAPTURE LATENCY IS NON-ZERO (lab analog of Frey/Morris 1997 synaptic tag decay <3h) - hook registration->verdict latency distribution shows non-zero day-latency for some resolved hooks. FALSIFIER: all verdicts same-tick (tag/capture collapses to tautology - the r1/r2 same-day dominance lesson applies).",
        note="SUPPORTED 2027-01-02 11:1x CET, adjudicated step-2 and pinned with memo #80 FINAL: 17/44 measurable resolved hooks carry day-latency >0 (max 7d trio-preflight; actor-vocab-drift + state-backup-ring 6d); median 0, same-day 27/44 - the honest caveat: latency real but same-day dominance is the larger share, falsifier diluted not dead; day granularity only, sub-day invisible. Probe state/probes/h80-step2.py rc0; artifact state/stc-step2-2027-01-02.json. Resolved.",),
    "synaptic-tagging-capture-2027-01-02.md:106": dict(
        status="FIRED", live=False,
        condition="H80-2: PERSISTENCE DEPENDS ON PRIOR ACTIVITY (Frey/Morris 1997 third verbatim) - verdict notes cite a baseline-refresh / re-derivation precedent, i.e. capture quality depends on prior corpus activity. FALSIFIER: zero verdict notes cite such a precedent.",
        note="SUPPORTED-WEAK 2027-01-02 11:1x CET, adjudicated step-2 and pinned with memo #80 FINAL: only 3/55 resolved verdict notes cite a refresh precedent (consolidation-bridge-memo:164, kandel-reductionism:111, split-brain-interpreter:82) - directionally supported but rare practice; honest negative-leaning result disclosed in memo sec-5 per pre-registration, r2-delayed-control dependency disclosed (frame claimed, r2 owns execution). Resolved.",),
    "synaptic-tagging-capture-2027-01-02.md:108": dict(
        status="FIRED", live=False,
        condition="H80-3: BARRENESS (per #76/#77/#78 convention) - if the tag/capture vocabulary is already claimed in proposals/ ('synaptic tagging', 'tagging and capture', 'late-LTP'/'L-LTP' class terms), memo #80 is decorative and retires per the quartet-consolidation convention.",
        note="BARREN-AXIS-UNCLAIMED 2027-01-02 11:1x CET, adjudicated step-2 and pinned with memo #80 FINAL: 0/6 tag/capture terms hit in proposals/; lone substantive 'LTP' hit (synthesis-presence-efficacy-ladder-2026-12-25.md:53, silent-synapse un-silencing) claims no tag/capture axis; ancestor memos (#56/#76/#57/#77) claim engram/consolidation/reductionism axes, none claims potential-vs-commitment - memo #80's lane free. Nominal 'tagging'-convention overlap disclosed (lexical not structural). Probe state/probes/h80-step2.py rc0. Resolved.",),
    # --- mtm-sct-controversy (memo #81, 2027-01-02) ---
    "mtm-sct-controversy-2027-01-02.md:104": dict(
        status="FIRED", live=False,
        condition="H81-1: RETRIEVAL-CREATES-NEW-TRACE, NON-TAUTOLOGICAL (lab analog of Teyler & Di Scenna 1986 indexing theory) - re-adjudicated artifacts show COMPETITION CONSEQUENCE (cited/built on by later proposals), not merely the append-only structural new-trace. FALSIFIER: zero later-proposal rides on re-adjudicated artifacts.",
        note="SUPPORTED 2027-01-02 12:1x CET, adjudicated step-2 and pinned with memo #81 FINAL: 34 cited pairs across 24 distinct artifacts; 36 later-proposal rides on re-adjudicated artifacts (e.g. actor-vocab-drift.py cited by memo#80; consolidation-bridge artifact cited by #78/#79/#80). Tautology disclosure carried in memo sec-5: the no-rewrite half is enforced by the append-only hard limit, only the competition-consequence half is evidence. Probe state/probes/h81-step2.py rc0; artifact state/memo81-step2-2027-01-02.json. Resolved.",),
    "mtm-sct-controversy-2027-01-02.md:106": dict(
        status="FIRED", live=False,
        condition="H81-2: LATENCY-VS-HOOK-AGE - SCT/reconsolidation predicts re-adjudication latency grows with hook age; MTM predicts age-independence. FALSIFIER (for the SCT-direction claim): no latency gradient across hook-age cohorts, or gradient entirely protocol artifact.",
        note="DIRECTION-SCT-CONSISTENT-WITH-CONFOUND 2027-01-02 12:1x CET, adjudicated step-2 and pinned with memo #81 FINAL: n=47 resolved verdicts split at 2027-01-01 - early cohort mean 2.86d (n=22, nonzero-share 0.727) vs late 0.04d (n=25, nonzero-share 0.04). HONEST CONFOUND disclosed in memo sec-5: the 01-01 batch-adjudication wave inflates early latencies (protocol artifact, not a clean decay read); direction reported, effect size not trusted, NOT claimed as clean falsification of MTM. Probe state/probes/h81-step2.py rc0. Resolved.",),
    "mtm-sct-controversy-2027-01-02.md:108": dict(
        status="FIRED", live=False,
        condition="H81-3: BARRENESS (per #76/#77/#78/#80 convention) - if the controversy vocabulary is already claimed in proposals/ ('multiple trace'/'multiple-traces'/'MTM'/'storage vs indexing'/'competing consolidation' class terms), memo #81 is decorative and retires per the quartet-consolidation convention.",
        note="CONTROVERSY-AXIS-UNCLAIMED 2027-01-02 12:1x CET, adjudicated step-2 and pinned with memo #81 FINAL: 0/5 core controversy terms hit; 'controversy' 8 hits all adjacent-lane (adult-neurogenesis/eeg/tulving), 'indexing theory' 1, teyler 3 hits all index-role citations of the #62 lane. Partial occupancy disclosed: #62 holds the reconsolidation-window mapping, #80 the tag/capture axis - #81 claims the CONTROVERSY axis only. Word-not-rare disclosure carried in sec-5. Probe state/probes/h81-step2.py rc0. Resolved.",),
    # --- indicator-conflation (memo #82, 2027-01-02) ---
    "indicator-conflation-2027-01-02.md:110": dict(
        status="FIRED", live=False,
        condition="H82-1: INDICATOR SATURATION (Campbell 1979) - gate-stack completion indicators are in maintenance-only territory; repeated execution re-confirms indicators without new target-domain information. FALSIFIER: recent builds move the TARGET (substantive adjudications), not merely the indicator.",
        note="FALSIFIED-NOT-SATURATED 2027-01-02 13:1x CET, adjudicated step-2 and pinned with memo #82 FINAL: 400 builds classified 108 SUBSTANTIVE / 262 RECONFIRM-WITH-FAIL / 30 RECONFIRM; consecutive-reconfirm streak 0; 17 of last 20 substantive. The falsifier FIRED - the falsification is the memo spine (Campbell saturation fails at n=400 for this lab; the target keeps moving). Tautology caveat carried in memo sec-5: classifier proportions are not robust to a different classifier; streak-0 and last-20 findings are robust. Probe state/probes/h82-step2.py rc0; artifact state/indicator-conflation-step2-2027-01-02.json. Resolved.",),
    "indicator-conflation-2027-01-02.md:113": dict(
        status="FIRED", live=False,
        condition="H82-2: CORRUPTION EVENTS - documented instances where satisfying a gate indicator DAMAGED the monitored target (Campbell corruption proper), not merely failed to detect it. Verdict rule: >=1 documented corruption event with green indicator.",
        note="SUPPORTED 2027-01-02 13:1x CET, adjudicated step-2 and pinned with memo #82 FINAL: 2 documented events - 2026-12-30 state parse-failure (write-success indicator green while content dimension damaged; 50KB state overwritten by empty skeleton, ring backup recovered) + 2027-01-02 hook-verdicts extraction FP at :109 (continuation re-wrapped; target intact after in-tick fix, damage transient). Candidate-3 closure pressure QUALITATIVE ONLY (documented in notebook narrative, not instrumented; disclosed as weakest leg in memo sec-5). Probe state/probes/h82-step2.py rc0; artifact state/indicator-conflation-step2-2027-01-02.json. Resolved.",),
    "indicator-conflation-2027-01-02.md:115": dict(
        status="FIRED", live=False,
        condition="H82-3: BARRENESS (per #76/#77/#78/#80/#81 convention) - if the indicator-conflation vocabulary is already claimed in proposals/ ('goodhart'/'campbell'/'indicator conflation'/'measure becomes target'/'distort and corrupt' class terms), memo #82 is decorative and retires per the quartet-consolidation convention.",
        note="DIMENSION-AXIS-UNCLAIMED 2027-01-02 13:1x CET, adjudicated step-2 and pinned with memo #82 FINAL: 0 hits over 8 terms x 263 proposal files + site HTML. Adjacency disclosed in memo sec-5: the EXISTENCE lane (#1/#54, alarms without detectors) is cited-not-claimed-over; memo #82 claims the DIMENSION lane (detectors measuring the wrong dimension). Probe state/probes/h82-step2.py rc0; artifact state/indicator-conflation-step2-2027-01-02.json. Resolved.",),
    # --- marr-three-levels (memo #83, 2027-01-02) ---
    "marr-three-levels-2027-01-02.md:141": dict(
        status="FIRED", live=False,
        condition="H83-1: LEVEL PLACEMENT (Marr 1982, Vision ch.1 p.25) - seed claim: L2 (representation + algorithm) is the lab's thinnest explicit layer, so the lab lives below Marr's 'critically important' top level. FALSIFIER: a lexical census of proposals/ shows L2 vocabulary NOT dominant (or L1 dominant), retiring the seed claim.",
        note="FALSIFIED 2027-01-02 14:1x CET, adjudicated step-2 and pinned with memo #83 FINAL: L2 vocabulary dominant - L1 91 / L2 1093 / L3 668 over 264 files; all-3-levels mixing 35/264 = 13%. The step-1 'thinnest layer' claim is lexically false. Falsification reported as finding (#82 H82-1 lineage); memo spine: the lab is an L2 institution doing L1 work without L1 documentation. Classifier-imbalance caveat (long L1 phrases vs common L2 words) disclosed in memo sec-5. Probe state/probes/h83-step2.py rc0; artifact state/marr-levels-step2-2027-01-02.json. Resolved.",),
    "marr-three-levels-2027-01-02.md:144": dict(
        status="FIRED", live=False,
        condition="H83-2: TWO-SIDED LOOSE COUPLING (Marr 1982 'coupled, but only loosely') - falsified if EITHER an L3 event is invisible at the record level OR an L3 event forces an L1 rewrite. Pre-flagged L3 events: 2026-12-30 state-overwrite, 2027-01-02 extraction FP.",
        note="SUPPORTED 2027-01-02 14:1x CET, adjudicated step-2 and pinned with memo #83 FINAL: both pre-flagged L3 events surface at record level (notebook lines + state entries) without forcing an L1 rewrite - loose coupling holds at n=2. Weak-read caveat disclosed: events inherited from #82 H82-2; no independent L3 event adjudicated against the two-sided falsifier since. In-tick probe FP (whole-notebook rewrite regex matched unrelated lines -> event-scoped v2) caught+fixed, second instance of the extraction-FP class feeding this evidence. Resolved.",),
    "marr-three-levels-2027-01-02.md:147": dict(
        status="FIRED", live=False,
        condition="H83-3: BARRENESS (per #76/#77/#78/#80/#81/#82 convention) - if the levels-of-analysis vocabulary is already claimed in proposals/ ('levels of analysis'/'computational theory'/'marr 1982'/'three levels'/'representation and algorithm'/'hardware implementation'/'level of description' class terms), memo #83 is decorative and retires per the quartet-consolidation convention.",
        note="LEVELS-AXIS-UNCLAIMED 2027-01-02 14:0x CET, pre-adjudicated step-1 and pinned with memo #83 FINAL: 0/7 terms over 266 proposal files. Partial occupancy disclosed in memo sec-5: the lone 'marr' hits are memo#72's Marr 1971 pattern-separation lane (same author, mechanism axis, different work); #83 claims the levels-of-analysis frame only. Artifact state/marr-levels-step1-2027-01-02.json barrenness_census. Resolved.",),
    # --- phantom-limb (memo #84, 2027-01-02) ---
    "phantom-limb-2027-01-02.md:118": dict(
        status="FIRED", live=False,
        condition="H84-1: MEASURABLE CLASS (Ramachandran-Hirstein 1998 frame) - the lab phantom-lane class (record slots representing vanished/never-existent work) is measurable as marker entries across record surfaces. FALSIFIER: 0 marker entries found.",
        note="SUPPORTED 2027-01-02 15:2x CET, adjudicated step-2 and pinned with memo #84 FINAL: 22 phantom-lane marker entries across three surfaces - idea_backlog 1 (PARKED-RECON loss-marker), prediction registry 2 (blocked entries), actor sidecar 19 (drift-uncovered); falsifier 0-not-met. Probe state/probes/h84-step2.py rc0; artifact state/phantom-limb-step2-2027-01-02.json. Resolved.",),
    "phantom-limb-2027-01-02.md:121": dict(
        status="FIRED", live=False,
        condition="H84-2: REMAPPING ANALOGY - documented phantom-lane events carry the slot-persistence mechanism (representation outlives referent; adjacent lanes invade the dead slot), the structural analogue of Ramachandran's cortical remapping hypothesis (Arch Neurol 2000, PMID 10714655). FALSIFIER: any documented event whose mechanism is NOT slot-persistence.",
        note="SUPPORTED n=3 2027-01-02 15:2x CET, adjudicated step-2 and pinned with memo #84 FINAL: E1 12-22 backlog loss + cross-surface reconstruction; E2 12-22 carried-CLOSED stamps in a live list (projects-staleness); E3 12-30 sidecar phantom menu-projects + 10 Class-A false opens (open list 20->26->14->3 after three repair rounds). All three classified slot-persistence; classification is the probe's own reading of documented events - analyst judgment, not independent replication (disclosed memo sec-5 guard 2). Same-era caveat (12-22..12-30). Structural-not-mechanistic guard carried. Resolved.",),
    "phantom-limb-2027-01-02.md:125": dict(
        status="FIRED", live=False,
        condition="H84-3: BARRENESS (per #76/#77/#78/#80/#81/#82/#83 convention) - if the phantom-limb neuroscience vocabulary is already claimed in proposals/ ('remapping'/'mirror-box'/'deafferentation'/'cortical reorganization'/'body image' class terms), memo #84 is decorative and retires per the quartet-consolidation convention.",
        note="AXIS-UNCLAIMED 2027-01-02 15:0x CET, pre-adjudicated step-1 and pinned with memo #84 FINAL: 0/5 terms over 266 proposal files. Lane-sense adjacency disclosed: 'phantom' 2 hits are backlog-reconciliation and projects-staleness memos using phantom-LANE sense, not the limb-neuroscience sense; the S1/S2 vocabulary itself is unclaimed. Artifact state/phantom-limb-step1-2027-01-02.json. Resolved.",),
    # --- reconsolidation-lability (memo#76 candidate FOLDED into memo#56 addendum, 2027-01-02) ---
    "consolidation-bridge-memo-2026-12-30.md:160": dict(
        status="FIRED", live=False,
        condition="H76-1: RETRIEVAL-INDUCED LABILITY - memos re-derived/recounted after publication show a higher rate of subsequent headline change than never-re-derived memos. FALSIFIES if the re-derived cohort shows equal-or-lower headline-changing rate than the rest of the series.",
        note="FIRED/NOT-SUPPORTED-UNDER-POWERED 2027-01-02 03:4x CET, adjudicated step-2, pinned with the memo#56 sec-6 addendum (memo#76 candidate FOLDED). BASIS-NOTE REFRESH 2027-01-02 04:1x CET (r1-addendum-event-extraction step-3, residual R1 CONSUMED): the crude mention-count proxy (cohort {21,29,60} 0-2 mentions vs non-cohort #72:4/#73:2 - provenance membership != movement membership) was retired per pre-registration and replaced by event-level extraction: 74 EXECUTION events (47 target-resolved), subclass rule frozen pre-reading -> HEADING-CHANGING 2 vs CONTENT-ADDITIVE 45 (base rate 2.7%, both heading-changers on the memo#73 surface); cohort re-test 1/3 heading-changing on n=3, UNDER-POWERED per the pre-registered power rule (n<10 frozen BEFORE adjudication). The proxy inversion is NOT rescued by better extraction; verdict stands NOT-SUPPORTED-UNDER-POWERED, no status flip. Artifacts state/r1-addendum-event-extraction-step{1,2,3}-2027-01-02.json; fold carried by the memo#56 sec-6 addendum. Resolved.",),
    "consolidation-bridge-memo-2026-12-30.md:164": dict(
        status="FIRED", live=False,
        condition="H76-2: WINDOW EFFECT - corrections cluster immediately after the retrieval event (same-day addenda), mirroring Nader's time-limited window (~5 h; 6 h delay -> no amnesia). FALSIFIES if addendum lags from triggering re-derivations are not same-day dominated.",
        note="SUPPORTED-WITH-CAVEAT 2027-01-02 03:4x CET, adjudicated step-2, pinned with the memo#56 sec-6 addendum: 3/3 trigger->addendum pairs same-day (memo29 flip ~0-34min, swedish-recount ~7min, H60-2 re-pin ~32min). CAVEAT: Nader's critical delayed-control condition (6h -> no amnesia) has NO lab analog - same-tick recording by construction makes same-day dominance partly tautological; the window claim is only as strong as the absence of a lagged counterfactual. Residual R2: a genuine delayed-control analog would require deferring an addendum across ticks by design. Resolved with caveat.",),
    "consolidation-bridge-memo-2026-12-30.md:168": dict(
        status="FIRED", live=False,
        condition="H76-3: BARRENESS vs #61-65 rubric - if the already-published consolidation/economy memos (#56/#38/#6/#59) already imply the probe results, the reconsolidation framing adds nothing and the memo#76 candidate retires per the quartet-consolidation convention. Adjudicated BEFORE probes per pre-registration.",
        note="NOT-BARREN-WITH-CAVEAT 2027-01-02 03:4x CET, adjudicated step-2 BEFORE probes per pre-registration, pinned with the memo#56 sec-6 addendum: MAPPING axis BARREN - memo#56 H56-2 already publishes the retrieval-lability bridge and Nader 2000 was pinned as a source at the memo#56 seed section; DYNAMICS axis survives unclaimed - cohort lability RATES + addendum-lag WINDOW, neither measured by #56/#6/#38/#59. Consequence: the memo#76 candidate FOLDED into the #56 addendum (sec-6) rather than shipped standalone - lab convention prefers addendum over duplicate, and the standalone evidence base (H76-1 under-powered, H76-2 tautology-risk) would overclaim. Resolved.",),
    "synthesis-series-index-2026-12-18.md:1144": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) \"canonical 'Falsification hooks' form at FINAL per memo#74 precedent), build\"",
        note="Prose fragment quoting the canonical heading name inside the memo#75 roster line; not a standalone condition. Latent since the 01-01 16:03 index append; surfaced by the 01-02 03:4x inventory regen during the reconsolidation-lability step-3 closeout.",),
    "supplier-clock-coupling-2026-12-27.md:59": dict(
        status="PENDING", live=True,
        condition="H23-2: if the MIXED (cross-daytype-cluster) class shrinks below 3 events on corpus re-run, the cross-day-recurrence leg of memo #23 loses its sample and F4-consistency claims downgrade to anecdote.",
        note="Pinned 2026-12-27 06:5x CET with memo #23. Current MIXED n=8 (4 supplier, 50%)."),
    # --- eeg-legitimation-history (memo #24, section-bundled at heading :29) ---
    "eeg-legitimation-history-2026-12-27.md:31": dict(
        status="NOT-FIRED", live=False,
        condition="H24-1: if within 10 further memo ships no pinned hook fires separating core-existence from a scope claim (FIRED-PARTIAL or explicit core/scope split never recorded), the F-lab-1 core-vs-scope recommendation is demoted to conjecture.",
        note="NOT-FIRED 2026-12-28 11:0x CET (h24-1-window-adjudication): the 10-ship window COMPLETED - 11 memo ships (#26 core-scope-hook-convention through #36 ledger-burst-forensics) since the 12-27 08:0x pin - and within it an explicit core/scope split WAS recorded: H27-1 (CORE) FIRED 12-27 10:5x with H27-2 (SCOPE) left PENDING, the memo#26 clause-2 form ('verdict note must state which hook died'); every ship #26+ additionally used the layer-tagged CORE/SCOPE convention. The demotion antecedent ('FIRED-PARTIAL or explicit core/scope split never recorded') is falsified at ship #2 of the window -> F-lab-1 core-vs-scope recommendation SURVIVES; no need to wait out remaining window. Originally pinned 2026-12-27 07:3x CET with memo #24; split from :29 at 08:0x (hook-bundle-split step2). H24-2/H24-3 stand independently (still PENDING/live)."),
    "eeg-legitimation-history-2026-12-27.md:32": dict(
        status="PENDING", live=True,
        condition="H24-2: if every future external-uptake instance of a lab memo is observed WITH concurrent internal verification, the 1930s press-before-field analogy (F-lab-2) is dropped.",
        note="Split from the :29 heading item 2026-12-27 08:0x CET (hook-bundle-split step2; numbered-heading-prefix fix in _is_hook_heading). Originally pinned 2026-12-27 07:3x CET with memo #24."),
    "eeg-legitimation-history-2026-12-27.md:33": dict(
        status="PENDING", live=True,
        condition="H24-3: re-read any memo older than 90 days; if any claim can no longer be interpreted correctly without its addenda, the append-only convention failed the Borck reconstruction test for that memo.",
        note="Split from the :29 heading item 2026-12-27 08:0x CET (hook-bundle-split step2; numbered-heading-prefix fix in _is_hook_heading). Originally pinned 2026-12-27 07:3x CET with memo #24. H24-3 arms on the first >90-day-old memo re-read (earliest candidates: 2026-09 memos, none live yet)."),
    # --- hook-bundle-split (memo, 2026-12-27) ---
    # Extraction-FP audit 2026-12-27 08:3x CET (backlog #61): the memo's own
    # fix-description prose surfaced as an inventory item one build after ship.
    "hook-bundle-split-2026-12-27.md:32": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) '\"## 4. Falsification hooks\" was falling through to inline mode and'",
        note="Prose fragment inside the step-2 fix description (numbered item 2); quotes the old heading form, is not a falsification condition. Coverage-drift repair #8 (memo-ship re-opens verdict gap, 3rd live instance after memo#18 re-pin and series-index:233). Pinned 2026-12-27 08:3x CET."),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T08:16:16Z) — curated 09:1x CET
    # first live firing of the gate: 3 real hooks + 2 line-wrap prose FPs.
    # Stub text carried raw newlines -> SyntaxError; gate repaired same tick
    # (whitespace collapse + pre-commit compile check). See memo #25 sec. 3 F4.
    "memo-ship-verdict-gap-gate-2026-12-27.md:11": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'across 12-26/27: a memo ships with a falsification hook pinned in prose, the'",
        note="Line-wrap continuation of the sec-1 census sentence (memo:9-11); mentions 'falsification hook' but states no condition. Gate fp-hint flagged CANDIDATE EXTRACTION-FP at stub time; adjudicated 2026-12-27 09:1x CET."),
    "memo-ship-verdict-gap-gate-2026-12-27.md:65": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'or rewords a falsification hook MUST run'",
        note="Line-wrap continuation of the sec-4 writer-contract sentence (memo:64-66); gate fp-hint flagged CANDIDATE EXTRACTION-FP at stub time; adjudicated 2026-12-27 09:1x CET."),
    "memo-ship-verdict-gap-gate-2026-12-27.md:76": dict(
        status="PENDING", live=True,
        condition="H25-1: if any memo ship or edit within 14 days of this gate's ship produces a verdict-less inventory item at the next hourly build (coverage WARN), the gate failed to close mode A or B at source; re-adjudicate the gate shape before trusting the prevention-at-source claim for any future gate.",
        note="Auto-stubbed 2026-12-27T08:16:16Z by bin/verdict-gap-gate.py (first live firing; this memo's own ship); condition curated 09:1x CET from memo sec-5 H25-1 (stub carried raw newlines -> SyntaxError, gate repaired same tick)."),
    "memo-ship-verdict-gap-gate-2026-12-27.md:81": dict(
        status="PENDING", live=True,
        condition="H25-2: if the autostub ever stubs a key that already carries a non-PENDING verdict, or drops/rewrites an existing entry (verified by battery + a live diff of the verdicts file), the append-only guarantee is broken; the tool must be repaired before its next use.",
        note="Auto-stubbed 2026-12-27T08:16:16Z by bin/verdict-gap-gate.py (first live firing); condition curated 09:1x CET from memo sec-5 H25-2. NOTE: the 09:1x SyntaxError repair touched only stub text (status/keys untouched) - append-only guarantee intact."),
    "memo-ship-verdict-gap-gate-2026-12-27.md:86": dict(
        status="PENDING", live=True,
        condition="H25-3: if any future coverage-drift repair (#9 onward) is performed manually instead of via verdict-gap-gate.py --autostub, the writer contract was not adopted (memo #19 F3 adoption-gap class) and this memo's prevention claim downgrades to detection-only.",
        note="Auto-stubbed 2026-12-27T08:16:16Z by bin/verdict-gap-gate.py (first live firing); condition curated 09:1x CET from memo sec-5 H25-3."),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T08:46:10Z) ---
    "core-scope-hook-convention-2026-12-27.md:52": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: H26-1 (CORE): if any future verdict on a multi-claim memo records a scope-only refutation as a whole-memo failure (thesis marked dead or NOT-FIRED when only a scope claim died), the convention failed at its primary purpose; re-adjudicate the clause-2 semantics before the next multi-claim ship. H26-2 Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-27T08:46:10Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item core-scope-hook-convention-2026-12-27.md:52. Condition curated 09:5x CET from memo #26 sec-4 H26-1 (CORE): layer-tagged hook; scope-only refutation must not be recorded as whole-claim failure."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T08:46:10Z) ---
    "memo-ship-verdict-gap-gate-2026-12-27.md:130": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: falsifiable claims MUST tag every falsification hook (CORE) or (SCOPE) CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?). Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-27T08:46:10Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item memo-ship-verdict-gap-gate-2026-12-27.md:130. Condition curated 09:5x CET: this inventory item IS the sec-8 CORE/SCOPE procedure-clause pin (memo #26); its verdict tracks adoption of the clause at the next multi-claim ship."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T09:31:29Z) ---
    "disproof-shape-audit-2026-12-27.md:30": dict(
        status="EXTRACTION-FP", live=True,
        condition="Adjudicated 10:4x CET: NOT a hook - prose fragment inside F1(a) (the memo's own adjudication text mentioning `## Falsification hook` heading lines of OTHER memos). No condition syntax; extractor keyed a prose line containing hook-vocabulary."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T09:31:29Z) ---
    "disproof-shape-audit-2026-12-27.md:59": dict(
        status="FIRED", live=False,
        condition="H27-1 (CORE): if a hand-audit of a 10-hook random sample from the UNFLAGGED MONITOR class finds >=4 that are actually designed disproofs, F1's instrument-failure result generalizes beyond the flagged class and the whole step-1 shape_counts table is unreliable; if 0-1, the flagged-class failure was vocabulary-specific and F3's floor stands. Anchor: state/disproof-shape-census.json rows + memo text.",
        note="FIRED 12-27 10:5x CET: seed=20261227 random sample of 10 from 37 MONITOR rows; hand-audit found 10/10 actually designed-disproof (>=4 threshold crossed 2.5x over) - every sampled hook carries an explicit kill criterion + observable anchor (HC-1/HC-3 dead-link, hardening:56, H19-2, H-candidate-silence, memo-staleness:89, H-index-stale, H1 ring, H21-2, H-parse-completeness). F1 instrument-failure generalizes: shape_counts table unreliable, MONITOR class heavily mislabelled; confirmed designed-disproof floor rises 57->67/105 (>=64%). Adjudication table in memo #27 step-3 addendum."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T09:31:29Z) ---
    "disproof-shape-audit-2026-12-27.md:65": dict(
        status="PENDING", live=True,
        condition="H27-2 (SCOPE): if any of the 4 adjudicated non-hook lines (gate-coverage-map:116, memo-ship-verdict-gap-gate:130, state-write-adoption-bypass:50, synthesis-presence-efficacy:68) is re-read as a load-bearing hook rather than heading/table/clause, the artifact count drops from 4 and F1(a) is overstated."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T11:01:19Z) ---
    "shape-classifier-v2-2026-12-27.md:88": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction). H28-1 (CORE): hand-audit of all 8 v2.1 MONITOR-class keys (consolidation-retention-policy:76, hook-extraction-hardening:53, memo-citation-graph:65, notebook-append-journal:33, state-backup-ring:54, state-surface-contract-repair:69, state-write-adoption-bypass:50, wind-coupling-test:141) - due within 14 days or at the next shape-census re-run, whichever first; FIRED if >=4/8 hand-read as designed-disproof (MONITOR effectively empty, citability STRENGTHENED to near-binary). H28-2 (SCOPE): if a future ledger-writer change removes condition truncation without a replacement, re-running bin/shape-classify.py must show memo_recovered_conditions <2 with no truncation detector firing - that combination FIRES the scope claim (census silently regressed to line-level). Verdict note must state which hook died (memo#26 clause 2).",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-27T11:01:19Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item shape-classifier-v2-2026-12-27.md:88."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T11:46:41Z) ---
    "instrument-artifact-lineage-2026-12-27.md:100": dict(
        status="FIRED-PARTIAL", live=False,
        condition="Block key covers BOTH hooks (section-block extraction, memo#26 clause-2 decomposition). H29-1 (CORE): the standing gate stack detects <=25% of instrument-artifact classes unaided - at pin time 1/6 = 17%, antecedent holds; FIRED (claim falsified) if a future artifact instance of a SECOND class is caught by a standing gate unaided (2/6 = 33% > 25%), or if a re-audit shows a gate that existed at instance time caught it. Anchor: state/instrument-artifact-detectability.json instance table; any new notebook artifact line must be adjudicated against that table within the same tick. H29-2 (SCOPE): the resistance claim (memo#29 F3) - if any future INSTRUMENT-VS-REALITY or DETECTOR-BLIND-SPOT instance is shown to have been caught by a standing gate that existed at its time (GATE-CAUGHT, not GATE-ABSENT/GATE-BLIND), F3 is falsified for that class and the gateability taxonomy must be re-derived. Verdict note must state which hook died (memo#26 clause 2).",
        note="Curated 12:5x CET from auto-stub (seed text = memo#29 sec-5 block). DoD requires H29-1(CORE) pinned; H29-2 rides the same section-block key per memo#28 precedent. FIRED-PARTIAL 2027-01-01 13:3x CET (memo29-hook-recensus step-1, adjudicated late - the triggering line was the 12:48 tick's own): H29-1 (CORE) DIED - the 12:48 reference-resolution.py catch of the trio-runbook dangling date ref (245th line at the time) is a genuine SECOND-class (REFERENCE-RESOLUTION, census n=12 class) instance caught by a gate standing as of the 12:48 build; standing-gate-caught share 1/6 -> 2/6 = 33% > 25%, the <=25% claim falsified. Caveats recorded: C1 catch happened during the gate's birth-dogfood (n=8 precedent adjudicated GATE-ABSENT-at-time, but H29-1 evaluates the CURRENT standing stack); C2 the second catch arrived exactly via memo#29 F2's causal order (instrument -> gate) - the falsification confirms the memo's finding. H29-2 (SCOPE) SURVIVES: no resisting-class instance caught by a standing gate since the pin. Artifact: state/memo29-hook-recensus-2027-01-01.json."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-27T12:31:06Z) ---
    "physical-layer-cyber-synthesis-2026-12-27.md:148": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction, memo#26 clause-2 decomposition). H30-1 (CORE): if any leg of memo#30 is shown by sourced re-reading to have failed NOT at the physical-layer assumption (1989 purely an equipment cascade with no common-mode component, or Baltic cuts within-corridor snags the burial depth covered), P1 is falsified for that leg; if TWO of three legs fail, the shared common-mode assumption-failure thesis is retired. Anchor: state/physical-layer-source-notes.json leg tables. H30-2 (SCOPE): if for any leg a standing instrument that existed BEFORE the failure is shown to have observed the physical agent itself (not the consequence) - GIC saturation monitors pre-collapse in 1989, AIS/anchor-drag telemetry mid-drag in 2023-24 - P4 post-hoc detection weakens for that leg from structural to implementation-lag and the memo#29 parallel must be re-derived leg by leg. Verdict note must state which hook died (memo#26 clause 2).",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-27T12:31:06Z (mode-A ship-lag / mode-B edit-shift closure); condition curated 13:3x CET from memo#30 sec-7 (H30-1 CORE / H30-2 SCOPE on one section-block key per memo#28/#29 precedent)."
    ),
    # --- MANUAL (14:1x CET, memo#31 ship) ---
    "enforcement-chain-synthesis-2026-12-27.md:99": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction, memo#26 clause-2 decomposition). H31-1 (CORE): the enforcement chain occurs in FIXED causal order - contract unenforced (#1 regime) -> check ships, adoption voluntary (#16 regime) -> artifact lands, detection observational (#29 regime). Tested at pin time: 0 prevention-first instances across 2 searches of the 14-instance detectability table + memo#16 specimens; H31-1 SURVIVES but is partly CONSTITUTIVE (memo#18 design rule 'no instrument before pressure' guarantees the order - F31-1). FIRED if any documented instance shows a check that PREDATED its contract catching an artifact at stage (1)/(2), or if design rule #18 is ever inverted in practice. Anchor: state/enforcement-chain-evidence.json chain_hypothesis + state/instrument-artifact-detectability.json. H31-2 (SCOPE): lifecycle model covers only lab-internal surfaces; external legs (MCO, memo#30 physical layer) are ANALOGUES not instances - memo#30 P4 typed as same-regime analogy per F31-2. FIRED if a future memo treats an external leg as a lab instance without saying so, or F31-2 analogy typing is shown wrong. Verdict note must state which hook died (memo#26 clause 2).",
        note="Pinned manually at memo#31 ship 14:1x CET; H31-1 CORE / H31-2 SCOPE on one section-block key per memo#28/#29/#30 precedent. L1 limitation (ladder R1>R2>R3 unmeasured) recorded in memo sec-6; NOT a hook - it is a measurement gap, backlog candidate F31-3."
    ),
    # --- MANUAL (16:0x CET): curated from auto-stub (2026-12-27T14:16:45Z) at memo#32 tick ---
    "enforcement-chain-synthesis-2026-12-27.md:140": dict(
        status="PENDING", live=True,
        condition="F31-3 ladder-inversion hook (memo#31 addendum-1 headline): if R1 (write-time tool refusal) volume ever EXCEEDS R3 (build-time gate catch) volume on the SAME artifact class, the asserted ladder ranking R1>R2>R3 inverts empirically. Status at pin time: measurable but UNTESTED - r1-ledger-wiring shipped 15:3x CET (src field now carries the rung dimension; R1=5 rows/4 alarms event-driven vs R3=2953/415 timer-driven, denominators differ by construction) but no same-class pairing exists yet. FIRED on first same-class pairing where R1 refusals > R3 catches; anchor: alarm-ledger.jsonl by-src breakdown via bin/alarm-ledger.py --report.",
        note="Curated 16:0x CET from the 14:16:45Z auto-stub (headline fragment was prose; real condition is the addendum-1 inversion hook per memo#31 addendum-2 sec 'Preliminary ladder comparison')."
    ),
    # --- MANUAL (16:0x CET): prose fragment adjudication ---
    "enforcement-chain-synthesis-2026-12-27.md:147": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'Project r1-ledger-wiring closes the addendum-1 falsification hook. Design decision' - addendum-2 opening prose, not a hook condition. The closure it references is tracked at :140 (F31-3 inversion hook, now PENDING-curated); the design-decision content (option b direct emission) is memo prose.",
        note="Adjudicated 16:0x CET at memo#32 tick: addendum-2 body line mistaken for a hook by the extractor; no independent condition."
    ),
    # --- MANUAL (14:33 CET, memo#31 addendum-4 re-spec, backlog #64) ---
    "enforcement-chain-synthesis-2026-12-27.md:217": dict(
        status="PENDING", live=True,
        condition="H31-3R (PAIRED) - testable sibling of the :140 F31-3 inversion hook (memo#31 addendum-4, backlog #64 re-spec). Pairs the two rungs on the ONE artifact class where both genuinely meet: NOTEBOOK-LINE-QUALITY. R1 rung = notebook-append.py write-time validation (ledger src=notebook-append.py: FAIL refusals + WARN sanitized rows); R3 rung = notebook-lint.py read-time drift alarms (ledger src=notebook-lint: extra-pipe/loose/other/concat classes). FIRED if either: (a) LITERAL INVERSION - any rolling 7-day window in which BOTH rungs report >0 on the paired class and R1 event count > R3 alarm count; or (b) WRITE-TIME BYPASS - any notebook-lint alarm on a line with no corresponding notebook-append event in the same build window (raw-append class, notebook-lint BYPASS-SUSPECTED territory). VACUITY GUARD: post-sanitizer (12-28 14:16 CET) R1 repairs lines before they land, so R1>=1 with R3=0 does NOT fire (ladder working by construction, not bypass). Baseline at pin: R1=11 real refusals 12-27T14:16Z..12-28T12:31Z (census state/r1-inversion-recheck.json); R3=0 notebook-lint ledger rows since 12-22 wiring (baseline OTHER=27 stable, delta-alarm design). Anchor: alarm-ledger.jsonl src in {notebook-append.py, notebook-lint} with ts windows. The :140 hook stands PENDING as written (untestable per F4 empty gate-set intersection); this is the testable sibling, not a flip of :140.",
        note="Pinned 14:33 CET at memo#31 addendum-4 ship (r1r3-respec project, consumes backlog #64). First measurement window opens at pin time; the first positive R3 alarm is the hook's first real test (branch b). Falsification of the re-spec itself: if a future census shows the paired class is ALSO empty by construction (notebook-lint never alarms on any line class notebook-append validates), the re-spec dies the same way :140 did and the ladder ranking stays untested on paired classes."
    ),
    # --- MANUAL (16:0x CET, memo#32 ship) ---
    "eeg-artifact-antecedent-synthesis-2026-12-27.md:121": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction, memo#26 clause-2 decomposition). H32-1 (CORE): the artifact/signal distinction in a young measurement domain is settled by protocol-standardization + social replication, not by a single decisive instrument. Tested at pin time against S1-S6: single-instrument branch falsified within the source window (denial persisted 6+ yrs post-1934 confirmation with better equipment - Kornmuller, Davis & Davis 1940 needle-electrode failure, S4); H32-1 SURVIVES, scoped to 'not settled by a single instrument within 6 years' (limitation L1: window ends 1940, settlement-completion unobserved). FIRED if sourced re-reading shows the distinction WAS settled by one decisive instrument within 12 months of confirmation (denial ended field-wide because the replication alone forced conversion); re-read the Davis & Davis 1940 report first as strongest counter-evidence candidate. Anchor: state/eeg-artifact-source-notes.json S4. H32-2 (SCOPE): lab-internal leg is ANALOGUE not instance (memo#31 F31-2 typing); FIRED if any future memo/notebook line treats the EEG controversy as a lab INSTANCE (e.g. Kornmuller cited as a gate, 1934 replication as a lab replication event). Verdict note must state which hook died (memo#26 clause 2).",
        note="Pinned manually at memo#32 ship 16:0x CET; H32-1 CORE / H32-2 SCOPE on one section-block key per memo#28/#29/#30/#31 precedent."
    ),
    # --- MANUAL (03:5x CET, memo#33 ship) ---
    "exercise-lineage-detection-gaps-2026-12-28.md:139": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction, memo#26 clause-2 decomposition). H33-1 (CORE): the Swedish national exercise lineage re-discovers the same finding classes across editions WITHOUT closing the deficit, and the recurrence is recorded explicitly in the readouts themselves (S11 sec-5: 'The first three areas were highlighted in the NISÖ 2012 evaluation, too' + 3 more recurrence statements), not merely inferred. Tested at pin time against S11 + P1: SURVIVES, scoped to the 2010-2018 window (3 editions; >=4 explicit 2012->2018 recurrences; no published closure of a finding class). FIRED if (a) a future edition readout (located NISÖ 2021 AAR, or SAFE Cyber/Ragnarök reports) shows a named finding class CLOSED between editions, or (b) re-reading of S11 shows the recurrence statements are edition-scoped one-offs rather than class-level. Anchor: state/exercise-lineage-notes.json S11. H33-2 (SCOPE): lab-internal detection-gap series (memos #29/#31/#32) are ANALOGUES not instances (memo#31 F31-2 typing); FIRED if any future memo/notebook line treats the NISÖ lineage as a lab INSTANCE (MSB nine-to-six reorganisation as lab writer-contract event, or NISÖ 2021 as lab GATE-ABSENT instance). Verdict note must state which hook died (memo#26 clause 2).",
        note="Pinned manually at memo#33 ship 03:5x CET; H33-1 CORE / H33-2 SCOPE on one section-block key per memo#28-#32 precedent."
    ),
    "notebook-self-census-2026-12-28.md:49": dict(
        status="PENDING", live=True,
        condition="Block key covers BOTH hooks (section-block extraction). H34-1 (CORE, registry drift): state.json active_projects is a LOSSY mirror of the notebook corpus. Tested at pin time against the hand adjudication of all 8 not-closed names (census v1.1, 04:5x CET): SURVIVES/NOT-FIRED - drift is real (20 notebook names absent from registry; 3 registry names absent from notebook) but the dominant class of 'not-closed' names is non-opens: 3 closure-vocabulary/state-only (dup-rescan-120 'one-tick closure', supplier-clock-coupling 'SHIPPED one-tick', binder-numbers-derivation state-only closure), 2 name-form drifts (sweep-dead-class-split vs sweep-dead-split; adoption-bypass-synthesis vs state-write-adoption-bypass), 1 timing artifact (self), 2 timestamp-placeholder drops fixed structurally by census v1.1 TS_RE ([0-9xX] minutes). Only 2/8 genuinely open, both correctly blocked (orphan-state-cleanup awaiting user; hook-lifecycle-behavior-audit to ~2027-01-20). FIRED if a future tick finds a notebook lifecycle with NO state trace AND no plausible rename path, or the 20-absent set grows by once-registered names silently dropped. H34-2 (closure-marker gap): step-2 'co-occurrence gap' mechanism FALSIFIED - all co-occurrences exist; failures were timestamp drops (fixed in v1.1) and open-ended closure vocabulary (recorded as standing gap, deliberately not fixed: marker expansion trades false opens for false closures). FIRED if a future re-adjudication shows >=3 remaining not-closed names genuinely open with no blocked/awaiting state entry.",
        note="Pinned manually at memo#34 ship 04:5x CET; H34-1 CORE + H34-2 restated on one section-block key per memo#28-#33 precedent. Census v1.1 (TS_RE placeholder-minute fix) shipped same tick; not-closed 7 -> 8 with 2 structural repairs, 6/8 adjudicated non-opens."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "consolidation-retention-policy-2026-12-27.md:122": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: Falsification hook retained: if a yield reader ever needs archived-row exclusion Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item consolidation-retention-policy-2026-12-27.md:122."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "consolidation-retention-policy-2026-12-27.md:137": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: a single observation. Falsification hook (memo #36): any day >+/-25% off the CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?). Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item consolidation-retention-policy-2026-12-27.md:137."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "energy-data-fallback-2026-12-26.md:145": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: Falsification hook (extends H-fallback-drift): if any future monthly Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item energy-data-fallback-2026-12-26.md:145."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "ledger-burst-forensics-2026-12-28.md:53": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: Any future day whose rows deviate >±25% from N_builds x (R_base + R_dp) is NOT explained by build-count x inventory x multiplexing and reopens the model (candidate causes: a gate changed its emission wiring, or a novel external event — e.g. the sidecar-drift batches — changed a gate's conditional mu Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item ledger-burst-forensics-2026-12-28.md:53."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "notebook-self-census-2026-12-28.md:152": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: - Falsification hook (project DoD): any future notebook lifecycle shipped CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?). Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item notebook-self-census-2026-12-28.md:152."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "synthesis-series-index-2026-12-18.md:536": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: deemed unnecessary (closure belongs in memo #34 sec-6). Falsification hook: CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?). Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item synthesis-series-index-2026-12-18.md:536."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T08:46:51Z) ---
    "synthesis-series-index-2026-12-18.md:547": dict(
        status="PENDING", live=True,
        condition="AUTO-STUB at memo ship/edit: falsified growth assumption + retained falsification hook. Backlog #60 CLOSED. CANDIDATE EXTRACTION-FP (no condition syntax; prose fragment?). Curate the real falsification condition at next adjudication.",
        note="Auto-stubbed by bin/verdict-gap-gate.py at 2026-12-28T08:46:51Z (mode-A ship-lag / mode-B edit-shift closure). Seed text from inventory item synthesis-series-index-2026-12-18.md:547."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T11:01:08Z) ---
    "event-horizon-watch-2026-12-28.md:41": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) '16->20. The falsification hook fired and was repaired inside one day —' from memo sec-F2 prose.",
        note="Prose fragment in Findings (F2) mis-extracted as a hook; not self-contained. Real hooks live at :58 (EH-1) and :61 (EH-2). Adjudicated 2026-12-28 12:0x CET at memo#37 closeout. (Was auto-stub PENDING 2026-12-28T11:01:08Z.)"
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T11:01:08Z) ---
    "event-horizon-watch-2026-12-28.md:58": dict(
        status="PENDING", live=True,
        condition="EH-1 (CORE): an event fires in an authoritative source but is absent from the horizon table = aggregator blind spot; reopen and extend section coverage. (Fired once on day one in the coverage direction — hook-verdicts deadlines invisible; repaired 11:3x CET, tracked 16->20.)",
        note="Pinned at source in bin/event-horizon.py docstring 2026-12-28; restated in memo#37 for ledger coverage. Curated from auto-stub 2026-12-28 12:0x CET."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T11:01:08Z) ---
    "event-horizon-watch-2026-12-28.md:61": dict(
        status="PENDING", live=True,
        condition="EH-2 (SCOPE): a horizon ETA off by more than +/-50% vs the actual fire (frozen-archive fired 13d early — memo#36 class) = rate-source recheck required; the two-factor model or the source selection is wrong.",
        note="Pinned at source in bin/event-horizon.py docstring 2026-12-28; restated in memo#37 for ledger coverage. Curated from auto-stub 2026-12-28 12:0x CET."
    ),
    # --- AUTO-STUB (verdict-gap-gate 2026-12-28T11:32:56Z) ---
    "ledger-burst-forensics-2026-12-28.md:72": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) 'FROZEN share 6.55% -- ABOVE the 5% 12-27 baseline -> falsification hook 2 (FROZEN-premise) NOT triggered' — R1 checklist result prose, not a standalone hook.",
        note="Adjudicated 2026-12-28 12:3x CET same-tick (was auto-stub PENDING 2026-12-28T11:32:56Z). The fragment narrates the R1 result of the ledger-5k MET review (12:18 CET): the FROZEN-premise hook was EVALUATED and NOT triggered (6.55% > 5% baseline). The real live hook of this memo is :53 (the +/-25% daily-deviation model hook). Inventory item arose when the 12:18 review edit shifted the memo's inline-extraction surface."
    ),
    # --- consolidation-analogy step 2 (memo #38, pinned 2026-12-28 15:5x CET) ---
    "consolidation-analogy-2026-12-28.md:46": dict(
        status="SUPERSEDED", live=False,
        condition="(agenda line, §6 Q3) 'Pin the falsification hook: any future shipped memo claim found to REQUIRE raw-ledger rows...'",
        note="Preliminary agenda form of the hook; replaced by the pinned final form at :87 (H38-1) in the same step-2 edit. Not a live condition."),
    "consolidation-analogy-2026-12-28.md:83": dict(
        status="EXTRACTION-FP", live=False,
        condition="(fragment) '**Q3 - falsification hook pinned at source.** See 9.'",
        note="Pointer fragment to the pinned section; not self-contained. Real hook lives at :87."),
    "consolidation-analogy-2026-12-28.md:85": dict(
        status="EXTRACTION-FP", live=False,
        condition="(heading) '## 9. Pinned falsification hook (step 2, Q3)'",
        note="Section heading, not self-contained. Real hook lives at :87."),
    "consolidation-analogy-2026-12-28.md:87": dict(
        status="PENDING", live=True,
        condition="H38-1: a shipped memo claim later found to REQUIRE a raw-ledger row that was available in the derived FROZEN layer at ship time falsifies the 12-18/12:18 sufficiency verdict; first such claim flips SUFFICIENT -> INSUFFICIENT and reopens consolidation review as CONSOL-MERGE-class work.",
        note="Pinned at source 2026-12-28 by consolidation-analogy step 2 (memo#38 §9). Event-driven, indefinite window. Live."),
    "arrival-latency-2026-12-29.md:41": dict(
        status="PENDING", live=True,
        condition="H39-1 (digest-scheduled model): a lag-0 record whose incident date is AFTER the 06:30Z digest start of its arrival day falsifies digest-scheduled ingestion (implies continuous/pre-digest ingestion); flips the model to hybrid and reopens the memo#39 section-4 batch-boundary prediction. Re-test on every corpus growth batch.",
        note="Pinned at source 2026-12-29 by arrival-latency-census step 2 (memo#39 §5). Event-driven, indefinite window. Current evidence: sole lag-0 record dated before the cut - model holds."),
    "digest-1229-runbook-2026-12-28.md:58": dict(
        status="PENDING", live=True,
        condition="H-A (yield model): digest lands and corpus < 172 -> the weekend-yield archaeology (Sat 9/Sun 11, ~10/day) is wrong; re-derive before the next threshold ETA.",
        note="Runbook seeded 2026-12-28 16:0x with 3 hooks; verdict regeneration skipped that tick, discovered missing 2026-12-29 04:1x by coverage gate. Event-driven at digest MET, indefinite window. Live."),
    "digest-1229-runbook-2026-12-28.md:61": dict(
        status="PENDING", live=True,
        condition="H-B (tool stability): corpus-172-hooks.py errors at MET, or its CHECK C/D outcomes on the unchanged 166-row prefix differ from the pinned baseline -> tool regression, not corpus growth; fix before flipping verdicts.",
        note="Same tick discovery as :58. Preflight 2026-12-29 03:2x verified H-B output identical to pinned baseline (no drift) - hook holds, verdict stays PENDING until MET execution. Live."),
    "digest-1229-runbook-2026-12-28.md:64": dict(
        status="PENDING", live=True,
        condition="H-C (rebase integrity): post-R3 watermark index != corpus last index, or the hourly build reports the watermark PENDING/stale -> rebase incomplete.",
        note="Same tick discovery as :58. Event-driven at digest MET (R3 watermark rebase step), indefinite window. Live."),
    "digest-1229-runbook-2026-12-28.md:71": dict(
        status="EXTRACTION-FP", live=False,
        condition="(inline fragment) 'state.json updated. Falsification hooks H-A/H-B/H-C recorded as evaluated.' - DoD sentence tail captured by the falsification-hook phrase scan; not self-contained.",
        note="Real hooks live at :58/:61/:64. Adjudicated 2026-12-29 04:1x."),
    "nrsb-posture-mapping-2026-12-29.md:31": dict(
        status="PENDING", live=True,
        condition="H40-1 (category coverage): >50% of NEW SE-linked records in a future growth batch are NO-MATCH against NRSB-recognized categories falsifies the lab-SE-classes-within-national-categories claim; re-derive the memo#21 class taxonomy before posture use. Re-test on every growth batch >=5 new SE recs.",
        note="Pinned at source 2026-12-29 by nrsb-posture-mapping step 3 (memo#40 §5). Step-2 evidence: strict falsification not met even at keyword floor (3/51 NO-MATCH, all adjudicated non-events/drift artifacts). Event-driven, indefinite window. Live."),
    "nrsb-posture-mapping-2026-12-29.md:32": dict(
        status="PENDING", live=True,
        condition="H40-2 (recurrence persistence): Cybersäkerhetskollen 2026 dropping the recurrence language (measurable improvement closing deficiencies) falsifies the H33-1-at-national-scale claim and demands re-examination of lab-side recurrence findings as window-scoped measurement artifacts.",
        note="Pinned at source 2026-12-29 by nrsb-posture-mapping step 3 (memo#40 §5). Current evidence: 2025 round explicit recurrence language. Event-driven at CSK 2026 round (instrument ownership may shift to NCSC 2026-07-01), indefinite window. Live."),
    "eeg-artifact-lineage-2026-12-29.md:33": dict(
        status="PENDING", live=True,
        condition="H41-1R (claim-level resolution rule): a future lab FP adjudication where a DETECTOR-LEVEL self-referential artifact claim is resolved ONLY by an independent instrument (no same-instrument remediation/re-verification path), OR a SIGNAL-LEVEL existence claim resolved only by same-instrument accumulation (no independent apparatus), falsifies the claim-level rule; either class shows mechanism choice is instrument-availability-driven, not claim-level-driven. Current evidence: 14/14 specimens consistent (10 same-instrument all detector-level; 4 independent all signal-level-or-adjudication-layer). Re-test at every FP census.",
        note="Pinned at source 2026-12-29 by eeg-artifact-lineage step 3 (memo#41 §5). Refined from draft H41-1, which step-2 PARTIALLY FALSIFIED on the lab side (same-instrument remediation dominates FA-event resolution); the refinement is the finding. Live."),
    "eeg-artifact-lineage-2026-12-29.md:34": dict(
        status="PENDING", live=True,
        condition="H40-series consistency: if H41-1R ever requires retracting H40-1 or H40-2 (memo#40) - e.g. a growth batch where the claim-level distinction misclassifies an SE-linked NO-MATCH adjudication - memos #40 and #41 are jointly falsified and must be re-adjudicated together, not independently.",
        note="Pinned at source 2026-12-29 by eeg-artifact-lineage step 3 (memo#41 §5). Cross-memo coupling hook; live."),
    "national-exercise-cadence-2026-12-29.md:36": dict(
        status="PENDING", live=True,
        condition="H42-1R (cadence-recurrence coupling, 2026-baseline): when NCSC årsberättelse 2026 publishes, count 2026 exercise events month-resolved and compare vs the 2025 baseline (8 NCSC-tagged, Oct peak). Material cadence change (outside +/-25% per month-cluster or a new peak month) WHILE CSK/NRSB recurrence language persists unchanged falsifies the coupling premise in the decoupled direction; memo#40 F2 national analogue re-scoped as coincidence-of-cadence. Instrument fails to publish a comparable count -> F3 instrument-inception constraint extends, hook re-defers.",
        note="Pinned at source 2026-12-29 by national-exercise-cadence step 3 (memo#42 §5). Refined from draft H42-1: step-2 F3 instrument-inception (årsberättelse 2025 = first under FRA mandate, no comparable 2024 count) makes 2025 a baseline year; testable only from 2026. Event-driven at årsberättelse 2026, indefinite window. Live."),
    "national-exercise-cadence-2026-12-29.md:37": dict(
        status="PENDING", live=True,
        condition="H42-2 (supplier-exercise absence): if NCSC årsberättelse 2026, RIB arsredovisning 2026, or MSB/FOI exercise documentation lists suppliers (leverantörer) among exercise participants or observers, the absence-in-documentation finding is falsified at the documentation layer; re-examine the memo#21 supplier class for exercise participation the 2025 capture missed (capture-vs-reality error, not documentation gap).",
        note="Pinned at source 2026-12-29 by national-exercise-cadence step 3 (memo#42 §5). Current evidence: captured 2025 participant lists = agencies/CI operators/MISP group only; suppliers (memo#21 ~40% SE incident class) absent from exercise documentation. Documentation-layer claim only. Event-driven at 2026 documentation, indefinite window. Live."),
    "sector-country-matrix-2026-12-29.md:23": dict(
        status="PENDING", live=True,
        condition="H43-1 (bucketing-dependence of the SE-concentration claim): any future use of 'SE incidents concentrate in the economic axis' must state its bucketing rule. If the sector-vocabulary decision is executed (field split into sector / tech_layer / jurisdiction) and the matrix re-derived on the SPLIT fields: convergence of SE shares across the former axes (no axis >40% SE) falsifies the axis-dependence headline as a conflation artifact; persistence of a >45% SE share on one axis after the split confirms the headline was real.",
        note="Pinned at source 2026-12-29 by sector-country-matrix step 3 (memo#43 §4). Current evidence: step-2 re-bucketing of jurisdiction compounds FLIPS the SE majority (gov 46% vs economic 34% broad-gov; economic 55 vs gov 4 strict-census) - the 12-22 census borderline class is ~half of SE label instances, headline-bearing not just instance-bearing. Event-driven at sector-vocabulary decision, indefinite window. Live."),
}


STATUS_ORDER = ["FIRED", "FIRED-PARTIAL", "FIRED-ADJACENT", "NOT-FIRED",
                "PENDING", "PENDING-UNPINNED", "SUPERSEDED", "EXTRACTION-FP"]


def main():
    if not os.path.exists(INV_PATH):
        print("hook-verdicts: inventory missing at %s (run hook-inventory.py first)" % INV_PATH)
        return 2
    inv = json.load(open(INV_PATH))
    items = inv.get("items", [])

    inv_keys = ["%s:%s" % (it["file"], it["line"]) for it in items]
    inv_set = set(inv_keys)
    ver_set = set(VERDICTS.keys())

    missing_verdict = sorted(inv_set - ver_set)   # inventory item with no verdict
    orphan_verdict = sorted(ver_set - inv_set)     # verdict with no inventory item

    results = []
    for it in items:
        key = "%s:%s" % (it["file"], it["line"])
        v = VERDICTS.get(key)
        results.append({
            "key": key,
            "file": it["file"],
            "line": it["line"],
            "class": it.get("class"),
            "status": (v or {}).get("status", "UN adjudicated"),
            "live": (v or {}).get("live", None),
            "condition": (v or {}).get("condition", ""),
            "note": (v or {}).get("note", ""),
        })

    # counts
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    live = [r for r in results if r["live"]]
    fired_resolved = [r for r in results if r["status"].startswith("FIRED") or r["status"] == "NOT-FIRED"]

    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": "hook-verdicts.py step3 (condition-level adjudication)",
        "total": len(results),
        "counts_by_status": {s: counts.get(s, 0) for s in STATUS_ORDER},
        "coverage": {
            "inventory_items": len(inv_set),
            "verdicts": len(ver_set),
            "missing_verdict": missing_verdict,
            "orphan_verdict": orphan_verdict,
            "complete": not missing_verdict and not orphan_verdict,
        },
        "live_hooks": [{"key": r["key"], "status": r["status"], "condition": r["condition"]} for r in live],
        "results": results,
    }

    tmp = OUT_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, OUT_PATH)

    # ---- report ----
    print("hook-verdicts: %d inventory items, %d verdicts" % (len(inv_set), len(ver_set)))
    print("coverage: %s" % ("COMPLETE" if out["coverage"]["complete"] else "DRIFT"))
    if missing_verdict:
        print("  MISSING VERDICT (inventory item w/o verdict): %s" % missing_verdict)
    if orphan_verdict:
        print("  ORPHAN VERDICT (verdict w/o inventory item): %s" % orphan_verdict)
    print("\ncounts by status:")
    for s in STATUS_ORDER:
        if counts.get(s):
            print("  %-18s %d" % (s, counts[s]))
    print("\nLIVE hooks (still awaiting a falsification event): %d" % len(live))
    for r in live:
        print("  [%s] %s" % (r["status"], r["key"]))
    print("\nresolved (FIRED*/NOT-FIRED): %d" % len(fired_resolved))
    print("wrote %s" % OUT_PATH)
    return 0 if out["coverage"]["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())