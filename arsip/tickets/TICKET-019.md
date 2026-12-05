# TICKET-019 — Generate and bulk-load seven-day raw data

- **Status:** Proposed
- **Milestone:** M5 — Historical data
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§7.1, 7.3, 15, 17.5
- **Blocked by:** TICKET-008, TICKET-009, TICKET-010, TICKET-011

## Objective

Produce the fixed seven-day seeded dataset and load it into MongoDB raw storage through a restartable, idempotent bulk path.

## Scope and boundaries

- Use the simulator's fixed interval, device topology, seed, schema, and approved DQ injections.
- Load canonical raw messages into MongoDB without requiring the live MQTT/Kafka path.
- Provide progress, checkpointing, batch sizing, and explicit error reporting.
- Do not perform Pandas/Airflow ETL; see TICKET-021.

## Expected files

- `src/backfill/` export/import CLI and checkpointing
- `tests/backfill/` idempotency, interruption, and count tests
- `docs/backfill.md` full-run and reduced-test instructions

## Acceptance criteria

- The default logical input count is 12,096,000 before duplicate retransmissions.
- Re-running or resuming a load does not create duplicate logical messages.
- A failed batch is visible and resumable without claiming successful completion.
- Raw records preserve payload and canonical event time; Mongo uniqueness/retention rules apply.
- Full data is streamed/batched rather than held entirely in memory.

## Testing / validation

- Load a reduced interval twice and assert exact unique counts and deterministic values.
- Interrupt during a reduced load, resume, and verify complete idempotent output.
- Run the full seven-day load on a representative machine and capture duration, memory, and counts.

## Definition of Done

- A repeatable seven-day load command and completion report are documented.
- Checkpoint and failure behavior are tested.
- Warehouse transformation remains in later tickets.
