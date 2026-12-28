# Synthesis memo #20 — retention and decay from systems consolidation (2026-12-27)

Project: consolidation-retention-policy (menu b+d). Data: step-1 retention-surface
inventory (state.json project entry, 04:31 CET) + ring measurement this tick
(17 live snaps spanning 2026-12-26 14:16 UTC .. 2026-12-27 03:00 UTC, ~hourly
cadence; corrupt/ empty). Method: map each named mechanism of systems
consolidation science onto one lab memory surface, then derive decay tiers from
the mechanism that surface actually implements.

## Thesis under test

Every retention constant in this lab is currently arbitrary: KEEP=72 chosen
without derivation, "append-only-forever" chosen without asking what the
append-only surface is FOR, recent capped at 20 without a recurrence-window
argument. Consolidation science makes different predictions per surface class.
If the mapping below yields tier assignments that contradict the lab's observed
failure history (memo #18 census: every drift class recurred BEFORE its
detection instrument existed), the mapping is wrong.

## Mechanism x surface mapping

| consolidation mechanism | what the science says | lab surface implementing it | retention verdict |
|---|---|---|---|
| Hippocampal replay / standard consolidation (Squire-Kandel; Tonegawa replay 1994) | episodic traces are replayed and gradually rewritten into cortex; the raw episodic trace becomes dispensable ONLY after consolidation completes | lab-notebook.md (episodic ledger) -> proposals/*.md memos (semantic consolidation) | notebook stays append-only (hard limit), but its VALUE is consolidation coverage: a line not yet cited by any memo is unconsolidated episodic trace; a line cited by a memo has been replayed |
| Complementary learning systems (McClelland-McNaughton-O'Reilly 1995) | fast-episodic and slow-statistical systems must coexist; the fast system's noise is tolerable BECAUSE the slow system extracts structure from it | incidents.jsonl + alarm-ledger (fast perceptual traces) vs memo/index layer (slow structure) | the noisy surface earns its keep only while the slow layer keeps extracting; a census that stops running makes the raw surface pure noise |
| Synaptic homeostatic downscaling (SHY, Tononi-Cirelli) | decay is ADAPTIVE pruning, not failure; what is pruned is what was never reinforced | alarm-ledger FROZEN class (ledger-yield-census classifier) | FROZEN rows are the lab's only legitimately prunable content class; TRANSIENT/NOVEL rows are still being reinforced and must never be archived |
| Reconsolidation (Nader) | every retrieval makes a trace labile and re-storable; retrieval is an update event, not a read | series-index addendum pattern; hook-verdicts status flips | memos and hooks are never frozen-on-write; each adjudication rewrites them in place (append-only addenda), which is why the index must stay TIER 0 |
| Rational forgetting (Anderson; Ebbinghaus) | decay rate should match the rate at which content stops being referenced | open_threads, prediction-registry, live hooks | content that is STILL BEING REFERENCED must not decay regardless of age; age alone is never a decay trigger in this lab |

## Decay-tier recommendations (the deliverable)

- TIER 0 — NEVER DECAY: open_threads, user-decision gates, prediction-registry
  entries + hook-verdicts statuses, series-index, closed-projects.jsonl.
  These are the cortical skeleton: slow-learning structure whose loss re-opens
  a recurrence class (memo #18: recurrence precedes every detection instrument).
- TIER 1 — CONSOLIDATE-THEN-ARCHIVE: notebook lines older than ~90 days that
  are cited by a memo. No pruning (append-only hard limit) — instead a
  COVERAGE obligation: every old line is either cited by a memo or explicitly
  superseded. The notebook-index tool is the retrieval path, not decay.
- TIER 2 — CLASS-BOUND DECAY: alarm-ledger FROZEN rows beyond the census
  window may be archived to a cold file; TRANSIENT/NOVEL never. This is the
  only surface where SHY-style pruning is mechanism-correct.
- TIER 3 — ROTATE: state-backup ring. KEEP=72 at observed ~hourly cadence =
  ~72h (~3 days) full coverage. VERIFIED SUFFICIENT given the hourly
  detection backstop (state-backup --verify in tool-smoke LOCAL manifest):
  detection latency ~1h is 72x inside the retention window. The failure mode
  is NOT slow state change — it is a BUILD TIMER STALL >72h: the ring then
  rotates past the last good snapshot and corruption becomes unrecoverable.

## Findings

- F1: ring coverage measured, not assumed: 17 snaps / ~13h, oldest 12-26
  14:16 UTC; KEEP=72 not yet reached; effective retention ~3 days when full.
- F2: the ring's real vulnerability is timer stall, not content staleness —
  the detection backstop and the retention window are the same clock, so a
  stall disables both simultaneously. This is the single point worth watching.
- F3: no surface in the lab currently violates its tier under the mapping
  except one latent risk: alarm-ledger has no cold-archive path yet (FROZEN
  rows accumulate), so TIER 2 is recommended-but-unbuilt.
- F4: "append-only-forever" is correct for notebook/incidents ONLY under the
  replay reading — the append-only surface is the hippocampal proxy and its
  value is what the memo layer extracts from it. An append-only surface with
  no extraction running has degenerated to a cache.

## Falsification hooks

H20-1: If any TIER 0 surface (open_thread, registry entry, live hook) is later
found silently DROPPED rather than archived after a state-write incident, the
tier-0 classification is FALSIFIED — the drop must appear as a diff against
state-archive.jsonl. Testable on the next corruption/restore event.

H20-2: If a FROZEN alarm-ledger row from before 2026-12-01 re-classifies as
TRANSIENT/NOVEL on a later census run (delta constancy broken), the
FROZEN-archive recommendation is unsafe — consolidation happened too early.

H20-3: If the hourly build timer stalls >72h and a subsequent corruption is
found unrecoverable (no good snapshot in ring), F2's single-point claim is
confirmed and the remedy (decouple retention clock from build clock, e.g. keep
a last-known-good pointer) becomes mandatory.

## Relation to the series

Memo #18 (drift recurrence) showed detection never stops writer-behavior
recurrence; memo #19 mapped where enforcement exists. This memo supplies the
missing retention half: WHICH surfaces may decay and which must never be
forgotten, derived from the consolidation mechanism each surface implements.
---
## Addendum 2026-12-27 05:0x CET — F3 DECISION: PARKED with quantified trigger (project closeout)

Step-3 decision on the one unbuilt TIER-2 recommendation (alarm-ledger FROZEN
cold-archive path): **PARK, do not build now.**

Evidence: live census 05:0x CET — 2462 ledger rows, v2 classes TRANSIENT=193,
FROZEN=123, NOVEL=6. FROZEN pressure is ~25 rows/day; the ledger is 5% FROZEN.
Hard constraint: the ledger is append-only-forever, so an "archive" can only be
a derived extracted-view (rows stay in place), whose value materializes only
when a yield reader must exclude archived rows — not before.

Trigger (backlog item #60): build bin/frozen-archive.py when EITHER
  (a) FROZEN rows >= 300, OR
  (b) alarm-ledger.jsonl >= 1.0 MB.
At current growth both land ~2027-01-10..15. Rationale recorded per memo #18
design rule: no instrument before pressure; the tier recommendation stands as
the built item's rationale.

Closeout verdict: DoD MET — memo #20 live (mapping + 4 tiers + hooks H20-1/2/3
pinned 113/113 COMPLETE), series-index addendum, mirror c1fc6c7 gh-api verified,
notebook logged, F3 resolved (parked w/ trigger). PROJECT CLOSED.

---
ADDENDUM 2026-12-28 07:5x CET — TRIGGER FIRED (live-fire verified, backlog #60 CLOSED)

The row-trigger fired NATURALLY at 2026-12-28 06:46 UTC: FROZEN 301 >= 300
(byte trigger not met: 960095 B < 1.0 MB — row trigger leads). Growth assumption
falsified: memo projected ~25 FROZEN rows/day -> trigger ~2027-01-10..15; actual
ledger grew 2462 -> 4169 rows in <24h (digest-day burst), trigger landed 13 days
early. The pre-build (frozen-archive-precursor, seeded 06:52 CET same morning)
made the trigger tick pure execution: the build-wired trigger check self-executed
the derived-view write on MET (state/frozen-archive.jsonl, 305 rows, verify
305 == census FROZEN, rc0), observed in the 06:46 UTC build. While the trigger
stays met, every hourly build refreshes the derived view idempotently.
Falsification hook retained: if a yield reader ever needs archived-row exclusion
and the derived view is stale (>1 build behind live census), the refresh wiring
is the defect locus.

---
ADDENDUM 2026-12-28 08:3x CET — MEMO #36 CLOSEOUT (two-factor growth model)

Memo #36 (ledger-burst-forensics) explains the growth miss quantified in the
07:5x addendum above: the ~25-rows/day assumption failed on BOTH factors
(builds/day ~30 not ~1 under active projects; per-build rate ~38 not ~25),
neither time-linear. Corrected model for any future trigger ETA on this ledger:
rows/day = N_builds x (R_base ~23 +/-2 + R_dp ~17.7), fit-tested within +/-8%
on all 4 observed days. Operational rule for TIER-2/3 thresholds (retention,
consolidation, future frozen-archive-style triggers): compute ETAs from expected
build count x wiring-inventory rate, never from calendar-time extrapolation of
a single observation. Falsification hook (memo #36): any day >+/-25% off the
model reopens it. Memo #36 DoD MET; project CLOSED.
