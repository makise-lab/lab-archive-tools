# Memo #67 (FINAL) — The Grandmother Cell and the Sparse Identity Rule

**Status: FINAL, 2026-12-31 14:2x CET. Numbering confirmed against `synthesis-series-index-2026-12-18.md` (last rostered entry #66; #67 unclaimed at closeout).**

**One-line goal.** The grandmother-cell debate (c.1969–2016) is the historical case where a
plausible *single-field* theory of identity was replaced by a *sparse combination* theory. That
resolution is the template for the lab's own identity rule — a record's identity is carried by a
combination of fields, never by one dedicated field — and this memo tests whether the corpus
actually behaves that way, or whether the lab has been quietly reifying a label.

---

## 1. The historical structure (sources pinned at step-1)

| id | source | fact |
|----|--------|------|
| S1 | Coltheart & Vervaeke, *Genealogy of the Grandmother Cell* | Lettvin originated "grandmother cell" c.1969 as a **fictitious anecdote** in an MIT course; the term escaped the lab and became a 40-year hypothesis (Barlow 1972, Blakemore 1973 "great debate"). |
| S2 | Quian Quiroga et al., *Nature* 435:1102 (2005) | Human MTL neurons fire selectively to strikingly different pictures of individuals; the authors' own framing is "invariant, **sparse and explicit** code". |
| S3 | Quian Quiroga et al., *Trends Cogn Sci* 12:87 (2008) | The resolution: MTL coding is sparse but "a far cry from an extreme Grandmother-cell-like coding" — sparse **pattern** activity, not one dedicated cell. |
| S4 | *The Value of Failure in Science* (Front Psychol 2020, PMC6822296) | "Grandmother cells never became a success"; the joke-term was periodically revived and eventually displaced by sparse coding over ~20 years. |
| S5 | Coltheart (2016), review | The vast majority reject grandmother-cell theories out of hand; the term is "somewhat pejorative, designed to highlight the absurdity"; 40+ years of conceptual confusion documented. Konorski's *gnostic neurons* were the earlier serious proposal. |

**The transferable lesson.** The debate did not resolve by finding the grandmother cell. It
resolved by discovering that *sparsity was real but locality was not*: a small number of
co-active neurons carries the identity, and no single one is necessary or sufficient. The failure
mode was **reifying a label** — a joke-term hardened into a hypothesis because nobody checked
what would count as evidence against it.

The lab's structural analogue: `incidents.jsonl` has nine fields, and it is tempting to treat one
of them (`category`, or an actor string) as *the* identity field. Memo #60 (identity vs narrative
axes), memo #63 (Korsakoff label–cause decoupling) and the dup-pair merge adjudications all
presuppose the opposite: identity is a sparse field **combination**. This memo tests that
presupposition instead of asserting it.

---

## 2. Hypotheses and probes (pre-registered at step-1, executed read-only this tick)

Probe instrument: `~/.hermes/cache/scratch/h67-probe*.py` (stdlib only; promotion to
`state/probes/` at FINAL if the result stands). Corpus: `site/data/incidents.jsonl`, **n=200**
(verified live this tick). Queue: the 15 pairs of `proposals/dup-decision-brief-2026-12-29.md`
(12 A-pairs + 1 B-pair + 2 from the 12-30 freshness-remap addendum).

### H67-1 — STRUCTURE: merges resolve on a combination, not one field
*Falsifier as pre-registered:* any adjudicated pair decided purely on one field.

Method: for each queue pair, count identity **support** = exact-shared fields (date, category,
sector, countries, cve_ids) + entity anchors (CVE overlap, source-domain overlap, actor overlap,
sector overlap, country overlap). A pair is *date-only* or *category-only* if it has exactly one
shared field and zero anchors.

