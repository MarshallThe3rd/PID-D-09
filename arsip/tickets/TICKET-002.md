# TICKET-002 — Select compatible local stack and bridge

- **Status:** Proposed; decision work only
- **Milestone:** M0 — Decisions
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§3, 16; Open Decision 2
- **Blocked by:** None

## Objective

Choose mutually compatible local service/library versions and the MQTT-to-Kafka bridge approach, including Kafka mode, partitions, and retention.

## Scope and boundaries

- Compare local Docker image/runtime requirements for MQTT broker, Kafka, Spark, MongoDB, MySQL, Airflow, and Grafana.
- Select custom Python bridge or connector and define the minimal broker/partition/retention settings for the 20-message/second demonstration.
- Record compatibility and resource assumptions. Do not install services or create Compose files.

## Expected files

- `SPEC.md` (approved stack decision)
- `docs/architecture-decisions.md` (version/compatibility rationale)

## Acceptance criteria

- Every mandatory technology has a selected compatible version or a clearly documented version-selection rule.
- The bridge option supports QoS 1 input, device-keyed Kafka output, error reporting, and idempotent message identity.
- Kafka partitioning/retention and local resource requirements are explicit.
- No paid service or physical hardware is required.
- Decisions are approved before dependent infrastructure tickets start.

## Testing / validation

- Verify selected versions' compatibility from authoritative project documentation.
- Review that Compose can run the selected services on a typical student/lecturer machine.

## Definition of Done

- Team approves a documented version/bridge/broker matrix.
- Known compatibility and resource risks are recorded.
- No infrastructure is implemented.
