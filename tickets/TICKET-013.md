# TICKET-013 — Process event time, dedupe, quarantine, and raw persistence

- **Status:** Proposed
- **Milestone:** M3 — Streaming core
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§3.1, 7.3–7.5, 16.1
- **Blocked by:** TICKET-004, TICKET-008, TICKET-011, TICKET-012

## Objective

Consume Kafka telemetry in Spark, apply the approved event-time/watermark policy, and persist immutable raw payloads and explicit quarantine outcomes.

## Scope and boundaries

- Parse the approved schemas, deduplicate by `message_id`, and apply the 120-second allowed-lateness rule.
- Persist accepted raw payloads in MongoDB without mutation; route malformed and beyond-watermark events to reason-coded quarantine.
- Expose processing status/metrics and support replay-safe sink writes.
- Do not calculate window KPIs, ET₀, or water balance.

## Expected files

- `src/spark/streaming_ingest/`
- `src/storage/mongo_raw/`
- `tests/streaming_ingest/` event-time, dedupe, quarantine, and restart tests

## Acceptance criteria

- Duplicate logical messages do not create duplicate accepted raw records.
- Accepted-late messages follow TICKET-004; messages beyond the watermark are quarantined for reconciliation.
- Raw accepted payloads remain immutable and retain event and ingestion timestamps.
- Sink retries are idempotent; malformed envelopes and invalid measurement fields use their distinct approved handling.
- Watermark progress and quarantine counts are observable.

## Testing / validation

- Replay ordered, out-of-order, duplicate, malformed, and beyond-watermark fixtures.
- Restart the stream around a sink write and verify no duplicate logical result or lost quarantine outcome.
- Assert deterministic outcomes for equal-timestamp traces from TICKET-004.

## Definition of Done

- Kafka-to-Spark-to-Mongo and quarantine path passes integration tests.
- Event-time behavior matches the approved policy.
- Windowed business outputs remain in TICKET-014 and later tickets.