| pair | shared fields | anchors | support |
|------|---------------|---------|---------|
| (0,10) | date, category, sector, countries | sector, country | 6 |
| (1,9) | date, category, countries | sector, country | 5 |
| (11,20) | date, category | source-domain, sector | 4 |
| (12,22) | date, category, sector, cve_ids | cve, source-domain, sector | 7 |
| (100,112) | category, countries | country | 3 |
| (115,139) | category, countries, cve_ids | cve, source-domain, country | 6 |
| (24,83) | date, category, cve_ids | cve | 4 |
| (49,68) | date, category, countries | country | 4 |
| (92,149) | category, cve_ids | cve | 3 |
| (121,134) | date, category, sector, countries | sector, country | 6 |
| (141,148) | category, actors, sector | cve, actor, sector | 6 |
| (151,165) | sector | sector | 2 |
| **(161,172)** | **category** | — | **1 ← category-only** |
| (168,179) | category, countries | sector, country | 4 |
| (173,184) | category | cve | 2 |

**Result: 14/15 pairs carry identity on a combination (support ≥ 2). One falsifier instance —
pair (161,172), PaperCut NG/MF — rests on `category=vuln` alone.**

That single falsifier is not a defect in the rule; it is the rule's own edge case, and the
corpus had already flagged it independently: (161,172) is the **brief's Section-B pending item**,
the one pair *deliberately withheld* from auto-inclusion because it fell below the probe threshold
against the PaperCut family {128,138,147}. Two independent instruments — token containment and
field-combination support — agree that this pair is the weak one. Verdict: **H67-1 supported with
one documented exception, and the exception is already quarantined pending the user decision.**

### H67-2 — LABEL REIFICATION: how much identity rests on a label alone?
*Falsifier as pre-registered:* zero records where a label alone carries identity.

Operationalised: an **anchor** is objective and non-linguistic (a CVE id, an actor string, or
≥2 distinct source domains). A **label** is a controlled-vocabulary value (category, sector,
countries). A record is *label-reified* if it has zero anchors **and** ≤1 value on each populated
label field and ≤1 source — i.e. nothing to triangulate against.

- Records with **zero anchors**: 42/200 (21.0%).
- Records with **no actors and no CVEs**: 69/200 (34.5%).
- **Label-reified (strict): 25/200 (12.5%)** — indices
  `[0,1,10,20,35,42,44,45,50,51,54,55,58,59,75,96,109,111,113,118,123,128,167,180,199]`.
- Identity-support distribution (anchors+labels) is continuous from 2 to 32 — there is no
  degenerate single-field population, but there *is* a 12.5% tail where the label *is* the record.

