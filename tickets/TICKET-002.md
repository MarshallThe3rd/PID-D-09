# TICKET-002 — Select compatible local stack and bridge

- **Status:** Decision recorded for implementation under project-owner authorization (2026-12-05)
- **Milestone:** M0 — Decisions
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§3, 16; Open Decision 2
- **Blocked by:** None

## Objective

Record mutually compatible local service/library versions and the MQTT-to-Kafka bridge approach, including Kafka mode, partitions, and retention.

## Scope and boundaries

- Use the pinned image/runtime versions and compatibility matrix in `docs/architecture-decisions.md`.
- Use the custom Python bridge, single-node KRaft broker, three partitions, and seven-day retention for the 20-message/second demonstration.
- Record compatibility and resource assumptions. Do not install services or create Compose files.

## Expected files

- `SPEC.md` (approved stack decision)
- `docs/architecture-decisions.md` (version/compatibility rationale)

## Acceptance criteria

- Every mandatory technology has a selected compatible version or a clearly documented version-selection rule.
- The bridge option supports QoS 1 input, device-keyed Kafka output, error reporting, and idempotent message identity.
- Kafka partitioning/retention and local resource requirements are explicit.
- No paid service or physical hardware is required.
- Project owner authorized the implementation choice on 2026-12-05; service startup and interoperability still require integration verification.

## Testing / validation

- Verify selected versions' compatibility from authoritative project documentation.
- Review that Compose can run the selected services on a typical student/lecturer machine.

## Definition of Done

- A documented version/bridge/broker matrix is committed and Compose verifies the selected service versions.
- Known compatibility and resource risks are recorded.
- No infrastructure is implemented.
