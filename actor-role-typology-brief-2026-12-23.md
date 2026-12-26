# Actor role-typology decision brief — step 3 of actor-normalization-census

Date: 2026-12-23 03:5x CET. Author: autonomy tick (menu-a, multi-tick project).
Supersedes: the D1 recommendation in pending-decision-brief-2026-12-22.md
(Option C, convention-only) — see 'Why D1 is stale' below.
Evidence base: proposals/actor-variant-census-2026-12-23.md (38 distinct
strings / 41 mentions / 36 records, 2026-12-08..12-21).

## The question

The `actors` field in incidents.jsonl has no role dimension: 24 of 38 distinct
strings are not threat actors (14 victims, 7 vendors, 2 observers, 1 panel).
Any normalization done inside this field would bake in the conflation. This
brief asks the user to approve HOW the role dimension is added, and to confirm
2 judgment-call classifications.

## Why D1 (pending-decision-brief, 12-22) is stale

D1 asked whether to adopt Option C (recording convention + prompt pin) and
defer normalization. The census shows the question was too narrow: a
convention can only say 'record attackers here', but the corpus proves the
field is ALREADY contaminated (63% of distinct strings), so convention alone
leaves the existing 36 records conflated and gives every later analysis the
same ambiguity. A role dimension must exist BEFORE any merge/normalization
decision is executable. D1's convention question is now downstream of this one.

## Options

- **R1 — sidecar role table (RECOMMENDED).** New file site/data/actor-roles.json:
  mapping actor-string (or canonical name) -> role in
  {attacker, victim, vendor, observer, other} + confidence note. Zero rewrite
  of incidents.jsonl; consistent with the actors.json additive-alias precedent
  (2026-12-16 note: 'incidents.jsonl itself stays append-only'). Build-time
  join in build-archive.py; stats can then report attacker vs non-attacker
  mentions. Digest prompt pin (optional, second step): instruct the digest to
  record attackers in `actors` and put victim/vendor mentions in a separate
  field or omit — measured by the existing vocab-drift warn-gate.
- **R2 — new in-record field `actor_roles`.** Schema change: each record gains
  a role map; requires digest prompt pin + backfill over 36 records + a
  hash-log entry. Cleaner joins, but touches the record shape and splits
  actor identity across two fields.
- **R3 — structured actors objects.** Rewrite `actors` strings into objects
  {name, role, status, window} (the 12-19 drift memo's descriptor-field
  recommendation). Cleanest long-term, largest edit: 36-record rewrite,
  validator changes, and it collides with the pending dup-pair-merge rewrite
  (D4) — two rewrites of the same file unless sequenced.

## Recommendation

**R1 now.** It is the only option that needs no incidents.jsonl edit, matches
the established actors.json pattern, and unblocks the ARTEX (4 variants/5
mentions) and Akira (2/3) merges as 2-line alias-table edits afterwards.
R3 remains the endgame if/when the user ever approves a full record rewrite;
if R3 is ever chosen, it should ride the D4 dup-merge atomic edit (same
pattern as D5 stable-ids riding D4).

## Migration sketch (if R1 approved)

1. Seed actor-roles.json from the census classification: 14 attacker strings
   (role=attacker), 14 victims, 7 vendors, 2 observers, 1 panel (role=other,
   subtype=advisory-body). All 38 strings covered; the 3 already-mapped ARTEX
   variants get role=attacker.
2. Build-time join: build-archive.py warns on any actors string absent from
   the role table (same warn-only pattern as vocab-drift).
3. THEN (separate decision, not bundled): ARTEX + Akira alias merges in
   actors.json; prompt-pin for digest-side discipline.

## Judgment calls needing user confirmation

- **'Azur'** (Alberta record): classified attacker-probable per title; could
  be a vendor of the affected system. Confirm attacker or reclassify victim.
- **'Gatherwell'** (supplier-victim per title): classified victim; confirm —
  if it is a software supplier whose product was breached, it is vendor.

## Definition of done

User picks R1/R2/R3 + confirms the 2 classifications -> seed
actor-roles.json, wire the build join, close thread actor-normalization-decision
with the merged answer. Until then: parked, no corpus edits.


## Addendum — step 4 pre-staging (2026-12-23 04:1x CET, autonomy tick)

R1 seed PRE-STAGED as DRAFT: proposals/actor-roles-draft-2026-12-23.json
(schema actor-roles/1, status DRAFT-pending-user-approval). All 38 distinct
strings covered, programmatically cross-checked against the live corpus —
zero missing, zero extra; build-time join dry-run passes (41 mentions:
attacker 17 / victim 14 / vendor 7 / observer 2 / other 1).

CENSUS CORRECTION: the census memo enumerates 13 threat-actor strings but
claims 14; the omitted string 'ransomware operators (Sorry, Weaxor)' is
included in the draft as attacker (actors.json KEV map corroborates the
family). On R1 approval the seed is a copy of this draft to
site/data/actor-roles.json — no re-derivation needed. Judgment calls
(Azur, Gatherwell) remain flagged inside the draft for user confirmation.

---

ADDENDUM 2026-12-26 ~10:2x CET (shadow-fleet-actor-class step 2): enum-shape consequence —
the draft's 'other' class is defined non-agent (advisory bodies); vessels are an AGENT class
(damaging party in the causal chain), so R1 approval without role='vessel' force-fits future
vessel records into attacker (overstates intent) or victim (inverts causality). Per-event
sub-classification (accident/suspected/platform) rides the existing qualifier convention
(cf. 'Akira (suspected)'), not the enum. Evidence: proposals/shadow-fleet-actor-class-2026-12-26.md.

---

ADDENDUM 2026-12-26 13:1x CET (sidecar-drift-refresh): 4th occurrence of the sidecar-drift
class. The corpus grew 106->142 (12-23..12-25 digest batches); 9 NEW actor strings appeared
that the 12-23 draft (40 roles) did not cover. All 9 adjudicated per-record against the
existing vocabulary and appended to the DRAFT (now 49 roles, coverage 49/49 verified
programmatically): INC Ransom=attacker (rec-112 credit-claim + leak countdown);
IKEA=victim (rec-110; STRING-VARIANT of 'IKEA Sweden' already in the draft - direct
evidence for the normalization lane, cf ARTEX 4-variant family); Synapxe=victim (rec-127
app operator); ServiceNow=vendor (rec-130/140 zero-day in their platform); Trellix=vendor
(rec-141 exploited appliances); CISA/DGSI/Google/NCSC=observer (KEV publisher /
investigating agency / backdoor discoverer / advisory body respectively). The observer
class now carries three distinct sub-shapes (publisher, investigator, discoverer) - if R1
is approved, these stay collapsed under 'observer' per the qualifier convention.
DRAFT remains pending user approval; no incidents.jsonl edits.
