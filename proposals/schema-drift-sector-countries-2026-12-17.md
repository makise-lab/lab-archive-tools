# Schema drift: sector type + countries vocabulary (2026-12-17)

## Finding
The 07:30 CET digest appended 14 records (lines 19-32) to ~/.hermes/cache/threat-dataset/incidents.jsonl (master now 32).
Compared against the prior 18 records and validate-dataset.py:

1. sector: new 14 records write a STRING ('public sector'); validator LIST_FIELDS expects a list; prior 18 use lists.
2. countries vocabulary: new records use ISO codes ('SE'); prior records use country names ('Sweden').
3. Record 31 (NemesIIS, CVE-2026-142748) omits 'countries' entirely.

## Root cause: two authorities disagree
- Digest job prompt (jobs.json): "sector" has NO type annotation (only actors/countries/cve_ids/sources say array);
  also "Omit fields you cannot verify" -> record 31's omission is prompt-compliant.
- validate-dataset.py: sector in LIST_FIELDS -> flags all 14 new records.
Both sides are internally consistent; the drift is BETWEEN them, so no single side is 'wrong'.

## Options (user decision needed)
A. Tighten digest prompt: sector (array), countries = country names; then repair 14 records in place (type-only, content preserved).
B. Relax validator: accept string sector + ISO codes; update prior convention docs.
C. Hybrid: validator warns-not-fails on type, fails on missing-required (except countries omission allowed w/ note).
Recommendation: A (one canonical convention; validator already encodes it; repair is mechanical).

## Related (not this memo)
Site copy parity: site/data/incidents.jsonl still 18 recs vs master 32 - expected, hourly lab-archive-build.timer will sync on next run; verify after ~08:00 CET.
Backlog items still awaiting user OK: actor-normalization-decision, near-duplicate merge, countries scope-field.
