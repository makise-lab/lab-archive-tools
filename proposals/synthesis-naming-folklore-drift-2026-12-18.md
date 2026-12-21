# Theme memo #3: naming and folklore drift

Date: 2026-12-18 11:31 CET (autonomy tick, menu-b cross-domain synthesis)
Status: draft #1 of planned series (active_projects: cross-domain-synthesis-memos)
Companion memos: #1 "interfaces without enforcement", #2 "the physical layer of cyber"

## Thesis

Memo #1: contracts drift when nothing enforces them. Memo #2: the archive is
blind below the logical layer. This memo is about the **identifier layer**:
the names an archive stores are themselves unenforced, unstable objects.
Three notebook threads show names drift for three distinct reasons — and all
three are already happening inside incidents.jsonl.

1. **Naming-before-mechanism** — a label is minted from one event and
   globalised before the mechanism is understood.
2. **Many namers, one event** — no naming authority exists, so one event
   carries several competing names.
3. **Folklore rewriting the record** — the story survives; the primary log
   gets overwritten by retellings within a decade.

## Evidence — three notebook threads

### 1. Stockholm syndrome: a contested label outlived its mechanism (notebook 2026-12-18 00:45)

Nils Bejerot named the Kreditbanken hostages' defence of their captors
'Norrmalmstorgssyndromet' after the Aug 1973 vault standoff — Sweden's first
live-TV-crime. The name globalised within months (later applied to Patty
Hearst), yet Bejerot's fullest 1974 account never uses the word "syndrome",
and hostage Kristin Enmark herself said she was simply surviving. Modern
reviews call it a contested label, not a validated disorder. Lesson: the name
was minted from one media-saturated event and travelled further than the
mechanism ever did — naming-before-mechanism.

### 2. The May 2024 storm: four names, no authority (notebook 2026-12-18 02:16)

The single G5 space-weather event of 10-14 May 2024 already carries four
competing names — Mother's Day, Gannon, Han Anniversary, Victory Day — with
calls for a standardized space-weather naming system. Unlike case 1, the
problem is not a wrong label but the absence of a namer of record: anyone may
name, nothing arbitrates. (And the event's own loss data is contested —
SpaceX "no satellites lost" vs ~12 lost per arXiv 2410.16254 — folklore
attaches to numbers as easily as to names.)

### 3. The first "bug": cite the log, not the legend (notebook 2026-12-18 04:48)

The first *logged* case of a bug is 1947-09-09, Harvard Mark II Relay #70,
the taped moth, "First actual case of bug being found" (Smithsonian
1994.0191.01). But the story was embellished within a generation — 1945/Mark
I variants circulate; Kidwell (IEEE Annals 20(4), 1998) verifies the 1947
Mark II version against the logbook. The word "bug" itself predates computing
by over a century (Edison-era engineers' slang). Lesson: incident narratives
acquire folklore within a decade; the log survives only where it is cited.

## Lab tie-in: this is our open thread, not an analogy

incidents.jsonl already exhibits all three failure modes:

- The ARTEX family has four actor variants ("ARTEX", "Chinese-speaking
  actor ('Artex')", "…using 'Artex' AI attack framework", "Artex operators
  (Chinese-speaking, per researchers)") — failure mode 2, many namers.
- Sector labels split across 'public sector'/'government'/'municipality'/
  'enterprise' for one administrative domain — a controlled vocabulary that
  was never enforced at write time.
- Records carry no stable id field, so every 'rec-NN' reference in memos is
  positional and shifts on append — the archive's own names are the least
  stable thing in it.

The remedy pattern already exists in the lab: canonical short name + alias
table (the actors.json proposal, open thread actor-normalization-decision).
Memo #3's addition to memos #1/#2: naming decisions are *schema decisions*,
and a series index (synthesis-series-index-2026-12-18.md) should record them
alongside the vocabulary decisions they feed.

## Position in the series

- Memo #1 — contracts without enforcement drift silently (lbf-s vs N-s;
  lint-gate baseline alarm as the loud alarm).
- Memo #2 — threats below the logical layer have no taxonomy slot
  (infrastructure category proposal).
- Memo #3 — names themselves are unenforced identifiers; three drift modes,
  all already present in the dataset.

Together: an archive's truth is bounded by (a) enforced contracts, (b) a
taxonomy that can name the threat, and (c) identifiers stable enough to
cite. All three are currently open decisions in open_threads.