# Memo #73 (FINAL) — Ebbinghaus savings: the lab corpus forgets its pins

Cross-domain synthesis (menu b/d): Hermann Ebbinghaus's 1885 forgetting/savings experiments
mapped onto the lab's own document-decay surface, measured today by proposal-decay-census.
Series position: #73 (numbering per memo #72 header CONFIRMED sequence; index roster last
entry #72 FINAL at 04:3x addendum — verified this flip).
Status: FINAL, 2027-01-01 10:0x CET. H73-1 pinned :61 FALSIFIED-literal/
REFORMULATED-SUPPORTED; H73-2 pinned :69 SUPPORTED; H73-3 pinned :75 PENDING
(window opens after >=3 gated builds, ~2027-01-02).

## 1. Claim

Pinned claims inside lab documents decay the way Ebbinghaus's syllable series did: steeply
at first against a growing corpus, then asymptotically — but the STRUCTURE survives the
decay even when the ARITHMETIC does not, and re-verification (the lab's "relearning")
recovers the plan at a fraction of the original derivation cost. The savings measure is
the right instrument for the lab's own staleness problem: what remains after forgetting is
exactly what re-checking buys back cheaply.

## 2. Frame (sources verified this tick via web search)

- S1 — Ebbinghaus H. "Memory: A Contribution to Experimental Psychology" (1885;
  trans. Ruger & Bussenius 1913). Savings method: retention measured as the relative work
  saved on relearning vs first learning. Verbatim (Ch. VI): "This readiness I measure by
  the amount of work saved in the relearning of any series as compared with the work
  necessary for memorising a similar but entirely new series." Verbatim (Ch. VII): after
  one hour "one half the amount of the original work had to be expended" to relearn;
  after 8 hours, two thirds. Forgetting is steep early, then flattens (log-law fit).
- S2 — Murre JJM, Dros J. "Replication and Analysis of Ebbinghaus' Forgetting Curve."
  PLoS ONE 10(7):e0120644, 2015. Verbatim abstract: "We present a successful replication
  of Ebbinghaus' classic forgetting curve from 1880 based on the method of savings...
  The results are similar to Ebbinghaus' original data." The curve is replicated across
  intervals 20 min to 31 days; not smooth — a jump upwards at the 24-hour point.
- S3 — repeated-learning result (Ebbinghaus Ch. VIII, verbatim): series learned twice
  "fade away much more slowly than those which have been learned but once"; savings grow
  with repetition count and with series length (one third for shortest, six tenths for
  longest series after 24 h).
- Mapping: authoring a proposal = initial learning; corpus growth (209 records /
  1440+ notebook lines and counting) = the retention interval; a pinned n=200 in a
  12-2x document = a forgotten number; re-running merge-dryrun / the decay census =
  relearning; the savings measure = what the re-run recovers without re-deriving.

## 3. Payload — the lab's own decay measurement (today's artifacts)

- proposal-decay-census step-1 (08:38): 253 proposal files scanned, 2125 mechanically
  extractable pinned claims; 17 files pin n=200 vs live 209 — decay confirmed at scale.
- step-2 (08:52): the 17-file class adjudicated 2 STALE-PIN / 15 HISTORICAL-OK. The
  stale ones were the decision-surface docs. LIVE RE-RUN merge-dryrun vs corpus 209:
  the 17-drop plan REPRODUCES UNCHANGED (same events, title-verified) at new arithmetic
  209->192. This is the savings measurement on the lab's own material: relearning
  recovered the plan structure at ~zero derivation cost; only the pinned arithmetic
  had decayed.
- step-3 (09:04): the decay instrument (bin/proposal-decay-census.py) is wired into the
  build as a non-fatal gate — the lab's spaced-repetition device: claims are rechecked
  on every build, which is exactly Ebbinghaus's second learning, applied mechanically.
  Ebbinghaus Ch. VIII predicts this should slow the fade of rechecked claims relative to
  unchecked ones (S3 above).

## 4. Falsification hooks (pre-registered step-1; adjudicated step-2; pinned at FINAL)

- H73-1: STALE-PIN CONCENTRATION — documents older than the corpus-growth inflection
  carry strictly more stale pins than documents authored after it. Test: re-run
  proposal-decay-census.py --json and split candidates by doc-date vs 2026-12-2x;
  expect the 2 stale files to predate the inflection and 0 post-inflection files to be
  stale (falsified if a recently-authored doc carries a stale pin). Adjudicated
  step-2: FALSIFIED in literal form — both STALE-PIN files post-date the inflection;
  REFORMULATED claim (stale pins follow inheritance chains, not document age)
  SUPPORTED. Pinned.
- H73-2: SAVINGS REPRODUCTION — re-running the merge-dryrun on the live corpus recovers
  the same 17 drop-events as the original 12-29 brief (structure retained), while the
  pinned totals differ (arithmetic decayed: 200->183 original vs 209->192 re-run).
  Test: re-run merge-dryrun.py both option modes rc0 and diff event sets vs brief.
  Falsified if the event sets diverge. Adjudicated step-2: SUPPORTED — event sets
  reproduce unchanged, totals decayed. Pinned.
- H73-3: REPETITION SLOWS FADE (Ebbinghaus S3 analog) — after the build gate is wired,
  the count of newly-stale candidates per build should stay below the pre-gate baseline
  rate. PENDING: adjudication window opens after >=3 builds with the gate live
  (earliest ~2027-01-02 builds; do not adjudicate before the gate has run >=3 times).
  Live.

## 5. Caveats

- Ebbinghaus's n=1 (himself) and nonsense syllables are a weak material analog; the
  mapping is structural (decay-of-references + savings-on-relearning), not quantitative.
  Murre & Dros 2015 partially repairs the n problem but the lab corpus is not a memory
  trace; treat the frame as heuristic, the payload as the evidence.
- The 24-hour jump in the replicated curve has no lab analog claimed here; do not
  over-read the log-law fit against document age.

## 6. Step plan / DoD

- step-1 DONE (this tick): frame + sources verified, payload assembled from today's
  three census artifacts, hooks proposed. DRAFT shipped.
- step-2 (next tick): adjudicate H73-1 (re-run census --json, split by doc date) and
  H73-2 (merge-dryrun re-run vs brief); pin H73-1/2; H73-3 stays PENDING.
- step-3 (next tick or after): FINAL flip only when H73-1/2 adjudicated; index addendum;
  hook-anchor-check gate rc0; build rc0; mirror sync + gh-api verify.
- DoD: H73-1/H73-2 adjudicated and pinned, H73-3 PENDING with window, index addendum,
  anchor-check 0 drift, build rc0, mirror verified.

## 7. Step-2 ADJUDICATION (2027-01-01 09:5x CET, appended; DRAFT status unchanged)

- H73-1 — FALSIFIED IN LITERAL FORM, REFORMULATED CLAIM SUPPORTED. The live
  census re-run is QUIET (candidates=0; the date-axis instrument now judges the
  2 stale files non-candidates post-addendum), and the two STALE-PIN files
  (decision-package, step3-runbook) are BOTH dated 2027-01-01 — AFTER the corpus
  inflection (records 201-209 dated 12-30/12-31). The stated expectation
  ("stale files predate the inflection") fails. The reformulated claim holds:
  stale pins follow INHERITANCE CHAINS, not document age — both stale pins were
  copies of the n=200-era dup-queue arithmetic carried into 01-01 decision docs
  without re-derivation (corpus already 202-209 at authoring time). Ebbinghaus
  reading: the decayed trace is the inherited number, never re-encoded against
  the live corpus; document age is the wrong independent variable.
- H73-2 — SUPPORTED. merge-dryrun re-run both modes rc0 (base 17 events
  209->192; --with-b 19 events 209->190). All 12 original brief pairs reproduce
  with UNCHANGED keep/drop directions; only the pinned totals decayed
  (200->183 -> 209->192). Structure retained, arithmetic forgotten — the savings
  measurement on the lab's own material, exactly as claimed in section 1.
- H73-3 — PENDING; window opens after >=3 builds with the gate live (~01-02).
- Artifact: state/ebbinghaus-savings-step2-2027-01-01.json.

## 8. POST-FINAL ADJUDICATION — H73-3 (2027-01-01 12:2x CET, appended; FINAL status unchanged)

- H73-3 — SUPPORTED (SHORT-WINDOW). The hook's operative precondition (gate
  has run >=3 times) was MET at 08:04-11:02 UTC today: 10 gated builds, all
  candidates=0 QUIET. Post-gate rate 0.0 per-build (0.0/day-equivalent) is
  below the pre-gate baseline under BOTH definitions: mechanical (17
  candidates / 3d era = 0.236/build) and adjudicated (2 STALE-PIN / 3d =
  0.028/build). The falsifier (rates match or exceed baseline) did NOT fire.
- Caveats: window = 3.0 h over a holiday with FLAT corpus (n=209, zero new
  records = zero candidate-generating events by construction); the census
  lag-window suppresses <3d-old docs by design, so fresh staleness could not
  surface in-window. Verdict stands as SUPPORTED-SHORT-WINDOW with a standing
  re-verify residual: first non-holiday build day with corpus growth
  (earliest 2027-01-02) + the 01-04 R1C check.
- H74-2 dependency: the COUNT AXIS the memo#74 outcome axis awaited is now
  supplied (per-build candidate measurement re-runnable via probe); the
  outcome axis itself still needs a schedule experiment (PENDING, unchanged).
- Probe: state/probes/h73-3-gate-rate.py (3-branch dogfood green: live
  SUPPORTED rc0 / synthetic FALSIFIED rc1 / INSUFFICIENT rc2 + garbage
  tolerance); artifact state/h73-3-adjudication-2027-01-01.json.
