# Memo #46 — kev-corpus-latency: corpus-side time-relationship to CISA KEV (FINAL)

Date: 2026-12-29. Project: kev-corpus-latency (menu-a). Status: **FINAL**.
Step-1 inventory + join, step-2 class-exclusion test, step-2b fresh-snapshot
re-run all executed; hooks H46-1R/H46-2 pinned at source (hook-verdicts.py);
series-index addendum appended; mirror synced. Project CLOSED, DoD MET.

## 1. Goal

Measure the CORPUS-side time-relationship to CISA KEV membership: how often
corpus records about KEV-member CVEs are temporally anchored to catalog
events, how large the news-side reporting lag is, and whether the corpus
temporal axis is catalog-anchored by construction. Complements the
catalog-side cadence memo (kev-cadence-archaeology-2026-12-19, F1-F6) and
bin/cve-kev-crossref.py; neither had measured the corpus<->KEV interval.
DoD: findings F1-F8 + H46-1/H46-2 verdicts + pinned hooks + series-index
addendum + mirror sync. MET 2026-12-29 ~09:2x CET.

## 2. Method

New stdlib read-only tool bin/kev-corpus-latency.py: joins incidents.jsonl
(n=175, 75 distinct CVEs) against a KEV snapshot; per-CVE earliest corpus
record date vs KEV dateAdded; lag = dateAdded - earliest-record-date
(negative = KEV first / corpus downstream, positive = corpus first).
Three snapshots of the test were run: step-1 (12-28 08:00 KEV snapshot),
step-2 (same snapshot, KEV-report class excluded), step-2b (fresh post-09:00
snapshot, dateReleased 2026-12-28T18:50Z, 1870 entries). The class-exclusion
classifier was refined between step-1 and step-2 (crude title regex 14
records -> addition-verb/deadline frame 19 records).

## 3. Findings (FINAL, F1-F8)

