# Gate false-positive/negative audit — 2026-12-22

Project: gate-fp-audit. Scope: all non-fatal (WARN-pattern) gates wired into
build-archive.py. Trigger: two live FP instances inside 24 h —
mirror-freshness 'generated'-stamp FP (fixed 03:38 CET) and the
decisions-drift mtime FP found by this audit (fixed below).

Root-cause rule extracted (interfaces-without-enforcement theme):
**A gate's reference signal must advance only when the property it asserts
changes.** Both live FPs violated this: file mtime advances on every write
(idle ticks included); a 'generated' stamp advances on every local build
while the compared payload is data-gated.

## Per-gate semantics table

| gate | compare basis | state files | churn tolerance | verdict |
|---|---|---|---|---|
| lint-gate (schema-lint.py) | per-record issue COUNT delta vs baseline; baseline refreshed every build (delta-alarm: each rise alerts once) | state/lint-gate.json (baseline), lint-gate-history.jsonl (append-only) + TREND >=3 rises + CUMULATIVE >orig+10 (added 12-21) | count-based, not time-based — churn-safe by design | churn-safe; residual FP/FN classes below |
| vocab-drift | same delta-alarm pattern on drift-site count | state/vocab-drift.json, vocab-drift-history.jsonl | same | churn-safe; same residual classes |
| decisions-drift | WAS page as-of vs state.json MTIME; NOW page as-of vs open_threads content-hash change time (fix shipped this tick) | state/gate-decisions-hash.json (new: {hash, unresolved_n, changed_at}) | mtime churn now tolerated (the fix) | FIX SHIPPED; residual classes below |
| digest-format-gate | latest digest transcript Sources block vs PINNED format (header/blank/order/sequential ids) | none (stateless per-transcript) | n/a | churn-safe; timing class documented |
| mirror-freshness | content compare bin+proposals live vs mirror; builder byte-compare; index payload-compare ('generated' stamp excluded since 03:38); unpushed @{u}..HEAD; commit age > 96 h | none | data/ excluded by design; generated-stamp FP fixed | FP fixed today; residual STALE class queued |
| citation-index | informational counts, rc-gated | none | n/a | churn-safe (no alarm semantics) |

## decisions-drift FP — live instance + fix shipped

Evidence: at 02:44 UTC the gate printed
`WARN STALE page as-of 2026-12-21 14:18 CET, state.json modified 13.2 h later`.
state.json mtime advances every 15-min tick INCLUDING idle ticks that only
rewrite last_tick — so the gate demanded a page rebuild every 6 h regardless
of whether open_threads content changed. The 13.2 h "staleness" was pure
write churn.

Fix (shipped + verified this tick): staleness reference is now a SHA-256 of
the UNRESOLVED open_threads entries (topic+question; resolved threads and
RESOLVED*-prefixed strings excluded — annotation edits to resolved threads
must not trip the page). changed_at = first gate observation of a new hash
(upper-bounded by the gate interval), cached in
state/gate-decisions-hash.json. WARN only when changed_at exceeds page
as-of by > 6 h (threshold unchanged). Page as-of refreshed to
2026-12-22 03:46 CET after a coverage re-verification (10 open threads,
all have cards). Gate verified green and stable across consecutive runs
(baseline -> observed -> cached hash states all behave correctly).

Residual FP class (accepted): first-observation upper bound — changed_at is
>= the true change time, so a page older than the threshold alarms on the
first observation after any content change, even a resolved-thread-only
edit observed for the first time under a new hash scheme. Self-heals on the
next page rebuild.

Residual FN class (accepted): a content change AND page rebuild inside one
gate interval is invisible (hash observed once, already matching the
rebuilt page) — true staleness from that change is masked until the next
content change. Mitigation: the coverage check (every unresolved thread has
a card) runs independently on every build and still catches the
no-card-no-alarm failure mode.

## lint-gate / vocab-drift residual classes

FP class (mitigated, not eliminated): data-addition-driven rises. New digest
records carry known-drift fields (e.g. sector-not-list on 14+ records,
actors missing on 51/86), so the issue count rises on every append without a
new defect CLASS. The 12-21 history layer (TREND/CUMULATIVE lines) is the
designed mitigation: one-off rises do not trend. Do not "fix" by making the
baseline monotonic — that would reintroduce a silent-FN on resets.

