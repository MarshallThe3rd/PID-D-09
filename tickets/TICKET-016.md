# TICKET-016 — Implement water balance and soil correction

- **Status:** Proposed
- **Milestone:** M4 — Water model
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§4.3–4.5, 8.2, 10–12
- **Blocked by:** TICKET-004, TICKET-009, TICKET-013, TICKET-015, approval of the shared irrigation-event contract

## Shared pre-implementation contract

Before implementing either this ticket or TICKET-018, agree and approve the shared irrigation-event contract in `docs/irrigation-event-contract.md`. It must define the event identity, event time, zone/valve/recommendation linkage, measured-volume unit, whether volume is an interval delta or cumulative value, partial/interrupted/final delivery semantics, deduplication, ordering, and replay/correction behavior. Exact fields must follow the approved message schema (TICKET-001) and event-time policy (TICKET-004); do not invent schema decisions here. Both ticket owners must accept this contract as a shared prerequisite. Neither ticket's implementation is a prerequisite for the other's.

## Objective

Implement a replayable zone soil-water state that combines ETc, rainfall, effective irrigation, infiltration, and scheduled sensor correction.

## Scope and boundaries

- Apply the approved daily/event-time water-balance rules, including effective rainfall, modeled available capacity, and versioned daily finalization.
- Apply soil correction every event-time five minutes using the valid two-sensor mean, one-sensor reduced confidence, or no correction when neither qualifies.
- Consume measured irrigation events produced by TICKET-018 according to the approved contract; apply each event once and distinguish requested, target, measured, and delivered volume.
- Keep recommendations and valve actuation in TICKET-017/018.

## Expected files

- `src/water_balance/` state transition and replay modules
- `tests/water_balance/` trace-based balance and correction tests
- `sql/realtime/` versioned zone-state outputs
- `docs/water-balance.md` state inputs and reconciliation behavior
- `docs/irrigation-event-contract.md` shared producer/consumer interface, approved before either implementation

## Acceptance criteria

- State transitions follow TICKET-004 ordering and use effective-dated config.
- Rainfall, ETc, actual irrigation, infiltration, soil limits, and corrections are applied once with traceable provenance.
- Measured irrigation events conform to the approved contract, are deduplicated and ordered by event time, and update the zone balance exactly once.
- Final daily ET₀ replaces provisional accumulation through a versioned recomputation, not silent mutation.
- Sensor correction follows the approved confidence rules and does not invent a value without qualifying input.
- Replaying the same ordered events yields the same state and version history.
- For a delivery correction, rebuild the affected zone's full history from configured initial simulation state through the current endpoint, recomputing water balance and soil-corrected deficit chronologically without relying on persisted runtime state.
- Keep previously emitted recommendations, operator decisions, physical actuations, and audit records immutable; publish corrected delivery and all dependent analytical results as one reconciliation bundle.

## Testing / validation

- Verify hand-calculated traces for rainfall, ETc, sensor correction, irrigation delivery, capacity bounds, and local-day finalization.
- Test duplicates, late accepted events, beyond-watermark corrections, and repeated replay.
- Correct an interval at 10:00 and verify replay recomputes affected balance and soil-corrected results through the current endpoint while leaving historical operational events unchanged; verify replay output is independent of prior persisted runtime state.
- Test a measured delivery event from the contract fixture and verify its volume changes the balance once, including replay.
- Verify model state remains within approved physical limits or emits an explicit quality outcome.

## Definition of Done

- Water state is persisted with inputs, confidence, and calculation/config versions.
- Tests demonstrate deterministic replay and versioned correction.
- Recommendation/actuation side effects are not embedded in the state reducer.
