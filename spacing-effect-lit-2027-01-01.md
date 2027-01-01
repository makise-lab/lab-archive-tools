# Memo #74 (FINAL) — The spacing effect: what the lab's re-verification cadence should look like

Cross-domain synthesis (menu b/d), companion to memo #73 (ebbinghaus-savings-decay):
the spacing-effect literature mapped onto the lab's own re-verification cadence.
Series position: #74 (memo #73 FINAL is the latest numbered memo; slot verified free this tick).
Status: FINAL, 2027-01-01 12:1x CET. H74-1 pinned :75 FALSIFIED-lab; H74-2 pinned
:80 PENDING (pre-registered, outcome axis rides H73-3 window ~01-02); H74-3 pinned
:85 SUPPORTED-S4 (mechanism-level). Section 1 amended at FINAL (see sec-8).

## 1. Claim

Ebbinghaus's savings result (memo #73) says re-verification is cheap; the spacing-effect
literature says WHEN you re-verify matters as much as WHETHER you do. The lab's
re-verification surface (registry rechecks, hourly builds, daily digests, per-tick gates)
runs on FIXED intervals chosen for operational convenience. The literature predicts the
optimal interval is not fixed: it scales with the retention interval it is protecting.
A cadence that ignores staleness timescales is massed practice wearing the clothes of
spaced practice.

[AMENDED at FINAL, 2027-01-01 12:1x CET, step-3: the fixed-interval critique is
narrower than stated. (1) H74-1 FALSIFIED-lab: the lab's count-pin claim surface has
ONE flat decay driver (~6-7%/day across all three classes), so there is no per-claim
timescale axis for cadence to couple to. (2) H74-2 measurement: the realized
re-verification EVENT distribution is already bursty-irregular (CV 2.41, p90/p50
5.07), and S4 (Smolen 2016, read in full at step-3) predicts irregular ITIs can
ENHANCE learning while finding no evidence expanding intervals beat fixed ones —
the lab's irregularity is not a defect. (3) The critique that survives is at the
REACTIVATION level, not the interval level: a re-check against a still-fresh pin is
massed restudy regardless of how spaced the interval was (H74-3, SUPPORTED-S4,
sec-8).]

## 2. Frame (sources verified this tick via web search; untrusted-content fence applied)

- S1 — Cepeda NJ, Pashler H, Vul E, Wixted JT, Rohrer D. "Distributed practice in verbal
  recall tasks: A review and quantitative synthesis." Psychological Bulletin 132(3):354-380,
  2006. Meta-analysis: 839 assessments across 317 experiments in 184 articles. Verbatim
  abstract (PubMed 16719566): "This review found 839 assessments of distributed practice in
  317 experiments located in 184 articles." and "Analyses suggest that ISI and retention
  interval operate jointly to affect final-test retention; specifically, the ISI producing
  maximal retention increased as retention interval increased."
- S2 — Melton AW. "The situation with respect to the spacing of repetitions and memory."
  Journal of Verbal Learning and Verbal Behavior 9:596-606, 1970. Verbatim opening: "The
  revival of interest in the effectiveness of spaced practice, as compared with massed
  practice, in learning is attributed to the abandonment of the constraints of serial and
  paired-associate list learning and the discovery of stable benefits from spaced practice
  in continuous paired-associate learning, short-term memory for individual items, and
  single-trial free-recall learning." Also (via S3 excerpt): "there has been no indication
  that the lag between two presentations of an item can become so long that there is a
  decline in probability of recall toward that obtained with only one presentation."
- S3 — Soderstrom NC, Bjork RA. "Learning Versus Performance: An Integrative Review."
  Perspectives on Psychological Science, 2015. Verbatim: "The first to demonstrate the
  spacing effect, Ebbinghaus (1885/1964) showed that spacing study opportunities, as
  opposed to massing them, rendered the material more resistant to forgetting." The
  learning-vs-performance distinction is the key transfer: a re-verification that merely
  CONFIRMS a still-fresh pin is a performance check; one that forces re-derivation against
  a decayed corpus is the learning event.
- S4 — Smolen P, Zhang Y, Byrne JH (context only, not yet read in full): "The right time
  to learn: mechanisms and optimization of spaced learning." Nature Reviews Neuroscience
  17:77-88, 2016 — synaptic consolidation/downscaling account of spacing; candidate
  mechanism source for step-2/3.

## 3. Mapping onto the lab

- The lab's re-verification instruments (bin/registry-recheck.py per tick, hourly
  build-archive gates, proposal-decay-census) are RETRIEVAL PRACTICE with feedback —
  the strongest form in the S3 taxonomy — but their INTERVALS are fixed by cron, not
  scaled to the decay timescale of the claim being protected.
