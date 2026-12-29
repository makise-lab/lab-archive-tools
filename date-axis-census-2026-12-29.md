# Date-axis census — memo#51 (second control case for the schema-drift thread)

Date: 2026-12-29 13:2x CET. Corpus: incidents.jsonl live n=175. Baselines: step-1 census
(state/date-axis-census-step1.json) and step-2 adjudication (state/date-axis-census-step2.json).
Project: date-axis-census (steps 1-3). This memo is FINAL.

## Framing: the second zero-drift axis, and why it matters

The category axis (memo#50) established that closed, prompt-fixed choice sets never drift while
open-description fields do. The date axis is the CONTROL-PAIR case: it also never drifts
(175/175 valid ISO YYYY-MM-DD scalars across 19 dates and the full 12-08..12-29 window), but its
enforcement mechanism is DIFFERENT — a format pin in the digest prompt plus a build-time regex gate,
not a closed vocabulary. Two distinct prompt-property mechanisms now both produce zero drift, which
strengthens the schema-drift thread's central claim from one example to a class: drift is prevented
by convention enforced at ingest or at build, and every drift-carrying field (sector, countries,
actors) lacks either.

## Findings

### F1 (step-1, restated): zero notation drift on the date axis
175/175 records carry a valid ISO date. No relative dates, no ranges, no missing values, no mixed
formats. The window is 2026-12-08..2026-12-29 (22 days, 19 distinct; missing 12-09, 12-12, 12-13 —
weekend/holiday gaps in the digest cadence, not data loss).

### F-why (step-2): the drift-free status is two-layer convention enforcement, not event-centeredness
Layer 1: the digest prompt (jobs.json f4e3df0aaee7) pins "date (ISO publication date)" at source —
the same prompt-pin mechanism that fixed the sector-type drift ("sector (array)" pin, 12-22).
Layer 2: validate-dataset.py enforces DATE_RE ^\d{4}-\d{2}-\d{2}$ at every build; 175/175 pass.
Contrast with memo#50: category zero-drift = closed scalar vocab pin; date zero-drift = format pin +
build gate. Different mechanisms, same conclusion — the prompt/build system, not the corpus, decides
which fields move.

### F-backward-jumps (step-2): catalog order is not event order, and the jumps are intrinsic
31 records sit at a backward date jump relative to their idx neighbors (28 overlapping date pairs;
delta profile 24/31 one-day, max five-day; scattered across idx 2..171, NOT concentrated in the
12-25 bulk-classification or 12-28 reclass batches). Adjudicated mechanism split:
- 10/31 re-report class: share a CVE or near-title with an earlier record; date carries the
  ORIGINAL publication date of the event (re-coverage convention).
- 21/31 first-late class: no earlier CVE/title match; the digest picked up an article published
  days earlier (search-lag coverage).
This matches the corpus-temporal T5 backfill/late-append signature: date = event/publication date
(event-centered semantics), idx = digest-run append order. Backward jumps are intrinsic to
event-centered dating under search-lag ingest — they are a property of the ingest pipeline, not
data errors, and they are not batch-class-concentrated.

### F-stats-impact (step-2): no published statistic invalidated
corpus-temporal computes recurrence/changepoint on date-SORTED values and models idx-vs-date
explicitly as T5 backfill structure; dup adjudications re-derive indices from the live file by
standing convention. The only consumers affected are positional references (stable-record-ids
Option A backfill), whose caveat is already documented in that thread.

### F-batch-episodic (step-1): heavy dates match known batch classes
12-17 (23 recs), 12-18 (20), 12-24 (15), 12-22 (14) — the heavy dates coincide with the
batch-episodic drift classes quantified on the sector/countries axes (drift-trajectory memo). The
date axis does not merely record batch arrival; it localizes it, making date the corpus's batch
fingerprint. This is the one place where date-axis structure carries positive information beyond
format validity.

## Falsification hooks (pinned at source)

- **H51-1** (standing): the date field stays zero-notation-drift — 100% ISO YYYY-MM-DD scalar on
  every append. FALSIFIES if any future digest batch introduces a non-ISO date, a relative date,
  a date range, or an empty date. Baseline: 175/175 + DATE_RE build gate.
- **H51-2** (standing): date semantics stay event-centered — idx-order and date-order remain
  decoupled (new appends continue to produce backward jumps or date overlaps). FALSIFIES if the
  corpus becomes strictly date-monotonic in idx order (dates would then be append-order dates, and
  the T5 backfill signature is dead); the re-report/first-late split of the 31 known jumps is the
  baseline population.

## Verdict for the schema-drift threads

The date axis joins category as a zero-drift field, completing the schema-axis census sweep
(sector, countries, actors, CVE/source topology, category, date — memos #44-#51). The two
zero-drift axes carry DIFFERENT enforcement mechanisms (closed vocab vs format pin + build gate),
which upgrades the memo#50 control-case claim from "closed choice sets survive" to "enforced
conventions survive, unenforced ones drift" — a class statement. For the pending A/B/C
schema decisions, the operational lesson is concrete: whichever vocabulary option is chosen, the
winning move is the date-axis pattern — pin the format at the prompt AND gate it at the build —
not vocabulary curation alone.

Build: see notebook line (rc). Memo series index addendum appended. Mirror synced.