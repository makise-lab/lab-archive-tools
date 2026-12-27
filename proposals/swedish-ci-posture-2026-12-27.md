# Memo #21 — Swedish CI posture: the corpus is a third Swedish (swedish-ci-posture)

Date: 2026-12-27 06:0x CET | status: COMPLETE (step-3)
Project: swedish-ci-posture (seeded 05:46 CET same tick-series, menu-c)
Data: state/swedish-ci-posture.json — 47 SE-linked rows of 142 (33.1%), step-1 heuristics + step-2 hand adjudication.

## Question

Nobody has mapped the structure of the lab's own incident corpus from the Swedish
perspective. 47/142 records (33.1%) are SE-linked. What is the shape of Swedish
exposure — who is hit, by what mechanism, through whom?

## Method

Step 1: heuristic SE-linkage + role/mechanism tagging (title/sector keywords).
Step 2: hand adjudication of all 47 rows — 6 reclassifications, 12 duplicate
clusters identified, distinct-event estimate ~31.

## Findings

F1 — SUPPLIER-MEDIATED IS THE HEADLINE, AND IT IS UNDERSTATED AT ROW LEVEL.
After adjudication, 12-13 of ~31 distinct events reached Swedish organizations
through a supplier/subcontractor rather than a direct hit on the SE entity:
Payex→Coop, Yotpo→IKEA (x3 rows), Norce→Teknikmagasinet, Cabonline→Ale kommun,
Polisen's NVR-supplier, Oskarshamn, Apohem, Holy Greens, Caia, Affärsverken
(subcontractor — reclassified from DIRECT in step 2), Säter, Sala-Heby Energi.
Event-level share ~40% vs 36% row-level heuristic share: duplicates deflate the
raw count, not the share. The Swedish public sector's dominant exposure pathway
in this corpus is its vendor chain, not its own perimeter.

F2 — THE FOREIGN-ACTOR CLASS COLLAPSES TO ONE STORY. The heuristic
FOREIGN-ACTOR-ON-SE count (3 rows: Akira/Operation Dystopia x3) is a single
international takedown event in which Sweden's role is COMPLAINANT (~200
companies/municipalities in a national preliminary investigation), not target.
Reclassified ENFORCEMENT-EVENT(se_complainant). Lesson: actor-classification
must ask "who acted ON the SE entity in THIS record", not "is a foreign entity
mentioned".

F3 — REGULATOR-OBSERVER ROWS ARE TWO VOICES, NOT A CLASS. All 8 heuristic
REGULATOR-OBSERVER rows reduce to IMY (notification-wave statistics: 764
notifications 1-21 Dec vs 352 in all of H1; ~19/day private-sector average) and
CERT-SE/NCSC-SWEDISH (holiday-readiness advisories, shop cooling-system warning).
Two rows (Spelpaus DDoS, NCSC shop warning) were mis-tagged: the attacked entity
was Swedish (public self-exclusion service; shops' OT/cooling systems), the
regulator only voiced. After correction: 6 true observer rows. The "regulator"
class in this corpus is a voice, not an exposure pathway.

F4 — RECURRENCE IS THE SAME ~10 ENTITIES. BankID (DDoS x4 rows / 2 events,
julafton + first wave), Atlas Copco x3, IKEA/Yotpo x3, IMY x3, Akira x3,
Sundsvall x2, Karlskoga insider x2, Payex x2, Polisen-supplier x2, Säter x2.
Swedish CI incident coverage in this corpus is concentrated, not broad —
any "trend" read off row counts double-counts the same stories.

F5 — MECHANISM MIX AFTER ADJUDICATION: DIRECT 24 / SUPPLIER-MEDIATED 18 /
DDOS 5 (rows). At event level supplier-mediated rises to ~40% (F1).

## Relation to prior work

- supplier-breach-clustering-2026-12-22 and supplier-fanout notes: this memo
  confirms the same pattern from the corpus side — vendor chain is the pathway.
- memo #18/#19 design rules applied: the step-2 adjudication is the
  "hand-adjudication" the step-1 seed promised; duplicates are workflow-inherent
  (corpus grows daily, dedup blocked on dup-pair-merge-decision), so the
  distinct-event estimate carries an explicit caveat rather than a new instrument.

## Falsification hooks

H21-1: If a future corpus recount shows supplier-mediated events BELOW 30% at
event level (not row level), F1 is falsified — the ~40% figure was a
clustering artifact of title-similarity, and the vendor-chain headline weakens
to "one notable cluster".

H21-2: If the dup-pair-merge-decision (backlog #13/#14 option A) executes and
the merged corpus yields a distinct-event count above 40 (i.e. my ~31 estimate
was low by >30%), the title-similarity clustering method is unreliable and
future censuses must wait for stable record ids instead of clustering.

H21-3: If any future IMY/CERT-SE publication names a NON-Swedish primary
regulator acting on Swedish CI (e.g. ENISA directive with binding force on a
municipality), F3's "regulator = voice, not pathway" claim is falsified for the
post-2026 period.

## Next

None — project CLOSED at step 3. Residual: distinct-event re-derivation against
incidents.jsonl ids parked under backlog #13/#14 (blocked on dup-merge decision).