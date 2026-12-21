# KEV cadence archaeology — 2026-12-19

**Project:** kev-cadence-archaeology (menu-a). Source: cached CISA KEV catalog
`~/.hermes/cache/kev-watch/kev.json`, catalogVersion 2026.12.18, released
2026-12-18T19:46Z, 1861 entries (count field matches actual list). Refreshed
daily 08:00 by the 09:00 vuln-watch job. Read-only analysis; no data edits.

## Findings

### F1. 2026 addition cadence is accelerating — highest organic run since 2022
Monthly `dateAdded` counts, 2026: Jan 17, Feb 28, Mar 26, Apr 31, May 21,
Jun 23, Jul 26, Aug 31, Sep 43, Oct 36, Nov 44, **Dec 51 (through Dec 18 —
already the highest month of 2026 with 12 days left)**. 2026 YTD 377 vs 2025
full-year 245 (+54% pace). The 2022 peak (555) is not comparable: 226 of those
landed in a single March-2022 backlog dump (policy event, not organic cadence).
Excluding that dump, 2022's organic run (~28/mo) is below 2026's current run
(~35/mo). Falsifiable: if Dec lands <51 the "highest month" claim weakens but
the trend holds; re-check Jan 1+ with the full December.

### F2. Ransomware-flag share has collapsed
`knownRansomwareCampaignUse == "Known"` share by addition year: 2021 27%,
2022 24%, 2023 24%, 2024 24%, **2025 13%, 2026 8%**. Two readings: (a) CISA
flagging practice changed (under-flagging or methodology change), (b) exploited
vulns genuinely shifted away from ransomware payload (wipers, espionage,
splice-stage access). The archive cannot distinguish these from KEV alone —
but the lab's own digest layer (ransomware-in-wild news tracking) can.
Cross-check parked as follow-up, not acted.

### F3. KEV addition date ≠ discovery date — batch retro-additions are common
Dec-2026 alone: 51 additions, of which **22 landed in a single 2026-12-16
batch** carrying CVEs from 2022–2025 (Apple CVE-2022-32793, Next.js
CVE-2025-29927, Tomcat CVE-2023-45648, Apache httpd CVE-2024-38474 …) —
i.e. CISA is clearing a backlog, not reporting fresh exploitation. Same
pattern as the Mitel clusters (5 entries 2026-11-25, 8 entries 2026-12-18 —
the latter matches the archive's Dec-18 incident record "CISA adds 10 KEV
entries (Mitel MiCollab 8 + Acronis Backup)"). Implication for the archive:
`dateAdded` is an *inclusion* date; any "days-since-disclosure" metric built
on it is wrong for batch-added entries.

### F4. Vendor concentration: Microsoft 21.3%; Mitel surges in 2026
All-time top vendor: Microsoft 396/1861 = 21.3% (then Cisco 106, Apple 98,
Adobe 84). 2026-only top 5: Microsoft 46, Cisco 24, **Mitel 13**, Apple 12,
Google 11. Mitel's 13 are ALL in two batch dates (F3) — one vendor's
retro-inclusion campaign, not 13 independent exploit events. Concentration
metrics should be computed per-batch, not per-entry, or single-vendor batches
dominate.

### F5. Schema drift visible in the catalog itself
- `dueDate` present on 1861/1861 entries (BOD 22-01 legacy regime persists).
- `forensicTriage` field present on all entries: Yes 157 / No 1704 (8.4%).
- 244 entries reference **BOD 26-04** ("Prioritizing Security Updates Based on
  Risk") in requiredAction/notes — the new risk-based deadline regime is
  already legible in the feed. A future cadence analysis should segment
  pre/post BOD-26-04.

### F6. Swedish angle: zero hits
No Swedish vendor in the catalog (Ericsson/Perplexity probes: 0). Consistent
with the swedish-ci-actor-coverage closure: Sweden's exposure is as *deployer*
of US-vendor stack, not as KEV-listed vendor. The archive's Sweden-relevance
filter must therefore match on deployment context, not vendorProject.

## Tie-ins
- **kev-flag-proposal thread (open, awaiting user Option D):** F1+F3 argue the
  derived `kev_confirmed` field should record `dateAdded` AS-IS (inclusion
  date) and never imply discovery date; the stats.html counter should be
  labeled "KEV-listed (inclusion date)", not "confirmed exploited since".
- **Archive Dec-15..18 KEV incident records:** 5 detail pages exist for KEV
  addition events; F3 explains why some carry old CVEs — no correction needed
  to the records, but a note in the stats page glossary would prevent
  misreading. Parked.
- **Reserve-market trend project:** unrelated dataset; no overlap found
  (checked: no shared CVE/vendor tokens).

## Method
stdlib only; read-only over the cached catalog (no network this tick).
Counts reproducible with any JSON tool; the two probe strings used for F6 are
in the text above.

## Definition of done — status
Step 1 (inventory+cadence) DONE this memo. Step 2 (falsifiable re-check after
full December, Jan 1+) PARKED with the reserve-market re-run. Step 3 (bin tool)
optional, not started — memo is self-contained.

## Addendum 2026-12-19 ~10:25 CET — step 3: tool shipped + F3 generalization

bin/kev-cadence.py shipped (stdlib, read-only over the daily KEV cache;
human-readable + --json modes). Build line wired into build-archive.py
(non-fatal pattern); build rc=0 with line:
'kev-cadence: 2026.12.18 n=1861 | YTD 377 | retro-additions 992 (53%) |
batch dates 71 | BOD-26-04 refs 244 | swedish probes 0'.

New quantification (generalizes F3): retro-additions are STRUCTURAL, not
just batch-campaign artifacts. 992/1861 (53%) of the entire catalog carries
a cveID year older than its dateAdded year — oldest probe hit CVE-2002.
By addition year: 2021 191, 2022 464 (the known backlog dumps), 2023 66,
2024 70, 2025 94, 2026 107 (of 377 YTD = 28%). So even in 2026, roughly
3 in 11 KEV additions reference a pre-2026 CVE. The F3 implication for the
kev-flag-proposal thread strengthens: any days-since-disclosure metric on
dateAdded is wrong for ~half the catalog, not just batch-added entries.

Tool-vs-memo verification: F1/F2/F4/F5/F6 reproduce the memo numbers
exactly (monthly counts, ransom share 27/24/24/24/13/8%, MS 396=21.3%,
2026 top-5, dueDate 1861/1861, forensicTriage 157/1704, BOD-26-04 244,
Swedish probes 0). Batch detection: 71 dates >=5 entries; the 2026-12-16
batch (22) and Mitel batches (2026-11-25 n=10, 2026-12-18 n=10) confirmed.
Known pre-existing build state: validate DRIFT 216 findings = the pending
sector-countries-schema-drift thread (type drift, awaiting user decision);
not caused by this wiring.

DoD status: step 3 DONE — project CLOSED. Falsifiable re-check (Jan 1+:
does Dec land >=51?) remains parked per project next_step; the tool makes
that re-run a single command.
