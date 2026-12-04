# TICKET-014 — Build window KPIs, soil alerts, and rain state

- **Status:** Proposed
- **Milestone:** M3 — Streaming outputs
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§8–9, 16.2
- **Blocked by:** TICKET-004, TICKET-008, TICKET-013

## Objective

Produce device-level 5-minute and 30-minute Spark KPIs with explicit coverage, zone soil alerts, and rain/holdoff state for `irrigation_realtime`.

## Scope and boundaries

- Require at least 270/300 valid intervals for a 5-minute window and 1,620/1,800 for a 30-minute window, for each device/measurement.
- Average both qualifying zone soil sensors; use one qualifying sensor with reduced confidence; withhold the value if neither qualifies.
- Implement approved soil alert state and transition outputs, including recovery/clear behavior from SPEC.
- Implement the approved rain state and holdoff transitions used by recommendation suppression.
- Do not infer missing data as zero or implement irrigation recommendations.

## Expected files

- `src/spark/windows/`
- `src/alerts/soil/`
- `sql/realtime/` KPI and alert tables
- `tests/windows/` coverage, aggregation, and alert lifecycle tests

## Acceptance criteria

- Coverage thresholds are evaluated per device and measurement, not against a pooled aggregate.
- Each output carries valid/expected counts, coverage, confidence, and event-time window boundaries.
- Zone combination behavior matches the two-sensor/one-sensor/no-sensor rule.
- Alert creation, transition, recovery, and deduplication are deterministic and queryable.
- Rain/holdoff state is event-time based, auditable, and supplied to recommendation logic.

## Testing / validation

- Test exact threshold, one interval below, and above-threshold coverage for both windows.
- Test two sensors, one sensor, and no qualifying sensor.
- Replay a soil threshold crossing and recovery to verify one lifecycle with correct timestamps.
- Replay rain onset, continued rain, and holdoff expiry to verify deterministic state transitions.

## Definition of Done

- Window and alert results are persisted in the real-time database and observable.
- Tests verify required numeric thresholds and no success-shaped values for insufficient coverage.
- Irrigation recommendation behavior remains in TICKET-017.
