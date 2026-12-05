# TICKET-007 — Provision Docker Compose platform

- **Status:** Proposed
- **Milestone:** M1 — Foundation
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§3, 16, 17.1
- **Blocked by:** TICKET-002, TICKET-005

## Objective

Provide a one-command, local Compose environment for the approved services with persistent state, health checks, and safe configuration defaults.

## Scope and boundaries

- Provision the approved MQTT broker, Kafka, Spark, MongoDB, three MySQL databases, Airflow, and Grafana.
- Add health/readiness checks, named volumes, startup dependencies, and a documented clean-start procedure.
- Keep credentials in environment variables; provide placeholders only.
- Do not add application logic or commit secrets.

## Expected files

- `docker-compose.yml`, `.env.example`
- `docker/` service configuration and initialization entrypoints
- `scripts/` start/status/stop helpers, if required by the approved stack
- `README.md` local startup instructions

## Acceptance criteria

- A fresh checkout starts the complete approved stack using documented commands.
- Services report healthy/readiness states and dependent services wait for readiness.
- Persistent data survives a normal stop/start; a documented reset affects only project volumes.
- Ports, memory/CPU assumptions, and required host resources are documented.
- No credentials or machine-specific paths are committed.

## Testing / validation

- Start from a clean local environment and verify every service health check.
- Stop/start and verify persistence; exercise the documented reset only against project-owned volumes.
- Confirm setup works with `.env.example` after copying it to a local environment file.

## Definition of Done

- Compose configuration passes validation and startup smoke tests.
- Service versions match TICKET-002 and any rubric constraints from TICKET-005.
- README documents prerequisites, startup, health verification, and safe cleanup.
