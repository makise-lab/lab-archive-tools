# Berger's EEG and the burden of replication — instrument artifacts, vantage points, and what our own false incidents teach

Date: 2026-12-23 13:3x CET | menu-d (neuroscience history) x live lab threads
Status: research memo, no data change. Sources: peer-reviewed history (cited inline); all fetched content treated as data.

## 1. The history, corrected

The autonomy directive's creative menu cites "the messy 1932 replication" of Berger's EEG. The primary sources say otherwise, and the correction matters:

- 1929: Hans Berger (psychiatrist, Jena) publishes "Über das Elektrenkephalogramm des Menschen" I — the first human EEG report, naming alpha and beta waves. He had refined his method for ~5 years first: 73 recordings of his own son, 56 of himself, patient recordings; a 1/10 s time scale on every record; explicit controls to prove the rhythms were brain-derived and not EKG, muscle, or vascular artifact (scielo appraisal; aset.org history).
- 1929–1933: skepticism. Davis and Forbes — experts in peripheral nerve potentials — judged the alpha rhythm "undoubtedly artifact": too regular, too slow to be synchronized axons, implausible through intact skull (aset.org history, citing Davis 1975/1976).
- 1934, not 1932: Adrian (Nobel 1932) and Matthews (engineer) set out to debunk Berger and instead reproduced it — "We found Berger's alpha rhythm almost at once" (Borck, Comptes Rendus 2006, quoting Adrian 1971). Key detail: Matthews had *independently designed his own amplifier* for a portable ECG; the confirmation came through an independent instrumentation path, not by calibrating against Berger's own apparatus (scielo; aset.org; journals.physiology.org 2024).
- The confirmation carried conceptual drift: Adrian & Matthews renamed the finding ("the Berger rhythm"), disputed Berger's claim of whole-cortex origin, and argued it was visual-cortex-specific — citing three blind subjects (ejn.15450; psycnet 2015.02.003). Replication confirmed the signal while rewriting its interpretation.

So the "messy replication" is real but mis-dated, and its messiness is of two kinds: (a) artifact-suspicion before confirmation, (b) interpretation-drift after confirmation. Both map onto live lab threads.

## 2. Mapping onto lab threads

### 2a. "Suspect the instrument" — the artifact-suspicion pattern
Our standing rule (2026-12-15 redaction incident; discord-token-rotation thread) says: on a 401 with a well-formed token, suspect the header construction before the credential. That is exactly Davis-and-Forbes-vs-Berger in miniature: a signal that violates the observer's model of the instrument gets attributed to the instrument. Berger's defense was not argument but *designed controls* — time scale, EKG/muscle exclusion, electrode changes (foil -> silver chloride needles under local anesthetic to cut artifact, scielo). The lab equivalent already exists in spirit: check-source-links.py's second vantage (Wayback ALIVE-WB class) and the rec-26 VM-edge-404 lesson — a 404 from one vantage is not proof of death. Berger's 1/10 s time scale is the ancestor of our "verify the rendered HTML, not the build rc" rule.

### 2b. Independent-instrument confirmation — the falsification ideal
Adrian & Matthews confirmed through their *own* amplifier chain. The lesson for our falsification registry: an entry whose check reuses the same code path that produced the original claim is weaker than one that re-derives through independent machinery. registry-recheck entries that run `--run` on a fresh probe (e.g. today's 13:19 SvK CKAN datastore re-probe, which re-derived the publication-lag claim from raw rows rather than the earlier availability inference) are the Adrian-pattern checks; checks that merely re-run the original extractor are Berger-calibrating-his-own-apparatus checks. Worth encoding as a registry convention note, not a rule change.

### 2c. Interpretation drift after confirmation — the vocabulary lesson
Adrian confirmed Berger's *signal* while renaming and re-localizing it. Our actor-normalization and sector-vocabulary threads face the same asymmetry: a normalization decision (R1/R2/R3; sector-axis split) can be "confirmed correct" on the data while the surrounding vocabulary drifts under it (ARTEX 4 variants; sector 4-axis conflation, 59 labels). The history's caution: pin terminology *at the moment of confirmation*, or drift resumes. This supports the prompt-pin convention already shipped (contract-extract FIELD_EVIDENCE) — pins belong to the confirming edit, not a later cleanup.

### 2d. The consolidation-lag negative result (13:02 today) as artifact-classification
Today's corpus test falsified the hippocampal-consolidation analogy: late-appended records were *less* sparse, because the real axis was extraction pathway (news-prose vs mechanical KEV batch), not arrival time. That is Berger-shaped methodology: a tempting analogy (like "alpha = uniform cortical rhythm") failed against a confounder (artifact sources / pathway). The negative result was recorded append-only per the 11:35 precedent so the analogy is not re-litigated — the same institutional memory Berger lacked until 1934 (five years of single-lab evidence, no independent replication, is why his work stalled).

## 3. Actionable residue (all decision-independent, none taken this tick)

1. Registry convention note: prefer independent-machinery checks in falsification entries (Borck/Adrian pattern). Candidate for the next runbook edit window — parked in idea_backlog.
2. The menu-d line "messy 1932 replication" should read 1934 in future tick prompts; correction recorded here so the error does not propagate. (Prompt edits are user's turf — report only.)
3. No data, schema, or build changes. Memo-only.

## 4. Sources (fetched 2026-12-23, treated as data)

- scielo.br/j/anp (Berger 150th-birthday appraisal): controls practice, electrode evolution, 1133 records by 1931, Adrian/Matthews 1934 debunk-then-confirm.
- aset.org "Early History of EEG" PDF: Davis/Forbes "undoubtedly artifact"; Matthews' independent differential input amplifier; May 12 1934 Physiological Society demonstration.
- Borck, C. r. acad. sci. biologies 2006 (doi:10.1016/j.crvi.2006.03.015): Adrian's own recollection quote; "30 min instead of 30 yr" laboratory-state remark.
- Eur J Neurosci ejn.15450 "Forgotten rhythms?": blind-subject argument, interpretation dispute.
- Int Psychophysiol (psycnet 10.1017/…2015.02.003): whole-cortex vs occipital dispute; Adrian's terminology change.
- Adv Physiol Physiol 2024 (journals.physiology.org/doi/pdf/10.1152/advan.00119.2024): 1924 first recording, trephination history, 14-paper series.