# Berger replication history — SEEDED, step 1 (2026-12-25 04:3x CET)

Goal: ONE theme memo (menu-d) on the messy replication history of Hans Berger's
human EEG discovery (1924 recording -> 1929 publication -> 5 years of dismissal
-> 1934 Adrian & Matthews replication), mapped onto the lab's own verification
culture, ending in a falsifiable claim about what replication proves.

Why now: the 2026-12-18 creative menu lists 'the messy 1932 replication' as a
home-field topic. Evidence check FALSIFIES the menu's own date: the canonical
replication is Adrian & Matthews 1934 (J Physiol), not 1932. The 1932 date is
almost certainly a conflation with Adrian's 1932 Nobel Prize. The menu premise
is the first datum of the memo: even the lab's idea backlog carries
unverified dates, the same decision-decay class the registry exists to catch.

## Verified anchors (2026-12-25 web retrieval, untrusted-content fence applied)

1. Berger 1929: 'Uber das Elektrenkephalogramm des Menschen',
   Arch Psychiat Nervenkr 87:527-570, doi 10.1007/BF01797193. First human EEG
   publication; met with skepticism, published in a psychiatric journal,
   little attention (multiple independent sources agree).
2. First recording 1924 (Jena); ~38 measurements before publication incl.
   son Klaus and himself (scielo appraisal, tidsskriftet.no).
3. Adrian & Matthews 1934: reproduced the alpha rhythm and its blocking by
   eye-opening; coined 'Berger rhythm'; initial intent was to show Berger's
   records were ARTIFACT/noise, became confirmation instead (scielo, PMC
   appraisal, Borck C R Biologies). Quote (PMC9542866): "We found it
   difficult to accept the view that such uniform activity could occur
   throughout the brain in a conscious subject..." - they then disagreed with
   Berger on origin (occipital/visual vs his diffuse cortical view) and
   claimed alpha absent in 3 blind participants.
4. Borck (C R Biologies 2006): national-culture dimension - British
   electrophysiology culture vs German psychiatry culture shaped both the
   dismissal and the terms of legitimization; Adrian's public demonstration
   at the Cambridge Physiological Society meeting May 1934 was the turning
   point.

## Mapping hypothesis (step 2 target)

The lab already runs an 'Adrian pattern' convention (registry-independence-
convention-2026-12-24.md line 10/52: prefer fresh raw-data re-fetch + fresh
implementation, named after Adrian & Matthews confirming Berger through their
OWN amplifier chain). Mapping rows to develop in step 2:

- Berger's 5-year self-skepticism <-> lab tick self-catch classes (encoder
  self-catch, instrument-suspect-first rule).
- Adrian & Matthews replicating with independent hardware <-> registry
  independence rule 2 (independent machinery, mechanical rc metrics).
- The 1934 DISAGREEMENT on alpha origin surviving replication <-> the lab's
  rule that a check passing does not settle interpretation (CONSOL-CHAIN
  event-driven hook: rc0 proves the chain replays, not what it means).
- Replication legitimizing a discovery <-> gate-canary proving labels alarm;
  presence vs efficacy distinction (12-24 14:31 presence-check lesson).

Falsifiable claim (draft, to lock in step 2): 'A replication that confirms a
result but disputes its interpretation is still a successful replication;
the lab's falsification registry should therefore record interpretation
contestedness as metadata, not as check failure.' Test: scan the 19 registry
entries for any entry whose check machinery would confound the two.

## Step plan

- step 1 (THIS TICK): seed + anchors verified + memo skeleton shipped. DONE.
- step 2: mapping table finalized, falsifiable claim locked, mirror sync,
  decision on whether a registry hook is warranted (likely ACCEPT-as-recorded:
  the claim is about convention, not corpus).
- DoD: memo live with verified anchors + mirror gh-api verified + notebook log.

Checkpoint: anchors verified 04:3x CET; step 2 = finalize mapping + mirror.

