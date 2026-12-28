# Actor-roster re-classification at n=166: drift rate stable at 83.6%, composition shifted to role contamination

Date: 2026-12-28 ~17:0x CET. Project: decision-thread-freshness step-2.
Feeds open thread: actor-normalization-decision (the 12-19 UPDATE cited 18
strings / 83%; this re-derives the figure on the live 166-record corpus).
Instrument inputs: bin/incident-profile.py mechanical pass (A/B/D/E, priority
B > A > D > E) + semantic C-adjudication per record title/sector/summary.
Machine-readable table: state/actor-roster-reclass-2026-12-28.json (coverage
asserted: 73/73 live strings, 0 missing, 0 extra).

## Headline

- 73 distinct actor strings, 91 mentions (corpus grew 18->73 strings, 68->166
  records since the 12-19 classification).
- Drift (A+B+C+D) = **61/73 = 83.6%** vs baseline 15/18 = 83.3%. The rate is
  STABLE across a 2.4x corpus growth — drift is a structural property of the
  field, not a backlog that drains as the corpus matures.
- Composition shift is the real finding: at n=18, class C (role contamination)
  was 3 strings; now C = 40 strings (24 C-victim + 16 C-vendor) = 66% of all
  drifted strings. The actors field's dominant disease is no longer surface
  variants (A+B = 13) but non-attackers sitting in the field — consistent with
  and now quantified at scale vs the 12-23 census (24/38 non-attackers) and
  the 12-26 drift memo (beta ~ 1.0, no saturation).

## Class counts (priority B > A > C > D > E applied)

| Class | Count | Share |
|---|---|---|
| B embedded annotation | 9 | 12.3% |
| A family surface variants | 4 | 5.5% |
| C-victim (breached/affected org) | 24 | 32.9% |
| C-vendor (vuln-subject / delivery vendor) | 16 | 21.9% |
| D institution/observer/regulator | 8 | 11.0% |
| E clean attacker name | 12 | 16.4% |

Only 12 of 73 strings (16%) name a clean canonical attacker. The 12-23
census ratio (14/38 attackers = 37%) HALVED as the corpus grew — the
non-attacker share worsened with scale.

## Mechanical-tool defects found during adjudication (fix candidates)

1. Substring FP: 'Brain Cipher' classified A because core('INC')='inc' is a
   substring of 'braincipher'. Whole-word or token-boundary matching needed.
2. Order dependence: 'ARTEX' escaped class A because the set-iteration order
   let the longer Artex variants get consumed by B before the A pass ran;
   PYTHONHASHSEED-dependent result. The 12-19 memo's ARTEX-family-as-A
   assignment is restored semantically.
3. Class C is invisible to the tool by design (semantic, documented) — the
   83% figure is only reachable with a manual pass. If this census is to
   recur (step 3), the C-adjudication needs a sidecar table (R1 pattern),
   not regex.

## Decision linkage

The R1 sidecar (actor-role-typology-brief recommendation) now has its scale
argument: an in-record normalization (D1-class) would have to touch the role
of 40 strings retroactively; a sidecar role table encodes the roles once and
leaves the append-only records intact. The descriptor field target shape
(role + status + window) is unchanged; the role vocabulary should be the
five-class taxonomy above (attacker / victim / vendor / observer-institution
/ clean-unnamed).

Flags carried: Azur (probable attacker, verify before canonicalizing),
LeaderboardCoup (campaign name, not a persistent actor).

No data was modified. Reproducible: state json is generated from the live
corpus; the semantic table is the adjudication of record.