- **F1 MEMBERSHIP.** 58/75 (77.3%) distinct corpus CVEs are in KEV on the
  fresh snapshot (55/75 = 73% on the stale 12-28 snapshot; the +3 delta is
  exactly rec-171's claimed 12-28 adds, see F5). The 17 absent CVEs are
  mostly fresh (<=4d from snapshot) or vendor-batch blocks not yet cataloged
  (PaperCut 160616-621: 7 CVEs in one record idx172; Halo2Shell pair idx173).
- **F2 CATALOG ANCHOR BY CONSTRUCTION.** 44/58 matched CVEs have corpus
  record-date == KEV dateAdded (75.9% same-day); 41/42 of the step-1
  same-day set live in records whose news hook IS the KEV addition. The
  corpus carries a dedicated KEV-reporting record class whose temporal
  anchor is catalog dateAdded by construction — same-day clustering in that
  class is NOT independent confirmation of anything.
- **F3 NEWS-SIDE LAG TAIL.** 9 negative lags at step-1 (7 recent, corpus
  reporting KEV-member CVEs 1-17d AFTER KEV addition; 2 retro 2023 CVEs
  consistent with the kev-cadence memo F3 retro class). After class
  exclusion the negative set grows to 16 — a COMPOSITION effect (removing
  the earliest anchor record shifts first-seen later for co-mentioned
  CVEs). Lag statistics are first-appearance-sensitive; both readings
  reported.
- **F4 FAN-OUT.** Daily corpus-vs-KEV pearson r=0.205 (weak). The 12-16
  KEV mega-batch (22 adds) maps to ONE corpus record carrying 21 CVEs:
  one-to-many record:catalog fan-out. Corpus daily counts are NOT driven
  by KEV daily counts.
- **F5 REC-171 CAVEAT RESOLVED (step-2b).** The fresh KEV snapshot differs
  from the 12-28 snapshot by exactly +3 CVEs (CVE-2026-139968,
  CVE-2026-152654, CVE-2026-155261, all dateAdded 12-28) — precisely the
  adds claimed by rec-171 that were absent from the stale snapshot. The
  step-1 caveat is closed; membership 55->58, same-day 42->44.
- **F6 CLASS-EXCLUSION RESULT IS SNAPSHOT-INVARIANT (step-2b).** EXCL
  same-day share 39.4% (13/33) IDENTICAL on both snapshots; ALL same-day
  75.9% (44/58). The step-2 large-drop-not-collapse result reproduces
  exactly. All 6 residual same-day records are KEV-driven news frames
  (federal deadline / zero-day / actively-exploited on KEV-added CVEs):
  the catalog anchor follows the EVENT, not the record-title class.
- **F7 CATALOG CAN LAG NEWS (new, step-2b).** CVE-2026-139968: corpus
  deadline record idx152 (12-26, 'CatDV/Movable Type CISA KEV federal
  deadline 26 Dec') PRECEDES formal KEV addition (12-28) by 2d — the
  corpus was upstream of the catalog in a deadline-driven case. Positive
  lags 4->5. Consistent with event-level anchoring: the news event precedes
  the catalog event.
- **F8 H46-2 UNAFFECTED BY STRUCTURE.** The negative-lag tails (news-side
  -1..-17d, 7 recs; retro 2023 CVEs -1272/-1059d, 2 recs) persist through
  class exclusion AND the fresh snapshot.

## 4. Hypothesis verdicts

- **H46-1 (as drafted): PARTIALLY FALSIFIED.** Predicted the same-day
  share would COLLAPSE after excluding the KEV-report class. Observed
  76.4% -> 39.4%: a large drop, not a collapse. 'Collapse' overclaimed.
- **H46-1R (refined, pinned): STANDS, snapshot-invariant.** The corpus
  temporal anchor for KEV-linked records is the EVENT (KEV addition,
  deadline, zero-day on an added CVE), not the title class. Reproduced
  identically on two snapshots (F6).
- **H46-2: SURVIVES, underpowered.** News-side reporting lag exists
  (-1..-17d) but n is small (7 recent recs); needs wider window or corpus
  growth (see pinned hook).

## 5. Decision-thread relevance

Feeds the digest runbook lineage: (a) F5 closes the rec-171 freshness
caveat used in R1/R2 adjudication — no corpus edit needed, the dup-pair
{161,172} PaperCut merge queue is unaffected; (b) F4's one-to-many fan-out
means any 'new KEV CVEs today' digest heuristic must operate at CVE level,
not record level; (c) F2+F7 together justify treating KEV-report records
as EVENT-anchored (not title-anchored) when judging corpus temporal
freshness. No corpus edit proposed; classification lives in state/.

## 6. Falsification hooks (pinned at source 2026-12-29 ~09:2x CET — hook-verdicts.py)

- **H46-1R** (refined from H46-1 at step-2): the KEV event-level anchor
  persists — on any re-run at a fresh KEV snapshot, the EXCL same-day
  share (KEV-report-title class excluded) stays >=30%. FALSIFIES if a
  fresh-snapshot re-run shows EXCL same-day <20% (the anchor was
  title-class-dependent after all). Baseline: 39.4% (13/33), identical on
  the 12-28 and post-09:00 snapshots (snapshot-invariant).
- **H46-2** (as drafted): corpus news-side reporting lag on KEV-member
  CVEs persists under corpus growth — baseline 7 recent negative lags
  (-1..-17d) + 2 retro 2023 CVEs at n=175. Testable at the next digest
  batch: a re-run with ZERO negative lags FALSIFIES the lag claim (the
  tail was a composition artifact); a re-run that keeps or grows the tail
  supports it; no change DEFERS (underpowered baseline).

## 7. Instrument note

bin/kev-corpus-latency.py is stdlib, read-only, exit-code 2 on findings
(membership gaps or nonzero lags) so it can gate a future cron if wanted.
The KEV snapshot path (~/.hermes/cache/scratch/kev.json) is the 09:00 KEV
watch job's output — the tool deliberately reads whatever the latest job
wrote; snapshot date is printed in output so staleness is visible.