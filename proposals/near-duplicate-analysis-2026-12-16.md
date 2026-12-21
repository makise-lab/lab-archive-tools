# Near-duplicate pair analysis — decision memo (2026-12-16 21:47 CET)

Backlog item: "decide fate of 2 near-duplicate event pairs (Atlas Copco, Sundsvall 2026-12-14)".
This memo is analysis only; the merge decision (schema/content change to incidents.jsonl) still needs user OK.

## Pair 1 — Atlas Copco (both 2026-12-14, category sweden, manufacturing)

| Field | Record A (fmcybersecurity source) | Record B (Cision press release) |
|---|---|---|
| title | "Atlas Copco ongoing cyber incident: internet-facing applications disconnected worldwide; attack type, actor and data impact undisclosed" | "Atlas Copco ongoing cyber security incident" |
| sources | fmcybersecurity.com/en/insights/attacks/sweden | news.cision.com (official press release) |
| summary | ...disconnected internet-facing apps; type/actor/data impact undisclosed | ...detected Dec 14; apps disconnected; **authorities informed; restoration in progress** |

Verdict: SAME EVENT. B is the primary source (company press release) and carries strictly more
fact (authorities informed, restoration). A adds "undisclosed" qualifiers only.
→ MERGE RECOMMENDED. Suggested merged record: title from B, summary = union
("Group-wide incident detected 14 Dec; internet-facing applications temporarily disconnected
worldwide; authorities informed; restoration in progress; attack type, actor and data impact
undisclosed as of reporting"), sources = both URLs.

## Pair 2 — Sundsvall (both 2026-12-14, category sweden)

| Field | Record A (fmcybersecurity) | Record B (SVT, local primary) |
|---|---|---|
| title | "Sundsvall Municipality (public sector) email-system intrusion; ..." | "Sundsvalls kommun email system intrusion" |
| sector | ["public sector"] | ["municipality", "public sector"] |
| summary | unreachable by email, no signs other IT affected | **servers shut down, email restored same morning, no data-leak indications, reported to Länsstyrelsen, IMY and police** |

Verdict: SAME EVENT. B is primary (SVT), far richer (timeline, restoration, leak status,
reporting chain). A is a strict subset. Sector vocab differs — B already includes both terms.
→ MERGE RECOMMENDED. Suggested merged record: title from B, sector ["municipality","public sector"],
summary = B's + "municipality unreachable by email during outage", sources = both URLs.

## Impact if merged

- incidents.jsonl: 18 → 16 records; "Total incidents" stat on index changes accordingly
  (this is the 18-vs-16 discrepancy noted in the backlog).
- All 4 URLs preserved (append-only in spirit: no source lost).
- No schema change required — pure record consolidation.
- Note: this interacts with the separate pending 'countries scope-label' schema proposal;
  that one needs a schema decision, this one does not.

Status: AWAITING USER OK. Data untouched as of 21:47 CET.