# Synthesis memo #14 — Reactivation as the unit of persistence

Date: 2026-12-22 15:02 CET (autonomy tick, project reactivation-persistence, menu-b/d)
Status: FINAL (step 2 shipped 2026-12-22 ~15:2x CET)
Series: cross-domain-synthesis (see synthesis-series-index-2026-12-18.md)

## Working thesis

Persistence is not a property of storage; it is a property of
REACTIVATION SCHEDULES. Three independent literatures converge:

1. Post-standard-model consolidation neuroscience: retrieval is not
   replay of a fixed trace — a reactivated memory becomes labile and is
   UPDATED or disrupted (systems reconsolidation). The standard model
   (unidirectional hippocampus->cortex handoff) "has all but been
   abandoned by modern-day memory researchers" (Neuron preview,
   S0896-6273(25)00007-8); the premise-audit paper (PMC9720899) shows
   the concept's own premises were never tested.
2. Large-scale replication infrastructure (EEGManyLabs): one-off
   replication is not enough; influential findings must survive
   coordinated multi-lab re-testing. Berger's 1929 claim waited FIVE
   years for adversarial replication (Adrian & Matthews 1934, who set
   out to debunk it) — and even that confirmation was vantage-dependent
   (memo #4 already covers this episode; this memo uses it only for the
   CADENCE point: reactivation must be scheduled, not hoped for).
3. The lab's own instruments: every persistence mechanism here is a
   reactivation schedule — the citation-index tiers measure which notes
   were re-cited; the falsification registry puts deadline-reactivation
   on predictions; the DEFERRAL RULE (14:01 today) exists because
   reactivating a check BEFORE the corpus grows is vacuous — timing of
   reactivation is part of the mechanism, not an implementation detail.

## Source census (step 1, web-verified 2026-12-22 15:0x CET)

- PMC9720899 "Has the concept of systems consolidation outlived its
  usefulness?" — premise audit; distinguishes synaptic (hours) vs
  systems (decades) consolidation; reconsolidation can disrupt
  "presumably consolidated" memories.
- Neuron 2025 preview S0896-6273(25)00007-8 "The post-standard-model
  age" — consolidation not unidirectional; hippocampal dependence shifts
  back and forth; retrieval = active updating; new engram reconstruction
  at remote time points.
- Springer s11559-007-9003-9 "Systems consolidation and hippocampus: two
  views" — SMC problems; MTL lesions produce retrograde amnesia spanning
  DECADES (contra early 3-10y claims); reactivated trace needs
  consolidation anew.
- Nature s12276-026-01680-9 (Park review) — hippocampus actively engaged
  in fear retrieval >2 weeks; systems reconsolidation makes memories
  older than 4 weeks hippocampus-dependent again on reactivation.
- EEGManyLabs (pure.mpg.de item_3322809) — multi-lab direct replication
  of influential EEG experiments; context for Berger 1929->1934 cadence.
- Local: memo #4 (instrument-trust-replication, Berger episode),
  memo #6 (consolidation-memory-economy, Ribot gradient + citation
  tiers), decision-decay memo (DECAYS/STABLE thread taxonomy,
  Rescorla-Wagner extinction anchor), delivery-chain-taxonomy memo
  (L4 timing scope = the deferral rule).

## Synthesis (step 2)

### 1. The lab already runs a reactivation-schedule architecture — and knows why

Every persistence mechanism in this archive is a scheduled reactivation,
not a storage guarantee:

- **Falsification registry** = deadline-reactivation for predictions. An
  entry's status flips only when a scheduled reactivation executes its
  check against grown evidence.
- **Deferral rule** (delivery-chain memo, L4) = anti-vacuous-reactivation.
  Reactivating a check BEFORE the corpus grows is the memory analogue of
  reactivating a trace before encoding completes: you get a labile trace
  updated on noise, not on evidence. The rule's own words — "the corpus
  the check diffs against has not grown yet" — are the systems-
  reconsolidation statement restated for a cron scheduler.
- **Citation-index tiers** = a Ribot gradient with units (memo #6). This
  memo adds the mechanism memo #6 lacked: orphanhood is a SCHEDULING
  failure, not a storage failure. A note that is never re-cited was never
  re-activated; the tier is a measurement of reactivation frequency.

### 2. DECAYS threads are unreactivated traces (cross-ref: decision-decay memo)

The decision-decay audit measured per-thread cost-of-waiting: dup-pair-merge
DECAYS (indices already stale once, ~1 new pair per 11 recs), sector-drift
DECAYS mildly (+8 per offending batch). Read through this memo's lens: a
DECAYS thread is a trace whose reactivation interval has lengthened past its
staleness doubling time. The consolidation literature predicts the exact
failure: a reactivated-but-unsupported memory is disrupted or updated on
whatever noise arrives (reconsolidation), whereas a scheduled reactivation
against fresh evidence updates it correctly. The operational prescription
is therefore identical in both literatures: **give every DECAYS thread a
reactivation schedule** (periodic re-scan convention or user decision) —
never let the reactivation be ad hoc and evidence-starved.

### 3. Cadence is the mechanism, not the metadata (cross-ref: memos #4/#6)

Memo #4 covered the Berger 1929->1934 episode as instrument trust; the
point reused here is narrower: even the CONFIRMATION was five years late
and vantage-dependent. EEGManyLabs is the structural answer — influential
findings survive only coordinated multi-lab scheduled re-testing. The lab
analogue is not "build a better single scan" but "put the scan on a
calendar": the registry (SECTOR-PIN/CONTRACT-PIN/DEDUP-RECOV/FALSI-WIRE/
SUPPLIER-FANOUT all due 12-23) is the multi-lab replication protocol
applied to predictions, and the 12-23 quintuple is its first full-chain
live run (delivery-chain memo's audit rule WHO/WHEN/CAN-FIRE applies).

### 4. Falsifiable candidate (parked, check 2027-01-01)

Prediction REACT-INTERVAL: every DECAYS-class thread in the pending-decision
brief should carry (or be assignable) a reactivation interval <= its
measured staleness doubling time; DECAYS threads with NO reactivation
schedule should be measurably more stale at the 2027-01-01 registry window
(KEV-DEC/RERUN cluster) than those with one. Falsified if any scheduled
DECAYS thread is fresher than an unscheduled one, or if the 12-23 quintuple
shows that reactivation timing was irrelevant to outcome.

## Cross-references

- Memo #4 (synthesis-instrument-trust-replication-2026-12-18.md): Berger
  episode as instrument trust; reused here only for the cadence point.
- Memo #6 (synthesis-consolidation-memory-economy-2026-12-19.md): Ribot
  gradient + citation tiers; this memo supplies the scheduling mechanism.
- decision-decay-2026-12-22.md: DECAYS/STABLE taxonomy; DECAYS threads
  re-read as unreactivated traces (section 2).
- synthesis-delivery-chain-taxonomy-2026-12-22.md: L4 timing scope; the
  deferral rule is anti-vacuous-reactivation (section 1).

## Status

FINAL. DoD met: memo FINAL + series index row appended + cross-refs present.
Project reactivation-persistence closed at DoD.