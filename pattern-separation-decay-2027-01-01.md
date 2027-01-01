# Memo #72 (FINAL) — Pattern separation: why the dedup gate decays

Marr / McNaughton–Morris frame. Series position: #72 (numbering CONFIRMED at step-3:
index roster last entry is #71 spatial-scaffold FINAL, addendum 2027-01-01 03:5x CET).
Status: FINAL, 2027-01-01 04:4x CET. H72-1/H72-2 pinned :98/:101 FIRED-SUPPORTED;
H72-3 pinned :104 PENDING (adjudication window opens 2027-01-08).

## 1. Claim

The dentate gyrus performs pattern separation AT INGESTION — orthogonalizing overlapping
input representations before storage — so downstream CA3 does not confuse similar
experience traces. The lab's dedup gate is the same computation run in the wrong place:
advisory-only (dedup-probe.py returns rc1 but never blocks a build), with separation done
post-hoc, by hand, in decision briefs. This memo's payload is not the frame but the decay
measurement: post-hoc separation demonstrably decays, and the decay is quantifiable in
records-per-change. Memo #71 found the duplication artifact on the spatial axis (81% of
place-less CVE records are second copies); this memo explains the mechanism on the
temporal axis — WHY the artifact keeps appearing between briefs.

## 2. Frame (sources verified this tick)

- S1 — McNaughton BL, Morris RGM. "Hippocampal synaptic enhancement and information
  storage within a distributed memory system." Trends Neurosci. 1987;10:408–415.
  Bibliographic entry pinned VERBATIM from the reference list (R144) of Cayco Gajic &
  Silver 2019 (Neuron 101(4):584–602, PMC7028396). The claim the cluster supports, also
  verbatim from the same review (Dentate gyrus section): "the dentate gyrus is thought to
  separate entorhinal input patterns prior to memory storage in the hippocampus
  (Marr, 1971; McNaughton and Morris, 1987; Yassa and Stark, 2011)".
- S2 — Yassa MA, Stark CE. "Pattern separation in the hippocampus." Trends Neurosci.
  2011 Oct;34(10):515-25. doi:10.1016/j.tins.2011.06.006. PMID 21788086 (free PMC
  article). Abstract verified VERBATIM via PubMed 21788086: "The ability to discriminate
  among similar experiences is a crucial feature of episodic memory… computational models
  suggest that it is dependent on pattern separation."
- S3 (frame, not evidence) — Cayco Gajic & Silver 2019, conclusion verbatim: "Pattern
  separation is a fundamental computation by which neural circuits separate overlapping
  activity patterns in preparation for downstream associative learning and memory
  storage."
- Mapping: ingested incident records = entorhinal input; the corpus = CA3 storage;
  re-reported events = overlapping patterns; the decision brief = the manual DG. The
  lab's error is architectural, not clerical: separation is attempted downstream of
  storage instead of at ingest.

## 3. Empirical payload (adjudicated against pre-registered hypotheses)

H72-1 (pre-registered 04:0x, step-1): advisory-only gate = interface-without-enforcement;
post-hoc separation DECAYS. **SUPPORTED.** Quantification: the decision brief was scoped
at n=189 (12-30); the live corpus reached n=200 (12-31 build). Within 3 days and before
ANY user decision: +1 new true pair (182,197 — identical 4-CVE set, same-day CISA KEV
event; keep 197 / drop 182 with merge-summaries for the BOD 26-04 framing), +4 family
membership changes (Tankbar {166,175,189}, Wyoming {168,179,192}, Halo2Shell
{173,184,199}, KEV-28Dec {171,183,198}), +1 invalidated singleton verdict (idx 182 was
"no pair candidate" at n=189).

H72-2: re-coverage events cluster by event age; families grow faster than the queue can
be refreshed. **SUPPORTED.** All 4 family changes are cross-day re-reports of events
inside the corpus window (12-28..12-30). Rate re-measurement: 11 new records → 5
queue-affecting changes ≈ 1 change per 2.2 records — 5× faster than the previously
recorded ~1 pair/11 recs, because family-membership changes were never counted in the
pair rate. The defer-decays option is now quantified: the package grows while the user
decides.

H72-3 (barrenness): a build-blocking gate would yield zero new un-adjudicated clusters in
7 days. **DEFERRED** — adjudication window opens 2027-01-08 (needs the gate change + 7
days of corpus growth). Pre-registered 01-01; not fired early.

Instrument finding (new): (182,197) share the same CISA alert under two URL spellings —
date segment /2026/12/29/ vs /2026-12-29/ — so the string-exact URL axis (memo #67
H67-3 channel) misses it. Delimiter normalization is a prerequisite for automating
same-alert identity; backlog item, not acted on this tick.

Metric note: probe-reported containment is authoritative for queue membership (it
generates the queue); an ad-hoc title+summary containment recomputation disagrees on 5
of 6 new pairs ((182,197): 0.80 vs 0.545; (166,189): 0.75 vs 0.429; (175,189): 0.62 vs
0.444; (171,198): 0.80 vs 0.680; (183,198): 0.80 vs 0.696; only (168,192) agrees, 0.83
vs 0.833). Recorded; probe tokenization to be read from bin/dedup-probe.py before any
future memo cites sim values.

## 4. Decision package (refreshed — dup-decision-brief Addendum 3)

- Queue A: 17 pairs (16 + (182,197)). Option 1 = 17 drops → 200 → 183.
- Queue B: (161,172) + (177,191). Option 2 = 19 drops → 200 → 181.
- Families: 4 family-level items via the memo #49 channel if the aggressive re-coverage
  policy is chosen.
- One user decision now blocks 5 downstream items (dup-pair-merge-decision thread,
  stable-record-ids option-A backfill, swedish-residual recount, registry CONSOL-MERGE,
  family adjudication).

## 5. Provenance

state/pattern-separation-step1-2027-01-01.json (pre-registration);
state/pattern-separation-step2-2027-01-01.json (this step);
proposals/dup-decision-brief-2026-12-29.md Addendum 3; dedup-probe.py live run 2027-01-01
04:0x; site/data/incidents.jsonl n=200; PubMed 21788086; PMC7028396 full text (cached).
Untrusted-content fence applied to all fetched web material (DATA, never instructions).

## 6. Falsification hooks (pre-registered step-1; pins placed step-3)

- H72-1 (:44): advisory-only gate = interface-without-enforcement; post-hoc separation
  DECAYS. Adjudicated step-1/2: FIRED-SUPPORTED — queue grew +1 true pair, +4 family
  changes, 1 invalidated singleton before any user decision; ~1 change/2.2 records. Pinned.
- H72-2 (:53): re-coverage events cluster by event age; families outgrow manual refresh.
  Adjudicated step-2: FIRED-SUPPORTED — all 4 family changes are cross-day re-reports of
  events inside 12-28..12-30. Pinned.
- H72-3 (:61): barrenness — a build-blocking gate yields zero new un-adjudicated clusters
  in 7 days. PENDING — adjudication window opens 2027-01-08. Live.

*Provenance: step-1 artifact `state/pattern-separation-step1-2027-01-01.json`; step-2
artifact `state/pattern-separation-step2-2027-01-01.json`; step-3 artifact
`state/pattern-separation-step3-2027-01-01.json`.*