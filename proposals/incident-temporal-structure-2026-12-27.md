# Memo #22 — Incident temporal structure: bursts are reporting-clock events, not incident waves

Project: incident-temporal-structure (menu-a). Shipped 2026-12-27 ~06:4x CET.
Corpus: site/data/incidents.jsonl, 142 recs, window 2026-12-08..2026-12-25 (18 d).

## Step-1 recap (06:16 CET, state/incident-temporal-structure.json)

VMR_daily = 6.03 (strongly overdispersed); 30.3% of the corpus on 12-17/18;
58.5% in the weekly bucket 12-15..21. Working hypothesis: the `date` field is
the report/publication date, so the timeline tracks the institutional reporting
clock (KEV-addition cadence, weekly letters), not event occurrence.

## Step-2 findings (this tick) — burst-driver classification

Method (reproducible): per record, source-domain classifier — KEV_CLOCK if a
cisa.gov source; CERT_SE_LETTER if cert.se; AGG_REPLAY if a known aggregator
domain (zerodayfeed, appqora, threatmap24, risknet, byteseu, ransomware.live,
thewarrecord, fmcybersecurity); NEWS if a known news domain; else OTHER.
Fuzzy-title dedup: SequenceMatcher ratio >= 0.72 on normalized titles,
keep-first over date-sorted records.

F1 — The four biggest burst days split into two driver classes:

- 12-17 (n=23) ADD-DAY. 5 KEV_CLOCK records all replay ONE "CISA adds three"
  page (PingAM / Barracuda ESG / Drupal — 3 CVEs, 5 rows); 7 AGG_REPLAY rows
  replaying the same day's wave; 1 cert.se letter row. Clock-driven.
- 12-18 (n=20) ADD-DAY + BATCH. "CISA adds 10" page (Mitel x8 CVEs + Acronis
  x2) -> 4 KEV rows; PLUS a Swedish municipal supplier-breach batch (8 rows in
  one day: Polisen/NVR x2, Oskarshamn, Nykvarn, Ale, Coop/PayEx, Caia,
  Holy Greens) via varied local press; NemesIIS-wave letter row.
- 12-22 (n=14) ADD-DAY. Tuesday "CISA adds two" (ServiceNow + Apple) -> 2
  rows (one dup of the other); 2 cert.se holiday-letter rows (near-dups);
  4 bleepingcomputer news rows. Clock-driven.
- 12-24 (n=15) REPLAY-DAY. 3 explicit "(recap)"/"(summary)" title markers;
  2 same-day dup pairs (BankID x2, PaperCut x2); follow-ups to events already
  in the corpus (BankID julafton DDoS, Spelpaus, NZ wave, PaperCut). No
  KEV-adds page that day (its 1 KEV row follows the 12-23 adds page).

F2 — The 12-22 vs 12-24 provenance question (step-1's explicit test):
they DO NOT share provenance. 12-22 = primary institutional pages (CISA
adds page, cert.se letter, bleepingcomputer). 12-24 = secondary replay of
already-recorded events. Shared pathology is duplicate recording of the same
event (12-22: KEV pair + letter pair; 12-24: BankID pair + PaperCut pair),
but the driver classes differ: add-day vs replay-day.

F3 — Duplicates do not explain the bursts. Fuzzy dedup drops 8/142 rows;
VMR moves 6.38 -> 6.18 (-3.1%). Bursts survive deduplication, so the
reporting-clock reading stands; the dup class is a data-hygiene issue, not
the burst cause. (Consistent with the 11-pair looser-threshold scan.)

F4 — KEV amplification factor, quantified: one KEV-adds page yields up to 5
corpus rows for 3 CVEs (12-17); one cert.se letter yields 2 near-dup rows
(12-22). The corpus counts REPORTS, not events — memo #12 (record on the
institution's clock) and memo #11 (digest = replay) now quantified.

F5 — The 12-18 Swedish municipal batch (8 supplier-breach rows in one day,
varied local-press sources) is a batch-PUBLICATION day, not 8 discoveries.
Consistent with memo #21 F1: supplier-mediated is the dominant Swedish
pathway (~40% at event level).

Top-day coverage: 4 of the 5 biggest burst days (12-15, 12-16, 12-17, 12-18,
12-22) carry a KEV-adds or cert.se letter page; the exception 12-24 is a
replay day. KEV-adds pages appear on 6 of 18 days (12-15..18, 12-22, 12-23);
a strict Tuesday cadence is NOT confirmable at this n (adds also Wed-Fri).

## Decision evidence

For corpus-growth forecasts and the H-ITS-1 recheck at >= 172 recs: expect
add-day spikes ~1.5-2x baseline on KEV-adds days and replay-day consolidation
spikes; do NOT read single-day counts as incident waves. Any per-day
"time series of security incidents" chart from this corpus is a chart of the
reporting clock unless deduped AND source-classified.

## Falsification hooks

- H22-1: if a future burst day (corpus >= 172 recs) classifies as NEITHER
  add-day (KEV/letter page present) NOR replay-day (recap markers / same-day
  dup pairs dominant), the reporting-clock thesis is falsified for that burst.
- H22-2: if a future snapshot shows dedup VMR > raw VMR (duplicates become
  burst-concentrated rather than spread), F3 is falsified.
- H22-3: if re-audit reverses the 12-22/12-24 split (12-24 showing primary
  institutional sources, or 12-22 replay-dominant), F2 is falsified.

## Caveats

n=142 over 18 days; driver classifier is source-domain heuristics + title
fuzzy-dup, not a full-text provenance audit; KEV-adds-day identification
relies on dates embedded in cisa.gov alert URLs (authoritative) — weekday
cadence claims are weak at this n.