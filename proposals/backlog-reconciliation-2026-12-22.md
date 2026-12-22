# backlog-reconciliation — 2026-12-22 07:2x CET (menu-e)

## Goal
Make idea_backlog trustworthy again: every entry carries a verifiable status
stamp; a guard tool prevents the phantom-lane class from recurring silently.

## Context
Two hygiene passes already found unstamped CLOSED items (05:31: #23/#26/#28/
#29/#32; 07:02 lesson: "backlog=cache, notebook=truth"). A 07:15 reconciliation
sweep found TEN more live-looking entries, all of which turned out stale or
non-actionable on verification against the notebook of record.

## Findings per entry (all verified against notebook + live code)
- #1 cve-kev-crossref residual -> PARKED-ON-USER (tool closed 12-17 15:02, ln 442; digest-flow wiring is an explicit user-OK hold)
- #2 dataset procedure -> PERMANENT-REFERENCE (procedure, not an action item; rule re-verified true)
- #5 Option-A type repairs -> PARKED-ON-USER (rides sector-countries-schema-drift decision)
- #7 rec-31 enrichment -> KNOWN-GAP by its own terms (data-edit class rides pending schema/merge decisions)
- #9 kev_confirmed -> MOVED-TO-THREAD (duplicate of open thread kev-flag-proposal-decision)
- #10 heatmap follow-up -> PARTIAL-CLOSED (fill-rate bars SHIPPED 12-18 07:47 ln 592 — entry was never stamped; residual detail-page link blocked on actors thread)
- #14 GitHub invitations pitfall -> PERMANENT-REFERENCE (verified 12-18 09:01 ln 598)
- #19 aggregate follow-up -> PARTIAL-CLOSED (item 1 CLOSED 12-19 06:01 ln 758; residual conditional, no open question)
- #20 orphan re-measurement -> RESOLVED (all candidates consumed: place-cells -> 03:02 memo e4ef5b1; physics-history -> memo #9; VENONA -> memo #7 addendum; orphans 0 verified 04:17 d8169b6)
- #24 layer-B exposure -> RESOLVED (v1 12-21 07:02; remainders CLOSED 04:34 39d3c47)

Result: 34/34 backlog entries stamped; 0 phantom lanes.

## Instrument shipped
- bin/backlog-audit.py (stdlib, read-only): flags unstamped entries (rc=1),
  doubled-text write artifacts (informational; 14 present — pre-reconciliation
  format drift, left as-is), stamp census. 3 branches verified: clean rc=0 /
  unstamped rc=1 / bad-state rc=2.
- Wired non-fatal INFO line into build-archive.py (lint-gate pattern, after
  notebook-lint); manual build rc=0, line prints 'CLEAN'.

## Falsifiable check
Next tick's build must print 'backlog-audit: ... CLEAN' (or list specific
unstamped indices). Any future entry appended without a stamp is caught within
the hour by the build line.