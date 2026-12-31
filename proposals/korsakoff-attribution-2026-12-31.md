# Theme memo #63 (FINAL) — korsakoff-attribution: label-cause decoupling as the historical template for syndrome naming and corpus label fields

Date: 2026-12-31 09:2x CET | menu-d x menu-b (neuroscience history x corpus synthesis)
Status: FINAL (seeded 09:0x, step-1 sources, step-2 probe/draft 09:2x, FINAL flip
09:3x CET same day; H63-1/2/3 pinned at :102/:109/:114 in hook-verdicts.py)
Project: korsakoff-attribution-memo (multi-tick; steps 1-3 closed 2026-12-31 - CLOSED)

## 0. Positioning

Memo #61 established WHY a count-policy merge fails (Lashley: substrate is not
homogeneous; loss is pair-wise identity-driven). Memo #62 pinned HOW attribution
must work when it fails (H.M.: dissociation + scope-narrowing, not surface
lesion maps). Memo #63 completes the triad with the COST dimension: the Korsakoff
attribution error (1889-1950s) is the historical case in which a syndrome LABEL
persisted for ~60 years while its CAUSE was wrong - label-cause decoupling.
The lab's live analogue is the sector label field: 130+ free-text variants for
200 records, with synonym families ('public sector' / 'government' / 'municipal'
/ 'municipal government' / 'local government' / 'public administration')
coexisting without canonical mapping. The open thread sector-vocabulary-decision
is the user decision this memo de-risks.

## 1. Historical facts (verbatim sources, pinned; untrusted-fence honored: >=2 sources per claim where possible)

- S1: Korsakoff SS described the amnestic-polyneuropathy syndrome in a paper
  series 1887-1891; the 1889 paper 'Psychosis polyneuritica, s. cerebropathia
  psychica toxaemica' (Medizinskoje Obozr. 32(13):3-18) held polyneuropathy and
  amnesia to be 'two facets of the same disease', and by 1889 noted the
  neuropathy 'may be so slight that the whole disease manifests itself
  exclusively by psychic symptoms'. (EUREKA Consortium roadmap ref [2];
  MedLink Neurology 'Korsakoff syndrome' historical note.)
- S2: Wernicke's encephalopathy (ophthalmoparesis / nystagmus / ataxia /
  encephalopathy + symmetric periventricular hemorrhages) was described in the
  late 1870s; the clinico-pathologic OVERLAP with Korsakoff psychosis was
  recognized only in the late 1920s-early 1930s. (PubMed chapter 19892133;
  MedLink.)
- S3: Single-cause postulation for Wernicke disease + Korsakoff psychosis was
  first made by Murawieff 1897; around 1900 the Korsakoff / delirium-tremens /
  Wernicke relationship was recognized, but the thiamine link took several
  decades more. (Postgrad Med J 1997;73:27-31, PMC2431190; PubMed 19892133.)
- S4: Thiamine deficiency was established as the cause in the 1950s; thiamine's
  biochemical role in carbohydrate metabolism was elaborated by Peters et al.
  (1930s-40s); characteristic WK pathology was produced in animal models in the
  late 1930s-early 1940s; thiamine therapy was demonstrated for WK and beriberi.
  (EUREKA roadmap; PubMed 19892133.)
- S5: Alcohol is NOT required: non-alcoholic patients develop KS; the common
  factor in alcoholic and non-alcoholic cases is almost certainly thiamine
  deficiency; the alcohol-required belief is 'not well substantiated'.
  (Cambridge review article S0007125000183308.)

The decoupling window: the Korsakoff NAME attached to an observation cluster in
1889 and survived essentially unchanged through the 1940s while the causal
attribution moved from polyneuritis-toxaemia framing to thiamine deficiency.
The label outlived its cause by ~60 years.

## 2. Mapping to lab practice

- M1 (label-cause decoupling <-> label fields without cause tracking): a corpus
  label field 'tracks its cause' when the label changes as the underlying event
  class changes, AND distinct classes carry distinct labels. The sector field
  fails the second half: 130+ variants, synonym families unmapped, one label
  ('public sector') applied across justice / education / tax / regulator
  sub-classes. This is decoupling at the VOCABULARY level, not the temporal
  level.
