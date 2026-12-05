# TICKET-024 — Verify end-to-end acceptance and reproducibility

- **Status:** Proposed
- **Milestone:** M6 — Integration
- **Primary Owner:** Akbar Bintang Kusuma (team-wide review)
- **Related requirements:** SPEC §§2, 7–17
- **Blocked by:** TICKET-005, TICKET-007 through TICKET-023

## Objective

Demonstrate that the complete live and historical workflows satisfy every mandatory SPEC acceptance criterion on a clean environment.

## Scope and boundaries

- Verify both MQTT/Kafka/Spark live processing and deterministic seven-day bulk backfill/ETL.
- Exercise the critical FAO-56, event-time, water-balance, rainfall, recommendation, and valve safety paths.
- Produce a requirement-to-test evidence matrix and record environment/resource measurements.
- Fix only integration defects within approved tickets; raise scope changes for approval.

## Expected files

- `tests/integration/` end-to-end scenarios
- `docs/acceptance-evidence.md` SPEC-to-test matrix and run results
- `scripts/` repeatable validation entrypoints, if needed

## Acceptance criteria

- Every mandatory SPEC requirement maps to a passing automated test or explicitly reproducible manual check.
- Live telemetry, dedupe, coverage, alerts, ET, water state, recommendation, operator decision, and simulated delivery are traceable end-to-end.
- Full backfill count, ETL completion, idempotent rerun, and reconciliation behavior are demonstrated.
- A clean-environment run follows documented commands and reports failures rather than masking them.
- Unresolved blockers are listed; no unapproved requirement is claimed complete.

## Testing / validation

- Run focused tests, integration suite, fresh-stack smoke test, and representative full backfill/ETL.
- Re-run with seed 42 and compare stable counts/outputs and versioned results.
- Review thresholds numerically, including 5/30-minute coverage, 120-second lateness, 30-day retention, and crop Day 120 boundary.
- Have a second team member independently follow the runbook and verify selected outputs.

## Definition of Done

- Acceptance evidence is complete, repeatable, and reviewed by the team.
- Failures and resource constraints are recorded with disposition.
- The user has not yet authorized implementation's next phase; this ticket only describes later verification work.
