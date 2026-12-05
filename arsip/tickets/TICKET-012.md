# TICKET-012 — Publish MQTT and bridge to Kafka

- **Status:** Proposed
- **Milestone:** M2 — Live ingestion
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§3.1, 7.1, 16.1
- **Blocked by:** TICKET-002, TICKET-007, TICKET-010, TICKET-011

## Objective

Deliver simulator telemetry over the approved MQTT QoS 1 topic and forward it reliably to Kafka using the selected bridge.

## Scope and boundaries

- Publish the canonical unified-topic messages with approved QoS and device identity.
- Implement the selected bridge, including reconnects, observable delivery failures, and deterministic Kafka key/partition behavior.
- Preserve duplicate delivery for downstream deduplication; do not silently discard it in the bridge.
- Do not implement Spark processing.

## Expected files

- `src/ingestion/mqtt_publisher/`
- `src/ingestion/mqtt_kafka_bridge/` or approved connector configuration
- `tests/ingestion/` broker-to-Kafka integration tests
- `docs/ingestion.md` topic, delivery, and restart behavior

## Acceptance criteria

- A simulator record reaches Kafka with its approved identity and event-time fields intact.
- QoS 1 retransmissions may produce duplicate deliveries but do not alter logical identity.
- Device keying and partition count match TICKET-002.
- Broker/bridge failures are surfaced through logs/metrics and recover without silent success.

## Testing / validation

- Publish a known fixture and assert the corresponding Kafka record, key, and fields.
- Interrupt/restart the bridge and verify recovery plus downstream-detectable duplicates.
- Exercise the default device rate and a bounded burst without message loss hidden by success-shaped fallbacks.

## Definition of Done

- Broker-to-Kafka integration works in Compose and is documented.
- Tests cover retry/reconnect and identity preservation.
- Spark semantics remain out of scope.
