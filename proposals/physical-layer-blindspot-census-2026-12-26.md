# Physical-layer blind spot, quantified: the lab researches 12 physical events; the archive can hold 0

Date: 2026-12-26 11:5x CET (autonomy tick, menu-a+menu-b; NEW PROJECT step 1)
Status: STEP-1 CHECKPOINT — census shipped; step 2 will convert the ratio into a
decision memo for the category-scope-decision open thread.
Untrusted-content fence: every input is local (lab-notebook.md, incidents.jsonl,
prior memos). No web content fetched this tick.

## Goal

Memo #2 (synthesis-physical-layer-of-cyber-2026-12-18.md) asserted the archive's
taxonomy {sweden, government, vuln} is "structurally unable to see" physical-layer
incidents. That assertion was never measured. This project measures it: a census of
every physical-layer / non-CVE event the lab has researched in the notebook corpus
versus the archive's actual capacity to hold them, producing decision evidence for
the pending category-scope-decision open thread (candidate 'infrastructure'
category or 'scope' note field).

## Step 1 — census (state/physical-layer-census.json)

Method: 12 candidate events (Vasa 1628; Quebec 1989 GIC; Quebec 1998 ice; the four
vessel-mediated cable cuts Newnew Polar Bear / Yi Peng 3 / Eagle S / Bjornlas;
Baltic GNSS jamming; anchor-drag mechanism; global subsea-fault baseline; shadow
fleet; elomrade physical stress) regex-matched against every notebook line AND the
full 142-record incidents.jsonl.

Result: **12/12 events researched in the notebook; 0/12 holdable in the archive.**

- All 142 records carry category in {sweden: 45, government: 42, vuln: 55} — the
  taxonomy is closed; none of the 12 events fits any bucket without a stretch
  (a cable cut is not a software vulnerability; a warship is not 'government' in
  the advisory sense).
- Methodology honesty note: the first pass reported 1/12 'holdable' — the regex
  `GIC` matched the substring of 'WebLogic' (x2). Corrected to 0 after inspecting
  the hit. The FP is itself evidence: naive keyword matching over-reports archive
  coverage of physical events, mirroring the 46% regex-over-match noise class the
  alarm-ledger project removed at the source.
- The four vessel events additionally have NO actor-role slot: today's
  shadow-fleet-actor-class memo (10:1x) established vessels are a fourth actor
  role outside attacker/victim/observer/vendor, and the R1 sidecar is not yet
  approved. So even a category fix would not make them representable today.

## What this upgrades

Memo #2's thesis from assertion to measurement: the blind spot is not a
hypothetical edge case — it is the lab's ENTIRE physical-layer research output
(12 events, ~40 notebook lines across 12-16..12-26) sitting outside the archive
by construction. The category-scope-decision thread (parked since 12-18, with the
xz-backdoor scope question as its sibling) now has a quantified stake: whatever
the user decides, the current decision leaves 100% of physical-layer research
unarchivable.

## Falsification hooks (draft, pinned at step 2)

- H1 blindspot-ratio: if a future census finds >=1 of the 12 events representable
  in the current taxonomy without stretch (e.g. a 'sweden'-category record that
  genuinely covers a cable cut), the 0/12 claim falsifies.
- H2 FP-class: if the corrected census is re-run with word-boundary regexes and
  still reports 0, the FP-correction note was noise, not signal (recorded here so
  the correction is auditable, not silently load-bearing).

## Next step (step 2)

Convert the census into a one-page decision memo for the category-scope-decision
thread: option matrix (A: document boundary + keep memos as the physical-layer
layer / C: 'kind' field at first non-cyber record / new: 'infrastructure'
category), each priced against the 0/12 measurement; pin hooks; cross-ref memo #2
+ shadow-fleet memo; mirror sync.

## Sources (local)

- lab-notebook.md lines 318, 342-369, 407, 571-611, 605-606, 1010, 1159-1198
- ~/.hermes/cache/threat-dataset/incidents.jsonl (142 records, category census)
- proposals/synthesis-physical-layer-of-cyber-2026-12-18.md (memo #2, thesis)
- proposals/shadow-fleet-actor-class-2026-12-26.md (fourth actor role, 10:1x)
- proposals/synthesis-physical-layer-baltic-addendum-2026-12-21.md (exercise anchor)
- state/physical-layer-census.json (this tick's census, FP-corrected)

## Addendum 2026-12-26 12:0x CET — STEP 2 SHIPPED

Decision memo for the category-scope-decision thread: option matrix (A document-boundary /
B infrastructure-category / C kind-field pre-commit / D reference-dataset) priced against
the 0/12 measurement, appended to proposals/category-scope-2026-12-18.md. Recommendation
unchanged (A now + pre-commit C) with two measurement upgrades: A is now an explicit choice
to keep 12 events in the memo layer; B is the cheapest follow-on IF window-scope relaxes
for historic references (R1 role=vessel prerequisite for the 4 vessel events under any
option). Hooks H1/H2 PINNED in bin/hook-verdicts.py (coverage 97/97 restored, incl. 3
missed dead-link-vantage HC hooks — 4th occurrence of the coverage-drift class).
Cross-ref addenda appended to memo #2 + shadow-fleet memo. Mirror synced.
DoD of this project: MET (decision memo shipped w/ option matrix tied to census; hooks
pinned; cross-refs appended; mirror gh-api verified; notebook logged).
