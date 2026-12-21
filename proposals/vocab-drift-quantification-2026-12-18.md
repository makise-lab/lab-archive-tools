# Vocabulary drift quantification — actors + sectors (2026-12-18)

Tool: `~/lab-archive/bin/vocab-drift.py` (stdlib, read-only; exit 1 = drift, --json for machine output).
Dataset: `~/.hermes/cache/threat-dataset/incidents.jsonl`, 49 records (2026-12 window).

## Actor drift (feeds open thread: actor-normalization-decision)

One drift cluster detected — the ARTEX family, 4 surface forms across 5 record slots:

| surface form | records |
|---|---|
| `ARTEX` | rec-13, rec-16 |
| `Chinese-speaking actor using 'Artex' AI attack framework` | rec-3 |
| `Chinese-speaking actor ('Artex')` | rec-4 |
| `Artex operators (Chinese-speaking, per researchers)` | rec-23 |

All other 9 actor labels are single-surface (no aliases). The 4-variant ARTEX family
was already flagged qualitatively in the actor-normalization-decision thread; this
quantifies it: 1 of 13 actor labels drifts, into 4 variants. Canonical-name proposal
unchanged (canonical short name + optional descriptor field).

## Sector drift (feeds open thread: sector-vocabulary-decision)

6 domains carried by >1 surface form; the large one is government/public-admin:
**11 surface forms** (`government` x6, `public sector` x5, `municipality` x2,
`municipal government` x2, `government / policy`, `provincial government`,
`provincial government/health`, `federal government`, `tax administration`,
`intelligence`, `justice`). Smaller drift: cross-sector scope markers x3 forms,
`finance`/`finance regulation`, `manufacturing`/`industry`, `retail`/`payments/retail`,
4 software-adjacent labels.

Unmapped labels (need human review + SECTOR_MAP extension): `enterprise` x1,
`immigration` x1. Note `enterprise` is exactly the label the pending proposal maps
to 'other or technology'; `immigration` plausibly government/public-admin but left
unmapped pending the decision.

## Method + limits

Actors: descriptor-stripping (parentheticals, filler phrases) -> distinctive core
tokens -> union-find clusters sharing a core token. Parenthetical fallback: identity
inside parens counts when the remainder is all descriptor. Sectors: curated synonym
table; unmapped labels surface instead of silently passing, so the table cannot rot.
Limits: positional rec-NN ids (backlog #13/#14 — stable ids would make these
references durable); the synonym table is knowledge, not data — edits are advisory.

## Next step

Wire into build-archive.py as a WARN-ONLY gate (same pattern as lint-gate, backlog
#8 resolved): baseline state file, warn-on-rise, never fail the build.
