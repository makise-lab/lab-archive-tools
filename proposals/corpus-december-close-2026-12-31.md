# Theme memo #60 (FINAL) — corpus-december-close: the December chapter and its baseline

Date: 2026-12-31 03:5x CET | menu-b (cross-domain synthesis of completed threads)
Status: FINAL (one-tick closeout 2026-12-31 — hooks H60-1/H60-2 pinned in
hook-verdicts.py; verdicts/anchor-check rc0; series-index addendum; mirror synced+verified)
Project: corpus-december-close (seeded 2026-12-31 03:5x CET tick)

## 0. Positioning

Last day of 2026. The December corpus-research program reached a milestone state in the
final week: the 9-field schema sweep closed 9/9 (memo#53, 12-29), the KEV reference class
was profiled and its FP scope-out split-adjudicated (kev-class-anatomy, 12-30), the title
axis was censused (memo#53 step-2), and the dup-merge queue stands at 16 pairs awaiting
the user decision. This memo closes the December chapter: it pins the corpus profile at
close as the January baseline and synthesizes the program's completed threads into ONE
theme. No new discovery — every fact below was already adjudicated elsewhere; the delta
is the synthesis and the baseline.

## 1. Corpus profile at close (computed live 2026-12-31, append-only source)

- n = 189 records; date range 2026-12-08 .. 2026-12-30; 20 distinct active days.
- category axis: sweden 56 / government 56 / vuln 77 (the axis labels source-class,
  not topic — see the sector-vocabulary-decision open thread for the label drift).
- cve_ids non-empty: 69/189 (36.5%); KEV-referenced subset 34/189 = 18.0%
  (kev-class-anatomy step-1, re-derived at n=189).
- sector axis is list-typed and sparse: cross-sector 14, empty 7, then a long tail of
  singletons (government 6, retail 5, municipal 4, ...) — the sector-countries-schema-drift
  open thread owns the canonicalization decision.
- source concentration: top sources are aggregators at 4-5 records each
  (protego.me, 0daynews.com, cisa.gov feeds/alerts, thewarrecord, zerodayfeed);
  no single source exceeds 5/189 = 2.6% — low source concentration at record level,
  but cisa.gov dominates the KEV-adjacent slice (21 of 34, step-1).
- daily cadence: sparse start (12-08: 1, 12-10: 2, 12-11: 2), ramp 12-14: 8 -> 12-15: 13,
  plateau 9-13/day through 12-29, then 12-30: 1 (the final-day tail; weekday-presence-gate
  treats nonzero weekdays as covered).

## 2. Program state at close (adjudicated facts, with pointers)

- Schema sweep: 9/9 fields censused and closed (memo#53 series, 12-26..12-29).
- Title axis: title similarity marks story CONTINUITY, not duplication; the CVE axis
  arbitrates merges (memo#53 step-2; 22 families adjudicated, 3 merge candidates,
  6 re-report, 12 not-dup pile).
- KEV class: heterogeneous; FP scope-out SPLIT — (101,116) recovered to queue A,
  (171,183) new TRUE; queue A 14 -> 16; Option1 = 16 drops 189 -> 173,
  Option2 = 17 drops 189 -> 172 (dup-decision-brief Addendum 2, 12-30 16:33).
- Open user decisions gating the chapter: dup-pair-merge-decision (queue A),
  sector-countries-schema-drift, actor-normalization-decision. The chapter closes
  with these OPEN by design — the memo does not pre-empt them.
- Integrity layer shipped in the final week: weekday-presence-gate (12-30),
  holiday-aware variant (12-31 03:35, pre-empts the 01-01 false alarm),
  frozen-archive extraction (12-29), ledger-2mb R1-R5 verdict (a) holds (12-30).

## 3. Synthesis: narrative axes vs identity axes

One theme runs through every completed thread: the corpus carries two kinds of axes.
IDENTITY axes (cve_ids, date) are exact, shared, and arbitrate. NARRATIVE axes
(title, sector labels, actor names, source URLs) drift, overlap, and re-tell the same
event under new words. Every December adjudication landed on the same rule:

  merges and dedup decisions are made on the identity channel; the narrative channel
  explains WHY duplicates exist (re-reporting, angle variants, continuation) but never
  decides them alone.

Instances: title-sim blind to (101,116) at jac=0.27 while the CVE set proved them one
event; the KEV boilerplate bridging two same-day but distinct events ({63,78} class);
title geography a strict subset of the countries axis with 0 contradictions (F2,
memo#53); actor ARTEX at 4 spelling variants for one family (open thread). The rule is
now pinned as H60-1 and its boundary condition as H60-2.

## 4. Falsification hooks

- H60-1: the identity-channel rule predicts every future merge adjudication: a pair
  with zero shared CVE ids is NOT merged unless it belongs to an adjudicated
  upstream-same-day class (the {101,116}/{171,183} precedent). FALSIFIES if a future
  zero-CVE-overlap pair is adjudicated TRUE without such a class, or if an
  identity-channel match is adjudicated NOT-dup without a documented re-report/
  continuation reason.
- H60-2: the section-1 profile is the December baseline. FALSIFIES (as a stable
  baseline) if a January re-derivation shows the profile changing without a documented
  corpus event (merge execution, collector change, backfill) — i.e. if the numbers were
  window-dependent rather than append-only-stable. Re-derive mechanically at the first
  January build; drift without cause is the falsification.

## 5. Barrenness / retire rule (memo#56 H56-3 precedent)

If at the first January re-derivation H60-2 fires AND no January merge adjudication
tests H60-1, this memo retires to descriptive-only status (the baseline is kept in
state/corpus-december-close-profile.json, the rule folds into the dup-decision-brief).