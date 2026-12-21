
## Appendix: per-record repair map for Option A (2026-12-17 08:48 CET, tick)

Type-only repair (content preserved), records 19-32 of ~/.hermes/cache/threat-dataset/incidents.jsonl:

| rec | sector now (string) -> repair | countries now -> repair |
|-----|-------------------------------|-------------------------|
| 19 | 'cross-sector (public + private)' -> ['cross-sector (public + private)'] | ['SE'] -> ['Sweden'] |
| 20 | 'transport / construction (claimed)' -> ['transport / construction (claimed)'] | ['SE'] -> ['Sweden'] |
| 21 | 'public sector' -> ['public sector'] | ['SE'] -> ['Sweden'] |
| 22 | 'government' -> ['government'] | ['US'] -> ['United States'] |
| 23 | 'government' -> ['government'] | ['US'] -> ['United States'] |
| 24 | 'government / policy' -> ['government / policy'] | ['US'] -> ['United States'] |
| 25 | 'network / edge (cross-sector)' -> ['network / edge (cross-sector)'] | ['US', 'CA'] -> ['United States', 'Canada'] |
| 26 | 'cross-sector' -> ['cross-sector'] | ['US'] -> ['United States'] |
| 27 | 'virtualization' -> ['virtualization'] | ['US'] -> ['United States'] |
| 28 | 'collaboration / document software' -> ['collaboration / document software'] | ['US'] -> ['United States'] |
| 29 | 'virtualization' -> ['virtualization'] | ['US'] -> ['United States'] |
| 30 | 'cybersecurity vendor' -> ['cybersecurity vendor'] | ['JP'] -> ['Japan'] |
| 31 | 'cross-sector' -> ['cross-sector'] | MISSING -> leave (prompt-compliant omission; user call whether to backfill) |
| 32 | 'database' -> ['database'] | ['US'] -> ['United States'] |

Notes:
- Wrap-in-list is strictly type-only; splitting compound labels (e.g. rec 20 'transport / construction (claimed)', rec 24 'government / policy') into multiple list entries is a CONTENT decision that belongs to sector-vocabulary-decision, not to this repair.
- ISO->name map used: SE=Sweden, US=United States, CA=Canada, JP=Japan (all 4 codes seen; no unknown codes).
- Rec 31 (NemesIIS) countries: prior records 16-18 also have empty/absent countries, so omission is not unprecedented; recommend leaving as-is under Option A unless user wants backfill.
- After repair, validate-dataset.py should pass 32/32; site copy re-syncs via hourly timer.