FN class: baseline reset. If the state file is corrupted or deleted, the
gate prints 'baseline N' and re-stamps silently, swallowing one rise.
Detection: lint-gate-history.jsonl / vocab-drift-history.jsonl show the
reset (a baseline line after ok/rose lines). Cheap audit: compare
history-vs-baseline counts weekly. Gate crash path is FN-safe (WARN,
baseline NOT refreshed, rise re-detected next build).

## digest-format-gate timing class (documented, not a defect)

The gate checks the LATEST transcript. Between 00:00 and the 07:30 digest
run, "latest" is the previous day's transcript. The current DRIFT verdict
(2026-12-21_06-34-45.md, header=colon) is a PRE-PIN artifact — the pin was
added 12-21 ~16:55, after that run. The verdict flips on today's 07:30
digest; the 07:45 verification step must read the 12-22 transcript, not the
cached 12-21 one. FN class: latest-only checking masks older drifted
transcripts — `--all` census mode exists for full-history audits.
Fragility note: DEFAULT_DIR hardcodes job id f4e3df0aaee7; recreating the
digest job breaks the gate silently (rc=2 WARN path).

## mirror-freshness residual class (fix queued)

STALE is commit-age-based (default 96 h) while the content checks are
separate and can be perfectly clean. A quiet stretch with no milestone
ships (e.g. a holiday long weekend) prints STALE even when
`bin+proposals 0 drift, 0 unpushed` — a churn-free FP by design tension.
Queued fix option: suppress STALE when content checks are clean and
unpushed=0, printing instead `mirror idle-clean (last commit Xh)`. Not
shipped this tick (budget); one-line change when picked up.

## Verdicts summary

- decisions-drift: FP found live, FIX SHIPPED + verified (this memo's tick).
- mirror-freshness: FP found live (03:38), fix shipped earlier today;
  residual STALE-on-quiet fix QUEUED.
- lint-gate, vocab-drift: churn-safe; residual FP (addition-driven rises,
  mitigated by history layer) and FN (baseline reset, detectable via
  history files) documented.
- digest-format-gate, citation-index: churn-safe; timing/fragility notes
  documented.

DoD check: memo shipped + mirror synced; every gate marked churn-safe or
has a fix shipped/queued. COMPLETE pending mirror verification.
## Addendum 2026-12-22 ~04:0x CET — step 2 fix SHIPPED

mirror-freshness STALE-on-quiet fix implemented and verified:

- Semantics: commit age > threshold now raises STALE **only when content
  findings exist** (drift/missing/unpushed/unreadable). If every content
  check matches and unpushed == 0, the gate prints `idle-clean` and exits
  0 — age alone is not a defect when there is nothing to sync (mirror
  pushes are data-gated by design, so quiet days legitimately age past
  the threshold). JSON output carries a new `idle_clean` boolean.
- Verification (4 branches): (A) live default run — correct DRIFTED on the
  in-flight edit itself; (B) forced `--stale-hours 0` with a real content
  finding — STALE fires alongside it, suppression never hides drift;
  (C) synthetic old-commit + drifted mirror in scratch — STALE fires;
  (C2) same fixture freshened — no STALE. Post-mirror-sync idle-clean
  branch verified separately.
- Remaining step-2 item (time-gated, next tick): run digest-format-gate
  against the 12-22 07:30 digest transcript (~07:45 CET).

## Closure addendum (2026-12-22 07:5x CET)
Time-gated step executed: bin/digest-format-gate.py vs 2026-12-22 06:32 UTC (07:30 CET) digest transcript -> [PASS] header=canonical order=canonical n=11, VERDICT all 1 conforming, rc0. The pinned Sources format held on its first real post-pin fire. gate-fp-audit CLOSED (all 5 gates churn-safe or fixed+verified); digest-source-format-pin step 2 CLOSED via escalation path (prompt pin + build-time gate both in place). Residual: none — gate stays wired non-fatal in build-archive.py.
