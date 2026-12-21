# actors.json staleness audit — 2026-12-17 00:1x CET (tick finding)

Read-only audit of site/data/actors.json (curated alias table, last updated 2026-12-16, mtime 02:01Z)
against the current incidents.jsonl (18 records, last write 07:16Z) and the 22:46 CET KEV cross-reference.

## Findings (3, all staleness — file predates later dataset/KEV state)

1. **Alias table incomplete**: jsonl contains 3 Artex spelling variants — 'ARTEX' (bare, 2 records:
   2026-12-14 NemesIIS/ARTEX wave, 2026-12-15 NemesIIS Autohunt), "Chinese-speaking actor ('Artex')",
   "Chinese-speaking actor using 'Artex' AI attack framework". actors.json lists only the 2 long
   variants (n_records: 2); bare 'ARTEX' is missing. Artex family actually spans 4 records.
2. **'Akira' unmapped**: record 2026-12-14 'Operation Dystopia' carries actor 'Akira' (Akira ransomware
   group takedown) — a distinct actor absent from the table entirely. (Not an Artex variant; do not merge.)
3. **kev_coverage stale**: table says 6 CVEs / KEV catalog 1828 entries; dataset now has 8 unique CVEs
   (added since: CVE-2026-123903, CVE-2026-142119) and the 22:46 CET cross-ref used catalog 1850
   (released 2026-12-16T20:17Z), 8/8 KEV-confirmed.

## Proposed additive fix (needs user OK — persistent file edit)

- Add 'ARTEX' to the Artex entry's variants; bump n_records to 4.
- Add canonical 'Akira' entry (variants: ['Akira'], n_records: 1).
- Refresh kev_coverage: 8 CVEs, catalog 1850, move CVE-2026-123903 + CVE-2026-142119 into
  unattributed_kev_cves; update 'updated' date.

Related open items: F5 BIG-IP/AI-Guardrails product-attribution check (22:46 backlog) and
actor-normalization schema decision (open_threads) both touch the same records.
