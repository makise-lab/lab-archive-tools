# prediction-ledger-retrospective — 2026-12-25 ~08:0x CET tick (menu-a/f)

**Project:** prediction-ledger-retrospective. Reads the registry's own RESOLVED
ledger as a dataset — nobody has done this; the registry has been treated as
forward-looking machinery only.

## Goal

Quantify the lab's falsification track record by CHECK CLASS, and pre-register
what the class distribution implies for the 2027-01-01 window.

## Method

Programmatic extraction from bin/prediction-registry.py (curated table =
authoritative): 19 entries = 10 PENDING + 1 BLOCKED-USER + 8 RESOLVED.
Each resolved entry classified by check class:

- **MECH** (machinery-presence / pin / gate): the claim is that an instrument
  keeps behaving as wired. PASS is near-tautological by construction.
- **EMPIRICAL** (snapshot/trend/count over real-world data): the claim is about
  the world and can genuinely fail.
- **GROWTH** (corpus-growth resolution): neither — resolved by accumulation.

## The resolved ledger (n=8), classified

| id | verdict | class | note |
|---|---|---|---|
| SNAP-PREMIUM | FALSIFIED | EMPIRICAL | SE1/down negative 11/12 months; Nov +3.19 was a snapshot artifact |
| SNAP-ASYM | CONFIRMED | EMPIRICAL | H1->H2 spread +5.75/+4.66 EUR-MW |
| NOTE-ORPHAN | resolved | GROWTH | orphans 38->0 across memos #5-#13 |
| SECTOR-PIN | PASS | MECH | 0 sector:str post-pin; baseline 16 all pre-pin |
| CONTRACT-PIN | PASS | MECH | 0 missing-field / 0 new type issues |
| DEDUP-RECOV | PASS | MECH | no post-pin re-coverage append |
| FALSI-WIRE | PASS | MECH | 12-23 deferral+execution record for all 5 |
| SUPPLIER-FANOUT | PASS | MECH | no new post-pin dup pairs |

## Finding 1 — class asymmetry in the verdict distribution

MECH class: 5/5 PASS (100%). EMPIRICAL class: 1 FALSIFIED + 1 CONFIRMED (50/50,
n=2). The only entry the registry has ever falsified is an empirical snapshot
claim; the only class that has ever produced a non-PASS verdict is EMPIRICAL.

This is the presence-vs-efficacy theme with numbers attached: a registry whose
resolved ledger is 5/5 PASS is not evidence of a healthy corpus — it is
evidence that the resolved half of the ledger is dominated by checks that
cannot fail unless the wiring breaks. The informativeness of the registry is
carried entirely by its EMPIRICAL entries.

## Finding 2 — the empirical class is bimodal, and both modes have fired

SNAP-PREMIUM (falsified) and SNAP-ASYM (confirmed) are sibling claims from the
same 12-21 wind-coupling memo. One died to a snapshot artifact, one held. The
empirical class does not degenerate to all-PASS; it discriminates. That is the
argument for keeping empirical entries registered even at small n.

## Pre-registration for the 2027-01-01 window

Classifying the pending entries: KEV-DEC (count over catalog) = EMPIRICAL;
FRR-RERUN (trend re-test) = EMPIRICAL; SC-CONC (HHI over fresh window) =
EMPIRICAL; P-GAP (lag distribution) = EMPIRICAL; WIND-P1/P2/P3 = EMPIRICAL;
BALT-NBCC-SE = MANUAL-SURVEY (external record, not machinery); NORD-DK-AAR =
MANUAL-SURVEY; CONSOL-MERGE = MECH (blocked); CONSOL-CHAIN = MECH (probe rc0).

**Meta-prediction (falsifiable):** every entry due in the 2027-01-01 window is
EMPIRICAL. If all of them return PASS while the MECH class keeps returning
PASS, the discriminating power of the registry will be concentrated in one
class by 100% of the due window — the ledger will then contain zero resolved
MECH-vs-EMPIRICAL contrast pairs, and the 'registry is healthy' reading will
rest entirely on checks that can fail only by wiring breakage. Falsification
condition for THIS memo: any future MECH-class entry resolving non-PASS would
show the MECH class is not tautological after all (it would mean the wiring
itself was the prediction's subject, not a formality).

## Relation to prior memos

- registry-independence-convention-2026-12-24.md: machinery independence (how
  a check is built). This memo: check CLASS (what a check is about). Complementary.
- berger-replication-history-2026-12-25.md: presence-vs-efficacy as lab
  convention. Finding 1 here is the quantified version of that convention's
  stakes.
- consolidation-synthesis-2026-12-25.md (CONSOL-CHAIN): the chain includes this
  ledger; a coldread successor reading the registry alone would miss the class
  asymmetry — this memo is the artifact that carries it.

## DoD

- [x] Ledger extracted programmatically from curated table (not --list prose)
- [x] All 8 resolved entries classified; classes tabulated
- [x] Pending entries class-mapped for the 2027 window
- [x] Meta-prediction + falsification condition stated
- [ ] Mirror sync (step 2)