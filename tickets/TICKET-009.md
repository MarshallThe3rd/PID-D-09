# TICKET-009 — Implement effective-dated master configuration

- **Status:** Proposed
- **Milestone:** M1 — Foundation
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§4–6, 8.1, 16.2
- **Blocked by:** TICKET-001, TICKET-008

## Objective

Persist validated device, zone, crop, soil, weather-station, and valve configuration with explicit effective-time/version semantics.

## Scope and boundaries

- Model six zones, two soil sensors and one valve per zone, and WS1/WS2 serving their approved zone groups.
- Store the approved Malang site, maize calendar/Kc/root-depth curve, 10 m² block area, soil parameters, valve flow, rainfall limits, and alert thresholds.
- Preserve configuration versions for historical replay; reject overlapping/ambiguous effective intervals.
- Do not implement simulator, ET, or recommendation logic.

## Expected files

- `sql/master/` schema and deterministic seed data
- `src/master_data/` validation/access layer
- `tests/master_data/` topology, range, and effective-date tests

## Acceptance criteria

- All approved defaults are represented with units and source/effective dates.
- Device-to-zone and weather-station-to-zone relationships match SPEC exactly.
- Config changes create a new effective version and do not rewrite historical meaning.
- Invalid ranges, duplicate identifiers, and ambiguous effective intervals are rejected explicitly.

## Testing / validation

- Load seed data into an empty database and verify all 20 devices and six zones.
- Test boundary-time configuration lookups and invalid/overlapping intervals.
- Compare seeded parameters to the approved SPEC.

## Definition of Done

- Schema, validation, seeds, and focused tests are reviewed.
- Values are not inferred beyond SPEC; any required new agronomic/config decision is raised for approval.
