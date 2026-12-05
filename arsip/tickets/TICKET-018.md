# TICKET-018 — Implement deterministic operator and simulated valve

- **Status:** Proposed
- **Milestone:** M4 — Actuation
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§6.3, 12, 14.3
- **Ready to implement after:** TICKET-010, TICKET-014, and approval of the shared irrigation-event contract
- **End-to-end recommendation integration:** TICKET-017 is required for recommendation-to-actuation integration testing, but does not block starting TICKET-018 implementation.

## Objective

Simulate operator decisions and safe valve execution using measured flow, without controlling physical equipment.

## Scope and boundaries

- Resolve each eligible recommendation after 60 simulated seconds using the approved deterministic 70% approve / 30% reject policy keyed by `recommendation_id` and seed `42`.
- Simulate nominal 10 L/min valve flow with deterministic ±10% variation and stop approved actuation at measured target volume.
- Close the valve and record distinct interruption outcomes on rain, weather uncertainty, or five seconds without flow telemetry.
- Produce measured irrigation events conforming to the shared contract approved as a prerequisite to either implementation; do not directly mutate water-balance state. Event volume semantics (interval delta or cumulative value) and partial/interrupted/final delivery behavior must match the contract.
- The exact deterministic mapping algorithm is an implementation detail. It must use `recommendation_id` and seed `42`, reproduce outcomes for the same IDs, and meet the approved 70/30 policy; do not reopen this as a domain decision.
- Feed actual measured delivered volume through those events; never equate requested and delivered dose.

## Expected files

- `src/irrigation/operator_simulation/`
- `src/irrigation/valves/`
- `tests/irrigation/` operator, volume, and fail-safe tests
- `sql/realtime/` decision, actuation, and flow-event tables
- `docs/irrigation-event-contract.md` shared producer/consumer contract (defined and approved before either implementation begins)

## Acceptance criteria

- Seeded runs reproduce operator outcomes and flow variation.
- Approved and rejected decisions are recorded separately from recommendations.
- Valve closes at measured target or immediately on each specified interruption condition.
- Interruption reasons remain distinguishable; no actual hardware or external command is used.
- Each measured irrigation event has a stable identity, event time, zone/valve association, measured volume and unit, and enough provenance to deduplicate and replay; exact fields follow the approved contract and TICKET-001 schema decision.
- TICKET-016 can consume the event exactly once for water-balance updates; the valve producer does not call or mutate the water-state implementation.
- Reconciliation cancellation of a pending recommendation prevents its operator decision and actuation; previously completed decisions, physical actuations, and audit events remain immutable during correction replay.

## Testing / validation

- For 10,000 eligible recommendations with distinct `recommendation_id` values and seed `42`, run the operator decision process twice. Outcomes by ID must be identical; approvals must be 6,900–7,100 inclusive and rejections 2,900–3,100 inclusive (±1 percentage point from the approved 70/30 policy), with every recommendation resolved exactly once.
- Test the 60-second event-time delay independently of wall-clock time.
- Test target-volume stop, rain/uncertainty stop, and exactly-five-second flow timeout.
- Verify requested, target, measured, and delivered volumes remain distinct.
- Verify produced irrigation events match the approved contract and are consumable by a contract-based TICKET-016 fixture. This test must not require TICKET-016 implementation; run end-to-end integration after both components are available.
- Verify a pending recommendation canceled by reconciliation produces no later operator decision or actuation, while an already completed decision and physical actuation remain unchanged.

## Definition of Done

- End-to-end recommendation-to-simulated-valve behavior is auditable.
- Safety and delivery tests pass using simulated time.
- No physical valve-control path exists.