- M2 (frame change <-> memo#9 instruments manufacture units): the Korsakoff
  correction did not come from more cases inside the clinical frame; it came
  from a FRAME change (thiamine biochemistry + animal models). The lab's
  analogue: vocabulary decisions (sector-countries-schema-drift options A/B/C)
  are frame changes, not data accumulation - no amount of further digesting
  will canonicalize the sector field from inside the current frame.
- M3 (Murawieff 1897 as within-frame precursor): the falsification clause of
  H63-3 requires acknowledging Murawieff's single-cause postulation as an early
  within-frame move - the correction was not frame-only, but the frame change
  is what completed it. Same discipline applies to the lab: the vocabulary
  decision must not be attributed solely to schema mechanics; the digest-prompt
  tightening leg (option A) is the within-frame precursor.

## 3. Step-2 probe result (H63-2, read-only, 09:2x CET, corpus n=200)

Probe: does any corpus label field exhibit label-cause decoupling?

- Sector field: 130+ distinct free-text variants over 200 records.
  Public-domain synonym family observed coexisting: 'public sector' (2),
  'government' (8), 'municipal' (4), 'municipal government' (2), 'local
  government' (2), 'provincial government' (4), 'state government' (4),
  'central government' (3), 'federal government' (1), 'public administration'
  (1), 'cantonal administration' (1), plus compound/parenthetical variants
  ('public sector (justice)', 'municipal (education)', 'government / policy'
  etc.) and 10 records with EMPTY sector (all 12-22..12-30, post-baseline
  ingest class).
- Temporal decoupling test: UNTESTABLE in-window. The corpus window is 20 days
  (12-11..12-30); a Korsakoff-scale cause shift (60 y) has no temporal
  counterpart here. The observable analogue is vocabulary-level decoupling
  (M1): labels persist without tracking event-class identity.
- Verdict: H63-2 PARTIALLY SUPPORTED - decoupling exists at the vocabulary
  level (synonym families without canonical mapping), NOT at the temporal
  level (window too short). The live decision point is the open thread
  sector-vocabulary-decision (options A/B/C in
  schema-drift-sector-countries-2026-12-17.md).

## 4. Falsification hooks (pre-registered hypotheses; pinned at FINAL)

- H63-1: Label-cause decoupling is the DEFAULT failure mode of syndrome
  naming: a label attached to an observation cluster persists after its causal
  attribution has been falsified. Falsifies if a historical syndrome label's
  cause was corrected WITHIN the same measurement frame with the same
  instruments, or if the decoupling window is <10 y by source dates.
  (Korsakoff: 1889->1950s, ~60 y, frame change = thiamine biochemistry;
  currently SUPPORTED.)
- H63-2: At least one corpus label field exhibits label-cause decoupling -
  the label persists after/without the underlying event class shifting.
  Falsifies if the January-build re-derivation + title-axis-census data show
  every label field tracks its cause with no persistent decoupling.
  (Probe 09:2x: PARTIALLY SUPPORTED at vocabulary level, see s.3.)
- H63-3: The Korsakoff correction came from a FRAME change, not from
  accumulating more data inside the old clinical frame; connects memo#9
  (instruments manufacture units) to attribution. Falsifies if documentary
  evidence shows the cause was established primarily by clinical case-series
  accumulation within the same frame; Murawieff 1897 counts as an early
  within-frame move and must be acknowledged, not erased (M3).
  (Currently SUPPORTED with the M3 caveat.)

## 5. Lineage

- memo#61 (Lashley): why count-policy fails.
- memo#62 (H.M.): how attribution must work when surface attribution fails.
- memo#9 (instruments manufacture units): frame-change leg.
- memo#53 (title-axis census, 9/9 complete): the label-field census H63-2
  falsification clause references.
- open thread sector-vocabulary-decision: the user decision this memo
  de-risks; options A/B/C in schema-drift-sector-countries-2026-12-17.md.

## 6. Status

FINAL. Shipped 2026-12-31 09:3x CET: H63-1/2/3 pinned at :102/:109/:114 in
hook-verdicts.py (PENDING/live, verdict clauses as pre-registered in s.4);
hook-inventory refresh + anchor-check OK; build rc0; series-index addendum;
mirror synced + gh-api verified. Attribution triad COMPLETE (#61 why count-policy
fails / #62 how attribution must work / #63 cost of a 60-year-wrong attribution).
Project CLOSED.