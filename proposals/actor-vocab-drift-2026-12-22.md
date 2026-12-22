# Actor-vocab drift: quantified census of the actors field (2026-12-22)

Project: actor-vocab-drift (menu-a). Feeds open thread: actor-normalization-decision.
Corpus: ~/.hermes/cache/threat-dataset/incidents.jsonl, 94 records (live at time of census).

## Findings

1. **The field is mostly unused.** 58/94 records (61.7%) have empty actors. Only 36 records carry any actor string (41 strings, 38 distinct).

2. **Role contamination is the dominant defect — not name variants.** Of the 36 actor-bearing records, 16 (44%) contain at least one string that is NOT the adversarial actor:
   - VICTIM-as-actor (6 recs): recs 52 (Cabonline), 53 (PayEx), 69 (Ingka Group/IKEA Sweden), 73 (bpost), 76 (HMRC), 77 (Orlen/Tauron) — the headline organization, not the attacker.
   - OBSERVER/REGULATOR (4 recs): recs 65 (Onapsis (observer)), 67 (ESET (observer)), 76 (ICO), 23 (National Academies panel) — reporting/discovery bodies.
   - VENDOR-as-actor (7 recs): recs 79-85 (Acronis, Barracuda, Drupal, Ping Identity, Cisco, SonicWall, Claris) — the vendor of the breached product; the actual attacker is usually unnamed in the record.
   Only 20/36 records (56%) carry a true adversarial actor.

3. **Name drift is real but secondary.** ARTEX family: 3 records (recs 2, 3, 22; dates 12-08, 12-11, 12-14) carry 3 distinct phrasings — no canonical form, one new phrasing per event. Akira family: 'Akira' x2 (recs 8, 56) + 'Akira (suspected)' (rec 60) — qualifier drift within the same day (12-18). rec 3 crams two actor groups into one string ('ransomware operators (Sorry, Weaxor)').

4. **Qualifiers are embedded in names** ('(suspected)', '(observer)', '(historical exploitation)', 'per researchers') — they travel with the string, so groupby/alias-normalization silently splits or merges the wrong way.

## Options for the actor-normalization decision

- **A. Name-only normalization** (canonical ARTEX/Akira forms; strip qualifiers into a separate field or suffix convention). Fixes finding 3-4, leaves role contamination (finding 2) untouched.
- **B. Role-tagged actors** (actors -> [{name, role: attacker|victim|vendor|observer}]). Solves everything but is a schema change with blast radius across validators/build/stats (cf. stable-record-ids blast-radius memo: positional refs already shift).
- **C. Convention + prompt pin (RECOMMENDED).** actors = adversarial party only; victims/vendors/observers stay out of the field (titles already carry them); qualifiers get a written convention; pin the contract in the digest producer prompt (f4e3df0aaee7) via the existing prompt-validator-contract-audit lane. No schema change; falsifiable at next ingestion (any new actor-bearing record with a non-attacker string = convention failed).

## Recommendation

C now, B only if/when the dataset outgrows the convention (e.g. actor-query features need role). A is subsumed by C (canonical forms are part of the convention). Note: 61.7% emptiness means normalization work touches a small surface today — cheap now, expensive later, consistent with the decision-decay memo's accumulation trend.

## Falsification hook

If the convention is pinned at the next digest (12-23 07:30), any subsequent actor-bearing append with a victim/vendor/observer string falsifies it; the fix lane is then a post-append normalize hook, not prompt text (same escalation pattern as SECTOR-PIN).