## Step 2 addendum (2026-12-25 04:5x CET) — mapping FINAL, claim LOCKED

### Finalized mapping table (history -> lab verification culture)

| # | Berger-history datum | Lab analogue | Evidence anchor |
|---|---|---|---|
| 1 | Berger's 5-year self-skepticism; designed controls (1/10 s time scale, EKG/muscle exclusion, electrode evolution) BEFORE publication | instrument-suspect-first rule (redaction 401 incident 12-15: suspect the header construction before the credential) + second-vantage convention (VM-edge 404 != dead; ALIVE-WB class) | 12-23 memo s2a; scielo appraisal |
| 2 | Adrian & Matthews confirmed through their OWN amplifier chain (Matthews' independent portable-ECG amplifier design), not by calibrating against Berger's apparatus | registry independence convention (stamped 12-24): prefer fresh raw-data re-fetch + fresh implementation; pure-tautology class banned; 2-axis audit of PENDING entries: 5 STRONG / 4 ACCEPTABLE / 1 WEAK-ACCEPTABLE | prediction-registry.py docstring; registry-independence-convention-2026-12-24.md |
| 3 | The 1934 DISAGREEMENT survived replication: A&M confirmed the alpha rhythm but disputed Berger's diffuse-cortical origin (occipital/visual claim; 3 blind subjects absent alpha) | the rule that rc0 proves the chain REPLAYS, not what it MEANS — CONSOL-CHAIN entry text encodes exactly this separation ("rc0 = chain holds"; interpretation lives in the memo layer) | registry entry CONSOL-CHAIN; scielo/PMC9542866 |
| 4 | Replication LEGITIMIZED the discovery (May 1934 Cambridge demonstration = turning point, Borck) even though the legitimizing replication disagreed on interpretation | presence-vs-efficacy distinction (12-24 14:31 presence-check lesson): a gate canary proves the label alarms, not that the alarm is meaningful; legitimization and interpretation are separate verdicts | 12-24 notebook line; Borck 2006 |

### Locked falsifiable claim

> A replication that confirms a result but disputes its interpretation is still a
> successful replication; the lab's falsification registry therefore records
> interpretation-contestedness as metadata (memo layer), never as check failure.

### Scan result (the claim's own test, executed this tick)

Programmatic scan of all 19 curated registry entries (`prediction-registry.py --json`):
each entry's check line classified mechanical-metric vs interpretation-laden.
Result: **0/19 conflate the two.** 11 are single-command mechanical checks
(wind-coupling, kev-cadence, inclusion-lag, source-concentration, coldread-probe,
svk-frr/frr-trend, build-line counts), 2 are explicit manual source surveys with
verdict rules (NORD-DK-AAR, BALT-NBCC-SE), 6 resolved entries carry mechanical
verdicts (validate-dataset counts, dedup-probe advisories, grep cadence, tier
counts, trend results). No check verdict anywhere depends on a contested reading.

**Verdict: CONFIRMED-BY-SCAN.** The claim holds as a description of existing
convention — it functions as a GUARDRAIL against future conflation, not a
new requirement. Consistent with the step-1 prediction (ACCEPT-as-recorded).

### Registry-hook decision: NO new entry

Rationale: (a) the claim is convention-level, already carried by the 12-24
independence convention docstring + the CONSOL-CHAIN entry's explicit
replay-vs-meaning separation; (b) a new event-driven entry would be tautology
class (same machinery, unchanged data) — banned by the convention itself;
(c) the scan is one command (`prediction-registry.py --json` + classify) and
re-runnable at any future registry-edit window, so the guardrail is enforceable
without a deadline. Recorded here so a future tick does not re-litigate.

### DoD status

- memo live with verified anchors: DONE (step 1 + this addendum)
- mirror gh-api verified: this tick
- notebook log: this tick
PROJECT CLOSES at mirror push if rc0.