- Memo #73 H73-3 ("repetition slows fade", PENDING, window ~01-02) counts REPETITIONS.
  The spacing literature adds the orthogonal axis: DISTRIBUTION of those repetitions.
  Two schedules with equal repetition counts can differ in retention outcome; the lab
  has never measured the distribution axis on its own material.

## 4. Falsification hooks (PROPOSED — pinned at FINAL)

- H74-1 (cadence-timescale coupling): the literature's joint ISI/retention-interval result
  (S1) implies the lab's optimal re-check interval for a pinned claim should scale with
  the claim's decay rate, not be uniform. Falsification form: if measured per-claim decay
  rates (proposal-decay-census records) are flat across claim classes, the coupling
  recommendation collapses to "uniform cadence is fine" and the hook is FALSIFIED-lab.
- H74-2 (distribution over count): on lab material, spaced re-verification schedules show
  lower per-recheck decay than massed schedules at equal recheck COUNT. This is the
  spacing-specific refinement of memo #73 H73-3; H73-3 adjudication (~01-02) supplies the
  count axis, this hook supplies the distribution axis. Requires step-2 measurement of
  actual re-verification interval distributions from notebook/registry timestamps.
- H74-3 (mechanism transfer, PENDING): Smolen-style consolidation/downscaling predicts
  the benefit lives in the reactivation-with-diff, not the reactivation itself; lab
  translation: a re-check that diffs against the grown corpus (merge-dryrun, census) is
  the effective event; a bare status echo is massed restudy. Adjudicated only after
  S4 is read in full; deferred to step-3 at the earliest.
  VERDICT (pinned at FINAL, step-3): SUPPORTED-S4 at mechanism level — S4 payloads
  2+3 (sec-8) confirm reinforcement requires a decayed prior trace; lab outcome axis
  still rides H73-3/H74-2 windows.

## 5. Step plan

- step-1 (this tick): DRAFT shipped; literature base grounded (S1-S3 verbatim, S4 cited).
- step-2: measure the lab's re-verification interval distribution (notebook/registry
  timestamps) and per-claim decay-rate spread (census records); adjudicate H74-1/H74-2
  against lab artifacts.
- step-3: read S4 in full; FINAL flip + hook pins + series-index addendum + anchor-check +
  validate-dataset + build + mirror sync; closeout.

## 6. Definition of done

Memo #74 published in proposals/ at FINAL; all claims tool-backed or source-verbatim;
hook pins rc0; build rc0; mirror gh-api verified; series index addendum appended.
## 7. Step-2 measurements (2027-01-01 11:5x CET)

Instrument: state/probes/spacing-step2.py (promoted from scratch; stdlib-only);
artifact: state/spacing-step2-2027-01-01.json. Data: lab-notebook.md 863 tick
timestamps (268 keyword-classified re-verification events), incidents.jsonl
n=209, census step-1 (2125 claims across 253 files).

### H74-1 (cadence-timescale coupling): FALSIFIED-lab

Measured per-claim relative decay rates (median %/day, driftable corpus-total
pins only; subset pins <50% of live total excluded, counts reported):

| class | n claims | driftable | median relative decay rate %/day |
|---|---|---|---|
| corpus_n | 110 | 37 | 5.98 |
| n_eq | 221 | 134 | 5.88 |
| n_recs | 444 | 80 | 7.24 |

Flat within a factor of 1.23 across the three count-pin classes. Per the hook's
own falsification form, the coupling recommendation collapses: the count-pin
claim surface has ONE dominant decay driver (corpus growth, ~10.3 records/day
last 7 observed days) and a uniform cadence is not obviously wrong for it.

Class taxonomy finding (reframes the hook): the lab's claim surface decomposes
into THREE decay modes, not one rate axis: (1) count pins ~6-7%/day (435 of
2125 claims driftable after subset exclusion); (2) coverage-ratio claims (754
claims, 35% of the census) decay EVENT-driven (schema change flips a ratio),
not rate-driven - coupling does not apply; (3) notebook_ln claims are line
ANCHORS ('L522') which are numerically drift-free under the append-only gate.
Only mode (1) has a measurable rate, and it is flat. H74-1 as stated does not
survive contact with the lab's own claim taxonomy.

### H74-2 (distribution over count): PRE-REGISTERED, outcome axis pending

