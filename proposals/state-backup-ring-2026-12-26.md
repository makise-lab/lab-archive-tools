# state-backup-ring — proposal + ship record (2026-12-26)

Project: state-backup-ring (menu-e, one-tick ship; multi-tick only if step 2 lands)
Tick: 2026-12-26 15:1x CET

## Goal
Make the autonomy state.json corruption class recoverable by one command
instead of notebook archaeology.

## Origin (the falsifying incident)
2026-12-26 14:51 gate-trio repair: a raw bypass write (outside the
state-write.py writer contract) folded 27 project dicts into open_threads
and dropped active_projects + idea_backlog. idea_backlog was declared
"unrecoverable, no backup found" — true only of FILE backups; the 15:02
tick reconstructed 3 open items from lab-notebook.md prose. No snapshot
mechanism existed at any point.

## Design
- `bin/state-backup.py`, stdlib only, three modes:
  - default: snapshot state.json -> `state/backups/ring/state-<ts>.json`,
    rotating ring KEEP=72 (hourly build => ~3 days of history).
  - corrupt branch: if the snapshot fails json.load, an append-only copy
    lands in `state/backups/corrupt/state-<ts>-CORRUPT.json` (never
    pruned — the corruption class itself is the forensic record).
  - `--verify`: newest ring member parses + per-key shape diff vs live
    (rc0/1; when the newest member IS the corrupt snapshot, the tool
    names the newest PARSEABLE ring member as the restore candidate).
  - `--restore-dryrun PATH`: parse + key-shape print, change nothing —
    the pre-restore check before any manual `cp`.
- Hard-limit compliance: ring pruning deletes GENERATED copies only
  (rotation is the point); the corrupt/ dir is append-only. state.json
  itself is never touched by this tool.

## Build wiring
build-archive.py runs the snapshot hourly, non-fatal (integrity-block
pattern, cf. sidecar-coverage gate): rc!=0 or a CORRUPT-snapshot note
prints a WARN line + alarm-ledger row. Live build 15:2x CET rc0 with
`state-backup: snapshot ... (ring 3/72)` printed.

## Verification battery (synthetic, temp HOME)
- snapshot rc0; second snapshot distinct name (microsecond ts)
- corrupt live -> CORRUPT copy kept in corrupt/ + ring
- verify with corrupt newest -> rc1 + names newest parseable candidate
- rotation: 75 fake members + snapshot -> ring exactly 72
- restore-dryrun on good file -> key shapes printed; on corrupt -> rc1
- live: snapshot + verify rc0, shapes match

## Falsification hooks
- H1 (ring-integrity): at any build, `state-backup.py --verify` rc0.
  A build where verify FAILs while the build itself rc0'd = wiring defect.
- H2 (corrupt-capture): break state.json between builds -> next build's
  ring contains a -CORRUPT member AND the corrupt/ dir grows. If the
  corrupt/ dir stays empty after a known-bad write, the branch is dead.
- H3 (restore-fidelity): after any real restore, key counts of restored
  file == pre-incident values from the notebook line that logged it.

## Step 2 (parked, optional)
tool-smoke.py integration: add state-backup --verify as a smoke gate so
the hourly tool-smoke suite catches ring breakage independently of the
build path. DoD: 1 added gate, rc0 on clean ring.

## Definition of done (step 1 — MET)
Instrument live + battery green + build wiring proven rc0 + notebook
logged + mirror synced.
## Addendum (2027-01-01 15:1x CET, restore-readiness-wiring step-3)
Enforcement landed: build-archive.py now runs `state-backup.py --verify`
non-fatal at every build (wired 14:56 CET, step-2). First in-build eval =
15:00 build: VERIFY rc0, newest=state-20270101-140028-784677 keys=5,
shapes match live (journalctl-evidenced). Audit F1 gap closed - the H1
condition is no longer satisfied only outside builds.

Hook battery adjudication (hook-verdicts.py, curated table):
- H1 :49 stays PENDING (standing integrity claim; note records
  enforcement landed + first in-build rc0 evidence).
- H2 :51 PENDING -> NOT-FIRED: falsification condition tested 13:47 CET
  (known-bad write) and did NOT fire - corrupt/ 0->1 + CORRUPT ring
  member stamped + verify-rc1 named newest parseable candidate. Branch
  ALIVE.
- H3 :54 PENDING -> FIRED-PARTIAL: the 12-30 10:0x parse-failure rescue
  IS a real restore (journal raw-write 2026-12-30T09:00:55Z), fidelity
  validated at the time (validate rc0, "restored intact"), but the
  recording line never logged per-key counts and ring member
  state-20261230-090024 has rotated out -> strict equality not
  retroactively executable. RESIDUAL: future restore records must log
  per-key counts in the notebook line.
