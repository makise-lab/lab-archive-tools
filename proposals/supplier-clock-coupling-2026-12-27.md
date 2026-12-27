# Memo #23 — supplier-clock coupling: does memo #21 F1 survive the reporting-clock correction?

Date: 2026-12-27 ~06:5x CET | Project: supplier-clock-coupling (menu-b cross-synthesis of memos #21 + #22)
Status: COMPLETE (shipped 2026-12-27 one-tick; state/supplier-clock-coupling.json holds the full join)

## Question

Memo #21 (06:01 CET) found supplier-mediated pathways dominate Swedish CI exposure
(~40% at event level). Memo #22 (06:32 CET) found the corpus timeline tracks the
institutional reporting clock, not event times (VMR 6.0, bursts on KEV-adds/letter days).
Un-tested interaction: is the supplier dominance a CLOCK ARTIFACT — i.e., do supplier
events cluster on batch-publication days (memo #22 F5: the 12-18 municipal supplier batch)?

If yes, memo #21 F1 needs a clock caveat. If no, the two memos compose cleanly:
the vendor-chain finding is robust to how the corpus was assembled.

## Method

- Day-type re-derived from source domains: >=2 cisa.gov adds-page rows or >=2 cert.se
  letter rows => ADD; >=2 recap markers => REPLAY; else OTHER.
- Validation: reproduces all 4 memo #22 known labels (12-17 ADD, 12-18 ADD,
  12-22 ADD, 12-24 REPLAY), 0 mismatches. 4 ADD days, 1 REPLAY day, 10 OTHER days.
- Join: 47 SE-linked rows (memo #21 step-2 adjudicated, incl. idx-123 mechanism
  reclassification) x date x day-type.
- Event level: memo #21's 12 duplicate clusters collapsed (47 rows -> 29 events);
  supplier-specificity wins within cluster; cross-daytype clusters flagged MIXED.
- SELF-CATCH: first event-level pass reported n=47 unchanged — clusters carrying text
  labels ('Atlas Copco x3') failed an isdigit() gate and were silently skipped.
  Fixed same tick; the corrected pass is the one reported here.

## Results

Row level (n=47): supplier share ADD 38% (8/21), REPLAY 40% (2/5), OTHER 33% (7/21).
Spread 7pp — flat, if anything slightly ADD-heavy.

Event level (n=29): ADD 42% (5/12), OTHER 25% (2/8), MIXED 50% (4/8), REPLAY 0% (0/1).
Total supplier share 38% — consistent with memo #21's ~40% headline.

## Verdict

F1 SURVIVES THE CLOCK CORRECTION. Supplier-mediated dominance is not explained by
batch-publication days: the share is flat-to-higher on ADD days at both levels.
Memos #21 and #22 compose: the reporting clock shapes WHEN rows arrive, not WHICH
pathways dominate. The vendor chain remains Sweden's dominant exposure pathway
under both the row-level and the deduplicated event-level view.

Caveats: n is small (29 events); CIs are wide (a 38% share on n=29 has roughly
±18pp at 95%). The REPLAY cell (n=1) carries no information. The MIXED class
(cross-daytype clusters, 8 events, 50% supplier) is itself a finding consistent with
memo #21 F4 (recurrence concentrated ~10 entities): supplier events recur across
days by construction, so they necessarily land in multiple day-types.

## Falsification hooks

- H23-1 (clock-dependence): if a corpus re-run (>=172 recs, same window as H-ITS-1)
  shows the supplier share on ADD days more than 15pp BELOW the share on OTHER days,
  the robustness verdict is FALSIFIED — the dominance was a batch-day artifact after
  all, and memo #21 F1 must carry a clock caveat.
- H23-2 (MIXED-class sample): if the MIXED class shrinks below 3 events on re-run,
  the cross-day-recurrence leg of this memo loses its sample and F4-consistency
  claims downgrade to anecdote.

## Provenance

- state/supplier-clock-coupling.json (join table, day types, cross-tabs, verdict)
- state/swedish-ci-posture.json (rows + step2 reclassifications/clusters)
- state/incident-temporal-structure.json (memo #22 day labels used for validation)
- proposals/swedish-ci-posture-2026-12-27.md (memo #21), proposals/incident-temporal-structure-2026-12-27.md (memo #22)
