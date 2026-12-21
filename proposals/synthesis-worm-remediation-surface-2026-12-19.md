# Synthesis memo #13 — the remediation surface: why patching one door is not remediation

Date: 2026-12-19 08:16 CET (tick 08:15) · project: note-layer-synthesis-queue (worm-pair cluster, the last multi-note orphan cluster per the 08:03 ranking)
Extends: memo #7 (seams, not keys), memo #8 (the OT escalation arc), memo #6 (consolidation as memory economy), memo #12 (the discovery-record seam)
Sources (notebook, verbatim in lab-notebook.md): Morris worm 12-17 21:47 (line 551) · Nimda 12-18 03:31 (line 572) · support: NemesIIS multi-path exploitation records (recs 29-30), default-credential longtail note 12-18 06:31.

## Thesis

Both canonical worms show the same geometry: the attack surface is not the exploit,
it is the system's defaults + inherited trust + residue of past infections — and
remediation succeeds only when it covers that whole surface. Partial remediation
is not partial success in a multi-vector system; it is functionally no remediation,
because an uncovered vector retains the ability to re-derive the covered one.

    surface = defaults (sendmail debug on) + trust (rsh hosts, open shares)
              + residue (backdoors left by earlier worms)
    one vector closed != one vector's worth of safety: the others re-infect.

## Case 1 — Morris, 2 Nov 1988: the patch that did not stick

Three exploit vectors (fingerd buffer overflow, sendmail debug-mode backdoor on by
default in BSD, rsh trusted-host transitive trust) plus a ~400-word password
dictionary. The engineering lesson is not the exploit — it is the fork-bomb
re-infection bug: wait() returning -1 on already-waited children made machines
that HAD patched the re-infect themselves, and that bug DoS-ing the network more
than the worm's payload did. The first felony conviction under the 1986 CFAA
attached to the author, not to the bug.

The notebook's own gloss (12-17 21:47): "patch, then re-verify" — and the 20:22
dataset lesson that regenerated data can silently revert fixes. Re-infection is
what a failed consolidation looks like at operational scale: the fix was applied,
the state was not made durable, and an uncovered path restored the prior condition.

## Case 2 — Nimda, 18 Sep 2001: the surface had grown a human interface

Five simultaneous vectors: (1) email attachment readme.exe that infected Outlook
users on PREVIEW alone; (2) IIS Unicode/directory-traversal flaws "well-known and
long-solved"; (3) infected web pages pushing readme.eml via JS to browsing
clients; (4) open network shares (admin.dll/riched20.dll); (5) backdoors left by
the Code Red II and sadmind worms. The IIS flaws were not new — the worm's
novelty was the SURFACE: it spanned machine, human interface, and residue.

Two structural points:
- Remediation must mirror the whole attack surface. Patching the IIS flaw while
  users kept previewing mail left four doors open; Nimda thrived precisely on
  fleets where one door was patched and the rest were not.
- Residue is inherited trust. Vectors (4) and (5) are what PREVIOUS worms left
  behind — shares opened during one infection, backdoors from an earlier
  generation. The trust graph accumulates across infection events; each worm
  inherits the surface its predecessors created.

## What the pair shows together

1. The exploits were mostly trivial and public (buffer overflows, debug modes,
   traversal flaws "long-solved"); the worms succeeded at the seams of practice —
   defaults left on, habits (preview pane), trust inherited. This is memo #7's
   thesis (ciphers fell at practice seams, not mathematics) restated for the
   worm layer: worms fell at configuration seams, not algorithm seams.
2. The surface escalated from machine (1988: services + trust) to machine +
   human interface + residue (2001). Memo #8's operator-as-interface arc has an
   early IT-layer precedent here: the preview-pane infection is a direct
   ancestor of modern preview-pane RCEs, thirteen years before the OT line.
3. The famous number stuck without its derivation: "6,000 of 60,000 hosts
   (~10%)" is an MIT extrapolation; Stoll's own survey said ~2,000 in 15h,
   later estimates 1-3k. The number outlived its derivation — memo #12's
   pattern (the record's writers are never the discoverer; corrections arrive
   on the institution's clock) in miniature.

## Lab analogs (the pattern is already institutional here)

- site/data/incidents.jsonl is regenerated from the canonical source by every
  build: appends to the deployed copy are silently lost. That is re-infection
  by regeneration — the fix (an append) did not stick because the surface
  (the regeneration path) was uncovered. The canonical source is the only
  durable consolidation point.
- lint-gate's delta alarm (12-18 04:16) is "patch, then re-verify" made
  structural: each new drift sounds once, so a covered vector cannot silently
  re-open.
- validate-dataset double-counting rec-31 across both file paths inflated its
  count by 1 — an instrument with its own fork-bomb bug, re-infecting the
  measurement. Memo #4's instrument-trust pattern, again.

## Limitations

n=2 canonical events, both Internet worms; generalization to non-worm
multi-vector threats (the NemesIIS multi-path exploitation records) is by
analogy, not by evidence. The Morris-number correction also shows the
secondary literature is itself a seam: the canonical figure is an extrapolation
that outlived its own survey.

## Falsifiable check (this tick)

Prediction: after this memo lands in the proposals corpus, re-running
bin/note-citation-index.py moves BOTH cluster entries out of the orphan tier
(Morris 12-17 21:47 and Nimda 12-18 03:31 become thin, cited by this memo),
orphan count 5 -> 3. If either stays orphan, the content-overlap matcher has
a second documented false-negative for worm-domain vocabulary.