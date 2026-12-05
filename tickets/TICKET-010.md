# TICKET-010 — Build deterministic device simulator

- **Status:** Proposed
- **Milestone:** M2 — Simulator
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§4–6, 7.1–7.2, 17.5
- **Blocked by:** TICKET-001, TICKET-009

## Objective

Generate reproducible canonical telemetry for the approved 20-device topology and fixed seven-day event-time interval.

## Scope and boundaries

- Simulate 12 soil sensors, two weather stations, and six valves at the approved one-second cadence.
- Implement the fixed `[2026-11-27T00:00:00+07:00, 2026-12-04T00:00:00+07:00)` interval, seed 42, canonical UTC event timestamps, and Asia/Jakarta calendar boundaries.
- Include the documented deterministic day/night weather cycle, depth-balanced sensors, soil-water response to ETc/rain/actual irrigation, and deterministic message identity.
- Keep intentionally dirty data injection in TICKET-011.

## Expected files

- `src/simulator/` deterministic generators and CLI
- `tests/simulator/` reproducibility, topology, and boundary tests
- `docs/simulator.md` run modes and dataset expectations

## Acceptance criteria

- A repeated run with the same seed produces the same logical records and IDs.
- The default full interval represents 12,096,000 logical messages before retransmissions.
- End-timestamp and local-calendar rules are honored at interval and day boundaries.
- A small configurable interval supports fast tests without changing default semantics.
- Generated values respect approved physical limits and the 10 m² dose scale.
- Day/night patterns are measurable in generated data; soil moisture trends down during ETc demand and recovers after valid rain or actual irrigation without the simulator autonomously opening valves.

## Testing / validation

- Compare two small seeded runs byte-for-byte after canonical serialization.
- Verify first/last interval boundaries, device counts/rates, IDs, and representative physical ranges.
- Confirm a full-run count without requiring the full dataset to be materialized in a unit test.

## Definition of Done

- Simulator and tests use the approved schema/configuration.
- A reproducible command and expected count are documented.
- No DQ injection behavior is duplicated here.
