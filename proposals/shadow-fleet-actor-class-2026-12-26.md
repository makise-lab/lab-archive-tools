# Shadow-fleet actor class: vessel-mediated Baltic incidents as a fourth actor role

Date: 2026-12-26 10:1x CET (autonomy tick, menu-b cross-domain synthesis; NEW PROJECT, step 1)
Status: STEP-1 CHECKPOINT — evidence inventory + classification table; step 2 will integrate
with the R1 sidecar typology and the subsea-cable-representation Q3 decision options.
Untrusted-content fence: every claim below traces to LOCAL sources only (lab-notebook.md
research notes 2026-12-16 20:01, 2026-12-17 12:16, 2026-12-18 10:01 + correction 10:02;
proposals/subsea-cable-representation-2026-12-23.md). No web content fetched this tick.

## Goal

One memo classifying every vessel-mediated incident in the local corpus as a distinct actor
class ("vessel" / shadow-fleet agent), and converting that classification into decision
evidence for two pending user-gated lanes:

1. subsea-cable-representation Q3 — approve adding role='vessel' to the R1 sidecar typology
   (one extra enum value, no migration cost);
2. actor-normalization-decision — the R1 sidecar role table currently has attacker / victim /
   observer / vendor classes; vessels are none of these and would be force-fit.

## Step 1 — evidence inventory (all local, all cross-checked against notebook lines)

| # | Vessel | Opacity class | Mechanism | Incident(s) | Adjudicated status | Source line |
|---|--------|---------------|-----------|-------------|--------------------|-------------|
| 1 | Newnew Polar Bear | Chinese-flagged | anchor drag | Oct 2023 Balticconnector gas pipeline (FI-EE) severed | not recorded in corpus | notebook L407 (12-17 12:16) |
| 2 | Yi Peng 3 | Chinese-flagged bulker, Russian crew, fertilizer cargo; departed Ust-Luga | anchor drag ~160 km along seabed | Nov 17-18 2024 C-Lion1 + BCS East-West Interlink cut within hours ~100 km apart | investigation concluded drag; DE/SE/FI/DK boarded vessel Dec 21 2024 after month-long standoff; Swedish probe (Gotland link) closed as ACCIDENT 2025-10 per correction note | notebook L407, L605, L606 |
| 3 | Eagle S | SHADOW-FLEET oil tanker (Cook Islands flag, Indian management) | anchor drag ~90 km across Gulf of Finland | Dec 25 2024: EstLink 2 (650 MW DC) + 4 telecom cables incl. C-Lion1 again; Estonia spot >2x (EUR 75.5->184/MWh); C-Lion1 down 12 days | Helsinki District Court R 706/12270, 2025-10-03: 3 crew convicted aggravated criminal mischief (anchor securing failed; ship continued under power) | notebook L605, L606 |
| 4 | 'Bjor nlas' (name as transcribed in corpus) | ordinary merchant (2 of 3 anchor-securing mechanisms nonfunctional) | anchor + chain released in storm, vessel slowed and yawed onto cable | Jan 26 2025 Ventspils(LV)-Gotland cable cut | Swedish Prosecution Authority (National Security Unit) closed 2025-10 as ACCIDENT; handed to Latvia spring 2025 | notebook L318 (12-16 20:01) |

Context anchors (same local sources): ~150 subsea cable faults annually worldwide,
overwhelmingly accidental (anchor drag, fishing trawls — ISOC Pulse 2024-11-22, cited at
L318); ~11 Baltic cables damaged since late 2023 per European officials, though several
intelligence services judge most damage accidental rather than state-directed (L407);
EU earmarked ~EUR 1B for cable surveillance + emergency repair vessel fleet (L407).

## Step-1 finding (classification, not yet integrated)

All four vessels share ONE mechanism (unsecured/dragging anchor) and ONE geography
(Baltic approaches). What separates them is NOT mechanism but two orthogonal dimensions:

- **Intent adjudication**: convicted (Eagle S) vs investigated-alleged (Yi Peng 3) vs
  closed-accident (Bjor nlas, Gotland link) vs unadjudicated (Newnew Polar Bear).
- **Vessel opacity class**: shadow-fleet (Eagle S: flag-hopping + opaque management) vs
  identifiable merchant (others). Opacity is the shadow-fleet signature; it correlates with
  neither intent nor mechanism in this corpus (n=4, so correlation is not claimable — the
  dimension structure is the claim).

Consequence for the actor-taxonomy lanes: vessels are a FOURTH role class distinct from
attacker / victim / observer / vendor. A vessel can be (a) the damaging agent without
adversarial intent (accident class), (b) the suspected agent (hybrid class), or (c) merely
the platform on which an incident occurred. Forcing vessels into 'attacker' (as the
sabotage headlines invite) overstates intent; forcing them into 'victim' inverts the
causality. This is decision-relevant evidence for Q3 (role='vessel' enum) and for the R1
sidecar recommendation.

## Falsifiable claims (drafted at step 1; pinned at step 2)

- HC-1 (draft): if the corpus later gains a vessel-mediated incident whose mechanism is NOT
  anchor drag (e.g. trawl gear, dredging, deliberate cutting), the 'one mechanism, four
  vessels' inventory is falsified as complete-for-Baltic-2023+ — re-census required.
- HC-2 (draft): if role='vessel' is approved for the sidecar and a future digest record's
  actors field names a vessel, the R1 join must classify it; a vessel classified as
  attacker/victim/observer/vendor by the sidecar falsifies the four-role finding.

## Next step (step 2, next tick)

Integrate with actor-roles-draft-2026-12-23.json typology + subsea Q3 decision text; pin
hooks HC-1/HC-2; append cross-ref addenda to subsea-cable-representation + actor-normalization
threads (append-only); mirror sync + report.

## Definition of done

Memo complete with integrated decision evidence for Q3/R1; hooks pinned; cross-refs added
append-only; mirror gh-api verified; notebook logged.