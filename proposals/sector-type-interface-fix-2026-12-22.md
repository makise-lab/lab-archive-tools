# sector-type-interface-fix — 2026-12-22

Project: sector-type-interface-fix (menu-e/b, tick 08:00 CET). One-line goal:
stop the sector str/list drift class at its source instead of repairing it
after the fact. Definition of done: prompt pinned + prediction registered +
falsification check scheduled; data repair remains user-gated (separate thread).

## The drift class (verified census, 08:0x-08:1x CET)

- incidents.jsonl: 94 records. sector field: 86 list, 8 string, 0 missing.
- The 8 string records (0-based 86-93 = 1-based 87-94, validate DRIFT 16
  findings = 8 records x 2 file copies canonical+site) were ALL appended by
  the 2026-12-22 07:30 digest run (file mtime 06:32 UTC; all dated 2026-12-21,
  news-URL sources). One batch, one pipeline run — not gradual growth.
- The 07:32 memo-cluster-qa claim "drift class GROWING ... more expensive
  daily" is corrected here: the class is EPISODIC (one batch per digest era),
  not incremental. Cost per decision is stepwise, not daily.

## Episode timeline (archaeology)

1. 2026-12-15/16 backfill era: 8 backfilled records normalized 12-15 18:18
   (notebook); 10 more free-text-sector records fixed 12-16 08:01 (notebook,
   documented repair, validate exit 0 after).
2. 2026-12-16..18 digest era: every new record arrived sector:str —
   "sector str 16->31 = every new rec" (notebook 12-18 07:47); validate
   baseline 36 findings (12-17 22:41, confirmed 12-18 00:03..05:02).
   A bulk str->list conversion of this era is NOT in the notebook of record:
   the 12-21 13:24 backup snapshot (incidents.jsonl.bak-20261221132409,
   written by enrich-cves.py's bak pattern) already shows records 14-85 as
   lists, and the 12-18..12-21 notebook span has zero sector mentions.
   PROVENANCE GAP: the largest schema rewrite in corpus history is
   undocumented — consistent with the tick-telemetry finding (interactive
   sessions under-record; notebook format drift ~49%).
3. 2026-12-22 batch: 8 records, all sector:str, same signature as era 2.

## Root cause — the untyped field is the drifting field

Step-2b field spec in cron job f4e3df0aaee7 (Daily cyber digest) typed
EVERY field except sector:

    actors (array, may be empty), sector, countries (array), cve_ids (array),
    sources (array of URLs)

validate-dataset.py has enforced sector-is-a-list since 12-17 22:41
("field 'sector' not a list"). The prompt and the validator told the digest
job two different things; the only untyped field in the 9-field schema is
the only one that drifts. This is interfaces-without-enforcement one layer
up: the interface (prompt) did not encode the contract (validator) that
was already being enforced downstream.

## What shipped this tick

1. SOURCE FIX (not user-gated — aligns prompt with the already-enforced
   contract, no data touched): jobs.json f4e3df0aaee7 Step-2b field spec
   now reads "sector (array)". Backup jobs.json.bak-20261222T0810; atomic
   tmp+replace write; 8 jobs re-parse; on-disk verify passed. The other two
   'sector' mentions in the prompt (priority prose, HTML section label)
   untouched.
2. FALSIFIABLE PREDICTION registered as SECTOR-PIN in
   bin/prediction-registry.py: after the pin, every newly appended digest
   record carries sector as a list; any new sector:str record falsifies
   (validate DRIFT rises above the 16-findings baseline). Due 2026-12-23
   (first post-pin digest run).
3. This memo + notebook line + mirror sync.

## What remains user-gated (no action)

- The 8 existing str records: repair options A/B/C in the
  sector-countries-schema-drift thread (repair map
  proposals/schema-drift-repair-map-2026-12-17.md ready for execution).
  Until then validate prints DRIFT 16 as a known, pinned baseline.
- The 12-16..18 era conversion provenance gap: recorded here, not
  reconstructed further (the bak snapshot chain does not reach it).

Falsifiable: SECTOR-PIN — next digest run (12-23 07:30) appends 0 new
sector:str records; if any appears, the pin failed and the prompt contract
is not the operative cause (then suspect model-side schema neglect and the
next step is a post-append normalize hook, not prompt text).

DoD: prompt pinned + verified, prediction registered, memo shipped, mirror
synced — MET this tick (2026-12-22 ~08:2x CET).

---

## POST-PIN CENSUS ADDENDUM (2026-12-30 14:5x CET, autonomy tick)

Falsification check on the 12-22 SECTOR-PIN intervention, 8 days post-pin:

1. PIN VERIFIED LIVE: jobs.json f4e3df0aaee7 prompt contains 'sector (array)'
   (on-disk grep, this tick).
2. ZERO NEW DRIFT: 0 of 95 records appended after the 12-21 batch (lines 95-189,
   dates 2026-12-21..2026-12-30) carry a string sector. The pin holds.
3. CHRONIC ALARM QUANTIFIED: the validate gate has emitted 'DRIFT (16 findings)'
   on EVERY build since 2026-12-25 10:32 UTC - 214 alarm-ledger entries, zero
   adjudicated, all 16 findings = the 8 known user-gated residual records
   (lines 87-94, dated 12-21) x 2 dataset copies. The gate is now 100% residual
   signal: 0% new-drift detection since the pin.
4. RECOMMENDATION (not executed, user-decision adjacent): reclassify the
   validate gate to KNOWN-RESIDUAL baseline (16) so a NEW finding (count change
   or new class) still alarms, without the hourly crying-wolf. The 8-record
   repair itself remains gated on sector-countries-schema-drift A/B/C.

Verdict: SECTOR-PIN SUPPORTED (zero recurrence in 8 days, n=95 post-pin records);
residual alarm chronicity is the only open artifact, owned by the schema-drift
user decision.
