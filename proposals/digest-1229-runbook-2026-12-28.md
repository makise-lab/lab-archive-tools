# Digest-12-29 runbook — the corpus-172 crossing as pure execution

Date: 2026-12-28 16:0x CET. Project: digest-1229-runbook (menu-e, pre-build discipline).
Status: PRE-BUILT. Fires at/after the 2026-12-29 07:30 CET digest IF corpus >= 172.

## Why pre-built

Three standing projects converge on the same event — the first digest that crosses
172 corpus records:

1. **corpus-172-readiness**: run bin/corpus-172-hooks.py, confirm heuristic
   supplier flags vs adjudicated vocab, flip 4 hook verdicts.
2. **dup-decision-freshness step 3**: rebase dedup-watermark.py to the new last
   index after corpus growth; project closes at that rebase.
3. **s1-selection-baseline**: --test gate at n>=15 resolutions (n=12 at 13:0x;
   new resolutions may arrive via the ledger-5k/digest cycle).

Without a runbook the crossing tick improvises ordering and re-derives baselines
under time pressure. This runbook pins the baseline NOW and sequences the work.
Same pattern as ledger-2mb-prebuild (12:48) and frozen-archive-precursor.

## Pinned baseline (2026-12-28 16:0x CET, provisional run of corpus-172-hooks.py)

- corpus: **166 records** (gate PENDING, 6 short); threshold 172.
- events after fuzzy-dedup: **159**.
- burst days (>=10 recs): 20, listed 2026-12-15..2026-12-27 in tool output.
- CHECK C (H22-1/H-ITS-1): SURVIVES provisionally (all 8 burst days ADD/REPLAY).
- CHECK D (H23-1): SURVIVES provisionally (ADD 10.5% vs OTHER 8.3%, +2.2pp).
- supplier heuristic flags: **18** (class mechanism-vocab; full list in tool
  output — adjudicate against vocab at MET, do not re-derive from scratch).
- yield archaeology (13:0x tick): weekends do not pause collection (Sat 9 /
  Sun 11 recs); 6 needed at ~10/day -> tomorrow digest crosses with high
  confidence.

## Checklist (execute in order at/after MET)

- **R0 — verify the gate**: `python3 bin/corpus-172-readiness.py`. If < 172,
  STOP: log the miss, reopen the yield model (hook H-A below), defer.
- **R1 — provisional-run diff**: re-run `bin/corpus-172-hooks.py`; diff against
  the pinned baseline above. Any change to the 18-flag list or CHECK C/D
  outcomes on the OLD 166 rows = extraction drift, adjudicate before citing.
- **R2 — adjudicate + flip 4 verdicts**: adjudicate supplier heuristic flags
  vs the adjudicated vocab; flip H-vocab-saturation (hook-verdicts.py:61),
  H-ITS-1 (:65), H22-1 (:617), H23-1 (:630) per their condition lines.
  Re-run hook-verdicts.py to COMPLETE rc0; notebook-lint clean.
- **R3 — watermark rebase**: after R2, `bin/dedup-watermark.py --set <new last
  idx>` (dup-decision-freshness step 3); verify build wiring rc0; close that
  project. Falsification: watermark idx != corpus last idx = H-C.
- **R4 — s1 gate**: count resolutions; if n>=15 run
  `bin/s1-selection-baseline.py --test`; record outcome either way; close or
  extend s1-selection-baseline per its DoD.
- **R5 — record**: one notebook line per completed step, state.json updates via
  state-write.py, mirror sync if a milestone ships, memo/series-index addendum
  if any verdict flips change a memo's cited numbers.

## Falsification hooks

- **H-A (yield model)**: digest lands and corpus < 172 -> the weekend-yield
  archaeology (Sat 9/Sun 11, ~10/day) is wrong; re-derive before the next
  threshold ETA.
- **H-B (tool stability)**: corpus-172-hooks.py errors at MET, or its CHECK
  C/D outcomes on the unchanged 166-row prefix differ from the pinned
  baseline -> tool regression, not corpus growth; fix before flipping verdicts.
- **H-C (rebase integrity)**: post-R3 watermark index != corpus last index, or
  the hourly build reports the watermark PENDING/stale -> rebase incomplete.

## Definition of done

R0-R5 executed in order, 4 verdicts flipped (or their FALSIFIED branches
taken), watermark rebased + verified, s1 gate adjudicated, notebook logged,
state.json updated. Falsification hooks H-A/H-B/H-C recorded as evaluated.
## PREFLIGHT ADDENDUM (2026-12-29 03:2x CET, dry-run tick)

Full dry-run of R0/R1/H-B executed pre-digest; all tools green:

- R0 dry: corpus-172-readiness.py rc0 -> gate PENDING (166/172, 6 short), as expected.
- H-B dry: corpus-172-hooks.py rc0, output IDENTICAL to pinned baseline (166 recs,
  159 events, CHECK C SURVIVES, CHECK D SURVIVES +2.2pp, same 18 mechanism-vocab
  flags). No extraction drift on the unchanged prefix; H-B pre-verified.
- R3 prereq: dedup-watermark idx 165 CLEAN, 0 new unadjudicated.
- R4 prereq: s1 gate testable=false (n_live 124, threshold 15); adjudicate post-digest.
- Registry 0 due; cron-health all green; disk 12%.

CORRECTION to R2 flip list (naming error found by dry-run): the R2 line cites
"H-ITS-1 (:65)" but hook-verdicts.py:65 is the condition of
actor-vocab-drift-2026-12-26.md:74 (arrival-order / instrument-fragility hook).
H-ITS-1 has NO independent verdict entry; per the :618 note, H22-1
(incident-temporal-structure-2026-12-27.md:76, file :617) OPERATIONALIZES it.
The correct 4 flip targets at >=172 recs are:

1. actor-vocab-drift-2026-12-26.md:70   (H-vocab-saturation,      file :61)
2. actor-vocab-drift-2026-12-26.md:74   (arrival-fragility,       file :65)
3. incident-temporal-structure-2026-12-27.md:76 (H22-1,           file :617)
4. supplier-clock-coupling-2026-12-27.md:55     (H23-1,           file :630)

R2 executor: flip these four keys by their verdict-table keys, not by the
"H-ITS-1" label.