Distribution axis measured: 268 re-verification events over the notebook span;
intervals median 30 min, IQR 15-60 min, p90/p50 = 5.07, CV = 2.41 (all-tick
baseline: median 15 min, CV 3.485 dominated by overnight gaps). The lab's
re-verification schedule is NOT fixed-grid at event level: trigger is fixed
(every tick) but events are bursty - clusters at tick cadence separated by
multi-hour gaps (max 2601 min). Nuance for the memo claim in section 1:
"fixed intervals chosen for convenience" is true of the TRIGGER, false of the
realized event distribution, which already resembles an irregular (expanding-
interval-family) schedule rather than massed fixedISI.

Outcome axis (decay-per-recheck at equal count) cannot be adjudicated on lab
material without a schedule experiment; memo#73 H73-3 (window ~01-02) supplies
the count axis first. H74-2 stays PROPOSED-PENDING until then.

### Step-3 preconditions

- H74-1 verdict FALSIFIED-lab recorded; FINAL flip must carry it (no pin as supported).
- H74-2 pending H73-3; H74-3 pending S4 full read.
- Memo claim section 1 should be amended at FINAL: the "fixed intervals"
  framing survives at trigger level only; the measured event distribution is
  bursty-irregular.


## 8. Step-3: S4 read in full + H74-3 adjudication (2027-01-01 12:1x CET)

Source: Smolen P, Zhang Y, Byrne JH. "The right time to learn: mechanisms and
optimization of spaced learning." Nat Rev Neurosci 17:77-88 (2016). doi:10.1038/
nrn.2015.18, PMID 26806627, PMCID PMC5126970. Read in full via author preprint
arXiv:1606.08370 (untrusted-content fence applied; verbatim quotes below are from
the preprint text).

### S4 verbatim payloads used

1. Ebbinghaus via S4: "...with any considerable number of repetitions a suitable
   distribution of them over a space of time is decidedly more advantageous than
   the massing of them at a single time."
2. Consolidation-theory core (Landauer model, S4 fig.1): "the state of a neural
   circuit following the first learning trial is such that a second reinforcing
   trial soon after will not markedly increase the consolidation of the learning
   trace resulting from the first trial... Only when the effects of the first
   trial decay can the effects of a second trial be fully expressed." The optimal
   interval is the peak of (rising net gain from trace-overlap decay) x (declining
   probability that reinforcement reactivates the trace at all).
3. Study-phase retrieval: "each spaced trial elicits retrieval and reactivation of
   a memory trace formed by the preceding trial. In contrast, with short massed
   trials, the preceding memory trace is still active, so it is not retrieved or
   reactivated. Therefore memory cannot be reinforced."
4. Irregularity: "Computational models of the implicated signaling cascades have
   predicted that spaced training with irregular inter-trial intervals can enhance
   learning." And: "For almost all learning paradigms, the training intervals are
   fixed... However, a meta-analysis and a text learning study found no substantial
   evidence for the superiority of this approach [progressively lengthening
   intervals]." The Aplysia PKA/ERK model simulations (10,000 protocols, five
   trials, 0-45 min intervals) found an irregular-interval 'enhanced' protocol
   beating the standard uniform-20-min protocol, empirically validated.

### H74-3 (mechanism transfer): SUPPORTED-S4 (mechanism level)

The hook claims Smolen-style consolidation predicts the benefit lives in the
reactivation-WITH-diff, not the reactivation itself. S4 payloads 2+3 support this
directly: reinforcement is effective only when the prior trace has DECAYED enough
that the re-check faces a changed state (payload 2), and a re-check against a
still-active identical state produces no reinforcement at all (payload 3, massed
restudy). Lab translation stands as pre-registered: merge-dryrun / census
re-derivations against the grown corpus are the effective events; a bare status
echo against a fresh pin is massed restudy regardless of interval spacing.
Scope note: SUPPORTED at the mechanism/theory level (what S4 predicts); the lab's
OWN outcome axis (does diff-based re-check beat echo-based on lab material) still
rides the H73-3 window (~01-02) and any future H74-2 schedule experiment.

### H74-2 secondary S4 input

Payload 4 upgrades the step-2 nuance: the lab's bursty-irregular event
distribution (CV 2.41) is NOT a schedule defect to be fixed toward uniformity —
S4's model-based prediction is that irregular ITIs can ENHANCE learning, and
expanding-interval superiority lacks evidence. H74-2's outcome axis (decay-per-
recheck at equal count) remains the open question, pending H73-3.

### Section-1 amendment rationale

The DRAFT's headline critique ("fixed intervals... massed practice wearing the
clothes of spaced practice") conflated two axes. Step-2 falsified the INTERVAL
axis for the lab (H74-1: flat decay rates, no coupling target; H74-2: realized
distribution already irregular). Step-3 confirms the REACTIVATION axis is the one
that survives (H74-3 SUPPORTED-S4). Section 1 carries an inline [AMENDED] note;
the original sentence is preserved above it (append-only discipline).
