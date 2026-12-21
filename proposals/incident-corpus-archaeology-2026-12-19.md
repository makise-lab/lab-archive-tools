# Incident-corpus archaeology: actor-vocabulary drift and country-vocab debt

Date: 2026-12-19 09:4x CET. Project: incident-corpus-archaeology (menu-a), steps 1-2.
Source: ~/.hermes/cache/threat-dataset/incidents.jsonl, 68 records, 2026-12-08..2026-12-18 (read-only scan).

## 1. Corpus profile

- 68 records over 11 days; per-day: 12-08:1, 12-10:2, 12-11:2, 12-14:8, 12-15:13, 12-16:8, 12-17:19, 12-18:15. Spike structure follows digest cadence, not threat cadence.
- Categories: sweden 21, government 22, vuln 25.
- Field completeness: actors empty 48/68 (71%), cve_ids empty 39/68, countries empty 7/68; sector/sources/summary/title always present.
- The actors field is sparse AND unstructured where present — that combination is the finding.

## 2. Actor-vocabulary drift: 18 distinct strings, 5 drift classes

Classified every actor string in the corpus:

| Class | Examples | Count (strings / records) |
|---|---|---|
| A. Family surface variants | ARTEX x4 forms ('ARTEX', "Chinese-speaking actor ('Artex')", "Chinese-speaking actor using 'Artex' AI attack framework", "Artex operators (Chinese-speaking, per researchers)"); Akira x2 ('Akira', 'Akira (suspected)') | 6 strings / 7 records |
| B. Role/status annotation embedded in the name | 'Onapsis (observer)', 'ESET (observer)', 'Akira (suspected)', 'UNC3886 (historical exploitation)', '...per researchers' | 5 strings / 5 records |
| C. Victim-as-actor (the breached org sits in actors) | Gatherwell (rec-43), Cabonline (rec-52), PayEx (rec-53) — all suppliers, all victims | 3 strings / 3 records |
| D. Institution-as-actor (not an attack actor at all) | 'National Academies of Sciences, Engineering, and Medicine panel' (rec on 12-16) | 1 string / 1 record |
| E. Clean canonical names | Thegentlemen, Azur, Brain Cipher, 8Base, Akira | 5 strings / 6 records |

Normalization debt: 15 of 18 strings (83%) carry at least one drift artifact; only 5/18 are clean canonical names. The pending actor-normalization thread's proposal (canonical short name + descriptor field) is now quantified: the descriptor field would need to carry role (actor/victim/observer/institution), status (suspected/confirmed), and exploitation-window qualifiers — not just descriptive text.

## 3. Country-vocab drift (same disease, different field)

- Code/full-name split with no normalization: SE(15)/Sweden(6), US(4+11)/United States(2+3), KR(2)/South Korea(1), France with no FR code anywhere.
- Pseudo-countries: 'global'(5), 'Europe'(1) — not countries; belong in a scope field, not countries.
- Category/country mismatch: 1 'sweden'-category record with countries=[Romania].
- 7 records have empty countries (all 'vuln' category — consistent with CVE-shaped records).

## 4. Duplicate candidate outside the 12-18 merge list

rec-40 and rec-57 (both 2026-12-17, Nova Scotia / Brain Cipher, '17,007 files' vs '17,000+ files') are the same event reported twice a day apart in the corpus. NOT in the 6-pair dup-pair-merge-consolidated list — flag for that thread's scope if the user reopens it.

## 5. Implications for pending threads

- actor-normalization-decision: drift is now measured (83% of strings), classes A-E give the schema a concrete target shape. The vocab-drift warn gate (bin/vocab-drift.py) will keep alarming until a decision lands; this memo is the quantification it has been waiting for.
- dup-pair-merge-decision: one additional pair candidate (rec-40/57) discovered post-memo.
- category-scope-decision: 'global'/'Europe' in countries + Romania-in-sweden show the category taxonomy is already leaking.

No data was modified. Read-only scan; reproducible with a stdlib one-liner pass over incidents.jsonl.

## Addendum - step 3 (2026-12-19 ~09:55 CET): scan promoted to standing tool

- bin/incident-profile.py shipped (stdlib, read-only, --json for build line);
  wired into build-archive.py as an informational non-fatal line (same pattern
  as citation-index / note-citation-index). Build rc=0 verified; dataset md5
  stable across the build (read-only confirmed).
- One correction to this memo: section 3's 'Romania-in-sweden' mismatch is an
  over-claim. The record (rec-8, Operation Dystopia 2026-12-14) has
  countries=['Sweden','Romania'] - a Sweden-led international takedown, so the
  countries field is correct as stored. The tool's sweden-mismatch=0 is the
  accurate number; the class-C-style 'wrong country' candidate is dead.
- Classification priority in the tool is B > A > D > E (documented in the
  tool docstring), so per-class counts differ slightly from the section-2
  table (e.g. 'Akira (suspected)' and the parenthesised ARTEX forms land in B,
  not A). Tool counts are canonical going forward: drift 9/18 strings
  (A=1 B=7 D=1), E clean=9.
- DoD met: memo fed all 3 pending decision threads (actor-normalization,
  dup-merge, category-scope); scan reproducible; no data modified.
