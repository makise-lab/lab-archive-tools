# Supplier-breach clustering in the Dec-2026 incident corpus

Date: 2026-12-22 ~12:1x CET | Project: supplier-breach-clustering (menu-a) | Status: step-1+2 memo
Corpus: ~/.hermes/cache/threat-dataset/incidents.jsonl, 94 records, window 2026-12-15..21 (live at memo time).

## Finding 1 — the supplier class is real and concentrated

Keyword census (supplier/third-party/vendor/partner/contractor across title+summary):
**12/94 records (12.8%)** mention supplier/third-party mediation. Classification:

| idx | date | cat | event | supplier |
|-----|------------|-----------|----------------------------------------------|------------------|
| 18 | 12-17 | sweden | IMY notification surge (meta-record) | via suppliers (general) |
| 29 | 12-15 | vuln | Trend Micro Partner Portal | NemesIIS (JP vendor) |
| 35 | 12-16 | sweden | Payex/Coop Matkonto ~200k | Payex subcontractor |
| 43 | 12-17 | government | Gloucester CC lottery 3,086 | Gatherwell (GB) |
| 49 | 12-18 | sweden | Polisen viltolycka.se | NVR eftersöksjägare supplier |
| 50 | 12-18 | sweden | Oskarshamn newsletter | unnamed supplier |
| 52 | 12-18 | sweden | Ale kommun school-taxi ~180 | Cabonline |
| 53 | 12-18 | sweden | Coop Matkonto ~200k | PayEx |
| 55 | 12-18 | sweden | Holy Greens ordering/POS | unnamed supplier |
| 68 | 12-18 | sweden | Polisen jaktregister | (same event as 49) |
| 69 | 12-20 | sweden | IKEA review data | Yotpo |
| 80 | 12-17 | vuln | Barracuda ESG zero-day | incidental 'third' match |

True supplier-mediated incidents: **10** (18 is a meta-record about the surge; 80 is incidental).
Geography: **9/10 Swedish** — the class in this corpus is overwhelmingly a Swedish
public-sector-and-municipality phenomenon, concentrated 12-17..12-18 (7 of 10).

## Finding 2 — blast-radius fan-out: one supplier event, N victim records

The record count overcounts *events* in this class. Two underlying events spawn two
records each, days apart:

- **PayEx**: idx 35 (12-16, "Payex intrusion") + idx 53 (12-18, "Coop ... via PayEx") —
  same ~200,000 Matkonto customers, re-reported when Coop formally notified. Already a
  recorded advisory pair {35,53} in the dedup ledger.
- **Polisen jaktregister**: idx 49 + idx 68 (12-18) — same supplier compromise, two
  title framings. Recorded pair {49,68}, jaccard 0.71.

Pattern: the *victim entity* files the notification (Coop, Polisen), not the supplier —
so each notified entity produces its own record about the same underlying compromise.
This is the generative mechanism behind the RE-COVERAGE duplication class found on
12-22 (dup-pair-merge addendum): supplier fan-out is not noise, it is how Swedish
breach notification actually works (each data controller notifies IMY separately).

## Finding 3 — the class feeds three open threads

1. **dup-pair-merge-decision**: 2 of the 10 advisory pairs ({35,53}, {49,68}) are
   supplier records — the supplier class is 13% of records but 20% of advisory pairs.
   Any merge execution should treat supplier re-reports as *expected* fan-out, not sloppiness.
2. **actor-normalization-decision**: 6/9 Swedish supplier records have `actors: []`
   (idx 18, 49, 50, 55, 68 + 35) while the supplier name sits in the title/summary
   (PayEx, Cabonline, NVR). Suppliers are actors that never reach the actors field —
   another instance of the institution-as-actor drift class (vocab-drift memo 12-18).
3. **category-scope-decision / IMY surge**: rec 18 itself (IMY ~16 notifications/day
   vs 0.9/day in January) attributes the surge partly to suppliers — the supplier
   class is the leading edge of the December notification wave, not an isolated set.

## Recommendation (no data change; all downstream stays user-gated)

- Treat "supplier-mediated" as a candidate annotation dimension for the corpus
  (would ride whatever schema decision the user makes for actors/sector; no new field
  proposed unilaterally).
- When dup-pair merges are executed, the two supplier pairs should be merged with
  keep=richer-record (53 over 35: has actor + balance-safety detail; 68 over 49: has
  resolution detail) and the fan-out noted in the merge rationale.
- The fan-out mechanism argues AGAINST naive transitive merging of supplier records:
  two records about one event from two notifying controllers are duplicates at event
  level but distinct at notification level — cluster review (already required by the
  dedup memo) is the right gate.

## Falsifiable prediction

If supplier fan-out is the RE-COVERAGE mechanism, then in the next digest batch,
any new duplicate pair involving a Swedish record should also show a supplier or
"via leverantör/system supplier" token in at least one member; a new duplicate pair
with NO supplier token and NO shared-date re-report pattern would falsify the
"supplier fan-out drives RE-COVERAGE" claim. Check at the 12-23 07:30 digest.

Method: stdlib keyword census + manual classification of all 12 hits (summaries read
in full); indices 0-based over the live 94-record file. No files modified.