# TICKET-008 — Initialize MongoDB and MySQL data stores

- **Status:** Proposed
- **Milestone:** M1 — Foundation
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§3.2–3.3, 7.3, 16
- **Blocked by:** TICKET-001, TICKET-002, TICKET-007

## Objective

Create repeatable initialization for the three logically separate MySQL databases and Mongo raw store, with the required uniqueness and retention behavior.

## Scope and boundaries

- Initialize `irrigation_master`, `irrigation_realtime`, and `irrigation_warehouse` separately.
- Configure Mongo raw payload storage as immutable, with a unique `message_id` index and 30-event-time-day retention.
- Define retention against an explicit simulated event-time cutoff: a record becomes eligible for expiry only after it is more than 30 event-time days old, not merely because its timestamp is old relative to host wall-clock time.
- Specify how historical backfill and replay interact with that cutoff, including whether replay can read or reload data older than the retention horizon. Do not let retention remove data needed by an active fixed backfill/ETL run.
- Select and document a physical retention mechanism only after testing it against the logical event-time behavior. MongoDB native TTL is acceptable only if it demonstrably honors the simulated cutoff; do not assume it does.
- Make initialization safe to rerun.
- Leave domain and warehouse table definitions to TICKET-009 and TICKET-020.

## Expected files

- `sql/init/` database creation scripts
- `mongo/init/` collection/index/retention setup
- `tests/storage/` initialization and persistence checks

## Acceptance criteria

- All three MySQL databases exist independently and are addressable by their intended consumers.
- Mongo rejects duplicate identity inserts or supports idempotent upsert by the approved identity.
- Retention uses canonical event time and an explicit simulated cutoff, not ingest time or host wall-clock time alone.
- The approved backfill/replay behavior is documented and tested; historical records are not expired solely because their event timestamps are in the past relative to the machine clock.
- Any native TTL configuration is proven to match the event-time policy under controlled simulation-time advancement, or a different approved mechanism is documented.
- Initialization can run repeatedly without destructive recreation of existing project data.

## Testing / validation

- Run initialization twice and verify stable database/collection/index state.
- Attempt duplicate identity insertion and verify only one raw logical record remains.
- Test records immediately before, at, and after the 30-event-time-day cutoff using a controlled simulation clock.
- Exercise the fixed historical backfill and replay path to verify that wall-clock age alone does not expire its required raw data.
- Verify the selected retention mechanism against the documented policy; record any unresolved behavior for replay beyond the retention horizon.

## Definition of Done

- Initialization scripts run through the Compose setup and tests pass.
- No business tables or application behavior are added beyond this ticket's storage contract.
