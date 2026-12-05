# TICKET-021 — Build chunked Airflow/Pandas incremental ETL

- **Status:** Proposed
- **Milestone:** M5 — Warehouse ETL
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§3.3, 15.1–15.3, 16.3
- **Blocked by:** TICKET-015, TICKET-016, TICKET-018, TICKET-019, TICKET-020

## Objective

Load repeatable historical and incremental data from Mongo raw plus `irrigation_master` into the warehouse using Airflow and bounded Pandas chunks.

## Scope and boundaries

- Schedule incremental ETL every 15 minutes and daily reconciliation/finalization as specified.
- Use Pandas chunks of 10,000 rows, stable pagination/checkpoints, and idempotent fact keys.
- Build warehouse facts using the same approved ET₀, water-balance, recommendation, and event-time semantics as the live path.
- Keep beyond-watermark versioned correction workflow in TICKET-022.

## Expected files

- `airflow/dags/` incremental and daily DAGs
- `src/etl/` extraction, transformation, and load modules
- `tests/etl/` chunking, idempotency, and equivalence tests
- `docs/etl.md` schedules, recovery, and operational commands

## Acceptance criteria

- Historical backfill and incremental runs use stable checkpoints and resume safely.
- Processing never materializes the full seven-day dataset in memory.
- Re-running a window does not duplicate facts or silently overwrite lineage.
- Each task reports row counts, watermarks/checkpoints, rejects, and failures explicitly.
- Daily outputs distinguish provisional and finalized values and retain model/config versions.

## Testing / validation

- Run an interval larger than one chunk and assert bounded chunk sizes and complete output.
- Fail/retry a chunk and verify idempotence and checkpoint correctness.
- Compare a selected historical interval's fact values to live-path computations within the approved tolerance.
- Verify 15-minute and daily schedules without waiting real time by using scheduler/test controls.

## Definition of Done

- Both DAGs run against the local Compose services and are observable.
- Reduced and representative seven-day ETL runs have documented counts and resource usage.
- No silent success on failed extraction, transformation, or load steps.