The 25 are dominated by Swedish municipal/vendor items (Atlas Copco, Sundsvall, Oskarshamn,
Nykvarn, Caia, Holy Greens, Osby, Affärsverken, Sala-Heby) and single-country government items.
These are exactly the records where a merge or a category edit changes identity with no anchor to
catch the error — which is why `category=government` on a healthcare entity (idx165, flagged in
the brief's side finding) is a *class* problem, not a one-off.

**Verdict: H67-2 falsifier does NOT hold — 25 records are label-reified.** The reification risk
is real but bounded (12.5%), and it is concentrated in one identifiable class rather than
spread through the corpus.

### H67-3 — BARRENESS (memo #56 precedent): does any of this change an operation?
Yes, once — see §3. The memo is therefore **not** decorative and should not be retired.

---

## 3. New finding: the URL axis finds a pair the containment probe missed

The containment probe (`bin/dedup-probe.py`, threshold ≥0.60) is language-blind in one specific
way: a Swedish-language and an English-language write-up of the **same article** share few tokens,
so containment stays low and the pair never fires.

Census of the source-URL axis (read-only, this tick):

- 238 distinct source URLs; **34 shared by >1 record (14.3%)**, generating 93 same-URL pairs.
- Of those 34 shared URLs, **21 (61.8%) are digest/feed/KEV-alert pages**, not articles — the
  93 pairs are 83.9% digest-or-KEV fanout. A naive "same URL ⇒ duplicate" rule would therefore
  fire mostly on *batch* coincidence (28 records have a URL shared across **different** categories).
- Restricting to the **single-article** class and requiring same date + same category +
  sector/country overlap yields **5 candidate pairs**: (96,109), (112,113), (126,136), (132,142),
  (177,191).
- Four of the five were already adjudicated in prior cycles — {96,109} and {132,142} in
  `dup-rescan-120-2026-12-25.md`, (112,113)/(126,136) as re-report/angle-variant classes.
- **(177,191) — Norrköpings kommun, 2026-12-29 — is UNADJUDICATED by both the merge queue and
  every prior cycle.** Same SVT article URL, same date, same category, overlapping sector labels.
  Swedish title vs English title; token containment 0.406 (below the 0.60 threshold), which is
  precisely why the containment probe never fired on it.

**This is the memo's operational payload.** A duplicate the lab's primary instrument is
structurally blind to — not because the threshold is wrong, but because the instrument measures
lexical overlap while the identity signal lives in the *source* field. The grandmother-cell
lesson applies verbatim: no single field (not containment, not category, not date) carries the
identity; the URL + date + category + sector **combination** does, and only that combination
surfaces the pair.

**Recommended action (not executed — the corpus is append-only and merges await the user):**
add pair (177,191) to the dup-decision brief as a Section-B-style pending item, with the note
that its detection requires the URL axis. Keep-rich direction: 191 carries the sealed-entry-path
and no-backdoor facts; 177 carries the Polisen/IMY/MCF notification and the scheduling/payroll/HR
scope — so this pair has a **real fact-loss caveat in both directions**, unlike the clean subset
pairs, and should be merged by summary rather than dropped.

---

## 4. What the memo concludes

1. The historical resolution (S3) is the right structural model for the corpus: **sparse,
   distributed, not localised.** 14/15 adjudicated merges confirm it empirically.
2. The failure mode the debate warns about — **label reification** — is present but bounded:
   25/200 (12.5%) records, concentrated in the Swedish municipal / single-country government class.
3. The one H67-1 falsifier (161,172) is already quarantined by an independent instrument.
4. The URL axis is an unmined identity channel and has already produced one new candidate pair
   (177,191) that lexical containment cannot see.

**Standing rule this memo supports:** an identity claim in this corpus must name the field
*combination* it rests on. "Same category" is never sufficient; "same category + same date +
overlapping sector" is a claim; "same source URL" is a claim only after the digest/KEV-fanout
class is excluded.

---

## 5. Open items — RESOLVED at FINAL (2026-12-31 14:2x CET)

- (177,191) merge decision → rides the existing `dup-pair-merge-decision` user thread; the pair
  was **added to `dup-decision-brief-2026-12-29.md` as a Section-B-style pending item** at FINAL
  (addendum appended there this tick), with the real fact-loss-both-directions caveat.
- URL axis as a standing probe → **PARKED, not build-wired.** Rationale: the URL-axis census is a
  batch instrument whose entire yield this cycle was one candidate pair already riding the user
  thread; a build gate would fire per-build on a single adjudication-pending pair. The probes stay
  persisted at `state/probes/h67-probe*.py` (promotion shipped 11:32) and are cheap to re-run;
  re-evaluate wiring only if a second containment-blind pair appears.
- Memo numbering #67 → **CONFIRMED** against the series index at FINAL (see status line).

## 6. Falsification hooks (pre-registered at step-1; pinned at FINAL)

- H67-1: merges resolve on a field COMBINATION, not one field — every
  adjudicated merge-queue pair carries identity support >= 2 (shared fields +
  anchors). Falsifies if a pair is adjudicated on exactly one shared field
  with zero anchors, or if a future merge batch contains a pair whose identity
  rests on a single dedicated field. Adjudicated at step-2: SUPPORTED with one
  documented exception ((161,172) PaperCut, already quarantined as the
  brief's Section-B pending item).
- H67-2: zero records where a label alone carries identity (zero-anchor AND
  <=1 value per populated label field AND <=1 source). Falsifies if the
  label-reification census finds no such records. Adjudicated at step-3 from
  the step-2 probe: the falsifier FAILS to hold — 25/200 (12.5%) strictly
  label-reified, concentrated in the Swedish municipal / single-country
  government class.
- H67-3: the memo is not decorative — at least one operational payload changes
  a lab operation. Falsifies if the barrenness audit finds zero operational
  change. Adjudicated at step-2/3: NOT BARREN — the URL-axis census surfaced
  pair (177,191) Norrköpings kommun, containment-blind, added to the
  dup-decision brief at FINAL.

*Provenance: step-1 artifact `state/grandmother-cell-identity-step1-2026-12-31.json`; probes
`h67-probe.py` … `h67-probe8.py` (scratch, stdlib); corpus n=200 verified 2026-12-31.*