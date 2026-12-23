# Actor-variant census — incidents.jsonl (2026-12-23)

Status: FINAL (step 1-2 of project actor-normalization-census)
Corpus: site/data/incidents.jsonl, 94 records, 36 with non-empty `actors`
(range 2026-12-08 -> 2026-12-21). Alias table: site/data/actors.json (2 canonical entries).

## Headline

38 distinct actor strings, 41 mentions. Only **3 are mapped** in actors.json
(the Artex family). But the deeper finding is that **the field has no role
dimension**: of 38 distinct strings, only 14 name threat actors. The other 24
are victims, vendors, observers, or a panel — i.e. 63% of distinct strings are
not attackers at all.

## Role classification (evidence: title + sector per record)

- **Threat actors (14 distinct strings)**: ARTEX family (4 strings / 5 mentions:
  'ARTEX' x2, "Artex operators (Chinese-speaking, per researchers)", plus the 2
  mapped "Chinese-speaking actor..." variants), Akira family (2 strings / 3
  mentions: 'Akira' x2, 'Akira (suspected)'), Thegentlemen, Brain Cipher, 8Base,
  Ven0m, The Cabal, UNC3886 (historical exploitation), Azur (probable attacker,
  Alberta record; verify before canonicalizing).
- **Victims / affected orgs (14)**: Cabonline, PayEx, Yotpo, Ingka Group,
  IKEA Sweden, Norce, Government of Alberta, State of Wyoming, bpost, Orlen,
  Tauron, Gatherwell (supplier-victim per title), ICO, HMRC.
- **Vendors / vuln subjects (7)**: Acronis, Barracuda, Drupal, Ping Identity,
  Cisco, SonicWall, Claris.
- **Observers (2)**: Onapsis (observer), ESET (observer) — explicitly annotated.
- **Non-actor entity (1)**: National Academies of Sciences, Engineering, and
  Medicine panel (advisory body, not an actor in any sense).

## Variant families (the open-thread question, quantified)

1. **ARTEX family**: 4 distinct strings, 5 mentions, dates 12-08..12-14.
   2 of 4 already mapped in actors.json under canonical
   'Artex-framework actor (Chinese-speaking)'; the 2 unmapped
   ('ARTEX', 'Artex operators (Chinese-speaking, per researchers)') are
   trivially mergeable by substring.
2. **Akira family**: 2 distinct strings, 3 mentions, dates 12-14..12-18.
   'Akira (suspected)' is a hedge qualifier, not a distinct actor; merge into
   'Akira' with a confidence note if the schema supports it.

No other family has >1 variant. Everything else is singletons.

## Implications for the open decision (actor-normalization-decision)

The open thread asked whether to normalize ARTEX variants. The census says the
question is too narrow: normalizing inside a role-conflated field would bake in
the conflation. Recommended sequence:

1. **Schema first**: add a role/typology dimension to actor entries
   (attacker | victim | vendor | observer | other), or split the field.
   This is a build-time migration over 36 records; no external dependency.
2. **Then normalize**: with roles fixed, the ARTEX and Akira merges are 2-line
   alias-table edits; the 24 non-attacker strings get retyped, not merged.
3. **Alias table growth**: only threat-actor families belong in actors.json;
   victims/vendors/observers should not inflate it (current table correctly
   contains only attacker families — keep it that way).

## Method note

Classification is from record title + sector strings, read-only; no corpus
edits made. 'Azur' and 'Gatherwell' are the two judgment calls flagged above.
Reproducible with: count distinct `actors` values, join against actors.json
alias set (case-insensitive), classify by title.
