# TICKET-001 — Finalize telemetry schema and identity

- **Status:** Decision recorded for implementation under project-owner authorization (2026-12-05)
- **Milestone:** M0 — Decisions
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§5.1–5.3, 7.4; Open Decision 1
- **Blocked by:** None

## Objective

Record and validate the canonical common message envelope, per-device payloads, device ID convention, shared-weather zone representation, format indicators, and deterministic `message_id` identity inputs.

## Scope and boundaries

- Use the canonical JSON representation in `docs/message-schema.md` while preserving all approved field semantics, units, timestamps, intervals, and device assignments.
- Specify how a weather station serving three zones is represented without inventing a single-zone association.
- Define stable identity inputs that distinguish separate logical measurements and survive retries/repeated runs.
- Record decisions in SPEC/schema documentation. Simulator and pipeline implementation is in their own tickets.

## Expected files

- `SPEC.md` (decision record)
- `docs/message-schema.md` (canonical envelope and device schemas)

## Acceptance criteria

- One canonical schema is defined for soil, weather, and valve messages.
- All mandatory metadata and ingestion/processing-time separation are explicit.
- Weather-station-to-zone mapping is represented without ambiguity.
- ID generation and duplicate/retry semantics meet SPEC reproducibility requirements.
- Timestamp/unit/representation indicators are explicit and unambiguous.
- Examples include canonical valid messages and each supported alternate representation.

## Testing / validation

- Schema examples parse against the approved schema.
- Review examples for all three device types, retries, duplicate messages, and a shared weather station.
- Confirm every field maps to a SPEC requirement; any later schema change requires an explicit versioned SPEC update.

## Definition of Done

- Project owner authorized the schema and identity decision for implementation on 2026-12-05.
- SPEC and schema documentation agree.
- Canonical, alternate-representation, retry, duplicate, and shared-weather examples are validated by tests.
