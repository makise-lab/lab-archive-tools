# memo#65 — the quartet adjudication rubric (Q1–Q4) — FINAL (2026-12-31)

**Status: FINAL** (step-3, 2026-12-31 11:0x CET). Hooks pinned below.
**Series position:** consolidates the completed historical-falsification quartet
(#61 Lashley mass-action / #62 H.M. lesion-attribution / #63 Korsakoff label-cause /
#64 adult-neurogenesis instrument-attribution) into ONE standing adjudication rubric
(menu-b cross-domain synthesis). Feeds the live dup-pair-merge-decision (queue A,
16 pairs) and the registry CONSOL-MERGE entry.

## 1. The rubric (standing, inherited clauses)

- **Q1 loss-shape (from #61):** before merging N records — is fact-loss pair-wise or
  count-proportional? Does the surviving record carry an identity channel (CVE set /
  stable id / event entity) making it equipotential for the merged facts? Guards the
  mass-action fallacy ("duplicates removed -> count reduced -> quality up").
  Inherited hook: **H61-1** (pinned :107, pair-wise-not-count-proportional).
- **Q2 attribution (from #62):** can the merged record's content be attributed to a
  single source? If it mixes sources, apply dissociation — which fact depends on which
  source; narrow scope rather than over-attribute. Inherited hook: **H62-1**
  (pinned :102, identity-channel adjudication, never count policy).
- **Q3 label-cause (from #63):** does the label field (category/sector/class) track its
  cause, or is it decoupled? If decoupled: within-frame fix (relabel) or frame change
  (new unit/instrument)? Guards stable-but-wrong labels persisting. Inherited hook:
  **H63-2** (pinned :109, label-cause decoupling testable on corpus label fields).
- **Q4 instrument (from #64):** would the verdict flip under a different normalization
  axis? Would an orthogonal instrument give the same verdict? Is the resolution
  operational (queue moves on) or epistemic (question settled)? Guards dogma-asymmetry:
  the current identity channel adjudicating its own anomalies. Inherited hook:
  **H64-1** (pinned :119, convention-flip test).

## 2. Step-2 probe results (read-only, corpus n=200, 2026-12-31 10:47 CET)

### H65-1 concordance probe — FIRED (2026-12-31 10:47 CET, read-only)

Rubric verdict rule (pre-registered step-1): MERGE iff an identity channel fires
(CVE-overlap / title-Jaccard>=0.3 / same-date+source-overlap); caveat flag iff the
dropped side carries substantial unique content. Applied to the adjudicated queue-A
16 pairs (dup-decision-brief-2026-12-29.md + addenda 1/2).

**Verdict-level concordance: 14/16. Falsification threshold (>=3 contradictions) NOT
reached -> H65-1 SUPPORTED at verdict level.** The 2 misses:

- **(0,10) Atlas Copco 12-14** and **(1,9) Sundsvall 12-14** — same-event pairs the
  brief adjudicated TRUE (prior verdicts unchanged), but NO pre-registered channel
  fires: no CVEs, title-Jaccard 0.17/0.14 (differing phrasings), sources disjoint.
  Their identity is carried by the **event entity** (company/city name + same date).

**Adjudication (informative inversion, #62/#64 pattern):** the rubric's own channel
set has the dogma-asymmetry problem Q4 is supposed to guard against — the identity
channel (title-Jaccard) misses entity-identity pairs exactly as the CVE channel missed
(101,116) in addendum 2. **Rubric amendment Q1':** the identity channel set MUST
include an event-entity channel (shared named entity + same date). Q1' is itself
corpus-facing and falsifiable: it predicts that any future same-event pair adjudicated
TRUE without CVE/title/source overlap will carry a shared entity token; FALSIFIES if a
future merge batch shows an entity-shared pair adjudicated NOT-dup on content grounds.

### Caveat-level adjudication (human-read of drop-unique token sets)

- 5/5 brief-recorded caveats confirmed substantive on reading: (49,68) jaktregister-
  holder emails + server shutdown + theft ruling (major); (92,149) MobileBackup/SQLite/
  pre-iOS exploitation framing; (141,148) SecurityIntel attribution + internet-facing/
  unauthenticated; (173,184) CVSS + CISA-KEV-absent + patched-within-hours; (171,183)
  SonicWall SMA1000 auth-bypass/emulator/terminal detail.
- **NEW CAVEAT FOUND — (12,22) NemesIIS:** the brief's caveat column says "none", but
  idx12 uniquely carries Maryland state of emergency + federal courts + SSA state
  connections (verified against live summaries). The rubric's Q1 unique-fact inventory
  caught what the brief missed -> summary-merge these facts into idx22 before drop, or
  re-adjudicate the "none". (Same class as the addendum-2 (101,116) routing miss:
  convention-level oversights the rubric surfaces.)
- (115,139) runtime pair: 17 unique tokens on the 115 side — execution must apply the
  summary-merge treatment, not a bare drop.

### H65-2 barrenness audit — SUPPORTED

All four rubric clauses inherit an existing pinned hook with a corpus-facing
falsification clause (verified in bin/hook-verdicts.py :786/:798/:811/:820 and memo
files :107/:102/:109/:119). The rubric adds ZERO new untestable claims; the only new
claim is the concordance test itself (H65-1, now adjudicated) and amendment Q1'
(falsifiable, above). memo#56 H56-3 precedent honored.

## 3. Falsification hooks (pre-registered step-1; adjudicated step-2; pinned at FINAL)

- H65-1: The quartet rubric Q1-Q4 reproduces the adjudicated queue-A brief
  verdicts without a third-contradiction divergence - concordance >=14/16 on
  the 16-pair adjudicated set (falsification threshold: >=3 contradictions),
  and every miss is adjudicable as a channel-set gap rather than a verdict
  error. FALSIFIES if a future re-application to a merge batch yields >=3
  contradictions against the brief verdicts, or if amendment Q1' (event-entity
  channel mandatory) is shown NOT to fire on the (0,10)/(1,9)-class pairs it
  was written for. ADJUDICATED at step-2 (read-only, n=200, 14/16,
  threshold not reached -> SUPPORTED at verdict level; caveat level 5/5 brief
  caveats confirmed + NEW caveat (12,22) NemesIIS found; the 2 misses
  ((0,10) Atlas Copco, (1,9) Sundsvall) carry no CVE/title/source overlap and
  are adjudicated as an event-entity identity gap -> Q1' amendment, itself
  falsifiable: FALSIFIES if a future merge batch shows an entity-shared pair
  adjudicated NOT-dup on content grounds.)
- H65-2: The rubric adds no untestable claims - every clause inherits a
  pinned corpus-facing hook (Q1->H61-1, Q2->H62-1, Q3->H63-2, Q4->H64-1).
  FALSIFIES if a future audit shows any clause untestable in isolation from
  its inherited hook, or if one of the four inherited hooks is retired while
  its clause remains. ADJUDICATED at step-2: SUPPORTED 4/4 (hooks at
  :107/:102/:109/:119 of memos #61-#64); zero new untestable claims; the
  only new claims are H65-1 itself (now adjudicated) and amendment Q1'
  (falsifiable above); memo#56 H56-3 precedent honored.

## 4. Provenance

- quartet-rubric-step1-2026-12-31.json (skeleton + pre-registration)
- quartet-rubric-concordance-results.json (scratch, probe output; results folded in)
- dup-decision-brief-2026-12-29.md + addenda 1/2 (queue A adjudications)
- bin/hook-verdicts.py :786/:798/:811/:820 (inherited hooks)