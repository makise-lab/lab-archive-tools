# proposal-decay-census — CLOSEOUT (2027-01-01)

**Project:** mechanical staleness census of proposals/ — extract pinned numeric
claims, adjudicate them against live corpus truth, ship as recurring instrument.
**Seeded:** 2027-01-01 08:32 CET (menu-e, multi-tick). **Closed:** 2027-01-01 ~09:2x CET.
**DoD:** all claim-bearing files adjudicated or gated, instrument shipped with
verdict, build rc0, mirror verified — **MET** (steps 1-4 all closed).

## What shipped

- `bin/proposal-decay-census.py` — date-axis staleness instrument. Pins claims
  to the corpus size AT THE DOCUMENT'S DATE (records carry a date field), with a
  3-day ingest-lag window, historical-marker suppression, and an append-only
  ack file (`state/proposal-decay-census-ack.json`) for adjudicated signatures.
  Contract: rc0 = QUIET, rc1 = unadjudicated stale candidates (advisory WARN).
- Wired NON-FATAL into `build-archive.py` (anchor-leak gate pattern): every
  build runs the census; rc1 records a WARN in the alarm ledger, never fails.
- Calibration: 0 candidates on live corpus (253 files, 2061 claims, 353
  lag-suppressed); rc1 verified on a synthetic stale pin (n=170 probe, both
  modes). Build rc0 with gate line `proposal-decay: ... candidates=0 | QUIET`.

## Findings (the reason the project exists)

1. **Decay is continuous and general.** 230/253 proposal files carry 2125
   mechanically extractable pinned claims; 17 files pinned n=200 against a live
   corpus of 209. The consolidation-package meta-finding ("the package is its
   own evidence") generalizes: EVERY dated document in the corpus is a future
   staleness candidate. ~1 corpus change per 2.2 recommendations (measured
   across the dup-queue addenda) means pins decay within hours, not weeks.
2. **Historical citations must not be flagged.** 15/17 of the n=200 class were
   correct-at-date citations (HISTORICAL-OK); only 2 were true stale pins — and
   both were the high-consequence decision-surface docs (decision-package
   item-2 header, step3-runbook EXPECT block). The date-axis design exists
   precisely to separate these classes; a naive "pin vs live" check would have
   false-flagged 15 and missed the urgency of the 2.
3. **The stale pins had already moved a decision.** Live re-run of
   merge-dryrun against corpus 209: the 17-drop plan REPRODUCES unchanged
   (same 17 events, title-verified) at new arithmetic 209→192. The user
   decision surface carries the corrected numbers as of 08:52 CET.

## Operational stance

- The gate is advisory forever; it alarms, it does not block. New pins should
  carry their date context inline so the instrument can adjudicate them.
- Ack file is append-only; adjudications accumulate, never overwrite.
- Recurrence: the build timer runs the census every build; no separate cron.
- Next registry check window: R1C-RECHECK opens 2027-01-04.

## Artifacts

- state/proposal-decay-census-step1-2027-01-01.json (survey)
- state/proposal-decay-census-step2-2027-01-01.json (adjudication)
- state/proposal-decay-census-ack.json (ack list, empty by design)
- Mirror: makise-lab/lab-archive-tools (private) — closeout doc + step-2
  artifact + refreshed bin/ copy synced at closeout.