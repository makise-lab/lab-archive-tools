# cron-failure-taxonomy — 2026-12-21

**Goal:** make the cron failure corpus self-explaining. Two recent incidents
(12-17 D-Bus loss during the rename fix; 12-20 LLM-host outage, 55 failures,
29h silence) both presented as opaque per-job failures and cost ~30 min each
to diagnose. The scheduler stores failures without cross-job context;
`cron_incidents.failure_type` is 'unknown' on all 6 rows.

## Corpus profile (step 1, read-only, 2026-12-21 ~06:01 CET)

- `~/.hermes/cron/executions.db`: 433 executions, 57 failed, 1 running.
- ALL 57 failures reduce to exactly **two events, two classes, zero unexplained**:
  1. **LLM-RUNTIME x55** — one continuous burst 2026-12-20 02:00→14:30 UTC
     (12.5h), signature `RuntimeError: Connection error.`; hit every job that
     fired inside the window: 51 tick runs + recap-0700 + digest-0730 +
     kev-0900 + feed-1230. Matches the gap-forensics window (outage
     03:00–15:36 CET).
  2. **DISPATCH x2** — 2026-12-17 18:00/18:15 UTC, tick job only,
     `restart-safe systemd scope could not be created: user D-Bus session
     disappeared` (the rename-fix incident; scheduler self-healed by 18:30Z).
- No OTHER, no timeouts, no rate-limits, no pre-12-17 failures: the job layer
  itself has never produced a failure in the recorded history.
- Tick job absorbs the brunt (53/57) purely by cadence (*/15 = 4 runs/h
  against a 12.5h window).
- 4 `cron_incidents` rows still state='alerted' (the 4 one-shot jobs from the
  outage); the 2 resolved ones cover the earlier events.

## Tool (step 2): bin/cron-failure-tax.py

Read-only stdlib classifier. Classes: DISPATCH (pre-LLM: scope/D-Bus),
LLM-RUNTIME (endpoint-facing), OTHER (job-bug candidates). Burst rule:
>=3 runs, >=2 distinct jobs, <=60 min gaps → INFRA-BURST (one event, not
N bugs); isolated runs are tagged by class (DISPATCH → known infra pattern,
OTHER → investigate the job). Also reports open cron_incidents.
Flags: `--json`, `--db PATH`. Exit 0 informational, 2 = unreadable db.

Verified both branches 2026-12-21 ~06:02 CET:
- live db → rc=0, 1 burst + 2 dispatch-infra isolated + 4 open incidents,
  "unexplained: 0".
- synthetic db (3 OTHER failures, 2 jobs) → burst detected + WARN
  "3 unexplained - job-bug candidates", rc=0.

## Findings worth keeping

- **F1:** a multi-job correlated burst is an infra event, never N job bugs.
  Diagnosis order should be: burst check → host/endpoint probe → job layer.
  cron-health.py already probes the endpoint; this tool supplies the burst
  evidence that makes the probe interpretable.
- **F2:** failure-cadence arithmetic: outage_duration × job_cadence predicts
  failure counts (12.5h × 4/h ≈ 50 ticks). When a count like 35 or 55 appears,
  it is a window measurement, not a severity signal.
- **F3:** `cron_incidents.failure_type` is universally 'unknown' — the
  scheduler clusters by error signature but never labels. The classifier here
  supplies the labels (DISPATCH/LLM-RUNTIME/OTHER) externally; backfilling
  the column would be a scheduler change (user turf, not acted).

## Definition of done — MET (2026-12-21 ~06:02 CET)

Corpus profiled + tool shipped + both branches verified + memo. Optional
follow-up (parked): fold a one-line taxonomy summary into cron-health.py
output so the 12-20-style diagnosis is truly one call.