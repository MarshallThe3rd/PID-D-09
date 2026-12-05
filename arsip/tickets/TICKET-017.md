# TICKET-017 — Implement recommendation and rain-suppression lifecycle

- **Status:** Proposed
- **Milestone:** M4 — Irrigation logic
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§4.3, 10.4–12
- **Blocked by:** TICKET-004, TICKET-009, TICKET-014, TICKET-016

## Objective

Implement edge-triggered irrigation recommendations with the approved 20 mm threshold, capacity cap, deferred-crossing rules, and crop lifecycle.

## Scope and boundaries

- Create one recommendation on an eligible threshold crossing; re-arm only after deficit drops below threshold.
- Defer crossings during rain/holdoff/weather uncertainty, then create one recommendation only if conditions clear while the crop is active and deficit remains at least the threshold; otherwise discard the deferred trigger.
- Cap proposed dose by modeled available capacity and emit `NO_AVAILABLE_STORAGE_CAPACITY` with no actionable recommendation when capacity is zero.
- Stop crop ETc-based recommendations on Day 120 while continuing telemetry and alerts.

## Expected files

- `src/irrigation/recommendations/`
- `sql/realtime/` recommendation lifecycle records
- `tests/irrigation/` threshold, deferral, cap, and crop-boundary tests

## Acceptance criteria

- Exactly one actionable recommendation is created per armed threshold crossing.
- Rain/holdoff/uncertainty transitions preserve or discard a deferred crossing exactly as SPEC states.
- Dose never exceeds modeled available capacity; zero capacity is explicitly non-actionable.
- Full-history correction replay reconstructs trigger armed/disarmed state chronologically from the configured initial state, independent of persisted runtime trigger state, and emits no retroactive recommendation, decision, or actuation.
- A pending recommendation is revalidated against the committed reconciliation bundle's current deficit, safety state, and available storage capacity. If ineligible or dose-invalid it is terminally canceled as `SUPERSEDED_BY_RECONCILIATION`; otherwise its ID and original 60-second deadline remain unchanged and revalidation is recorded.
- With no capacity constraint, a 20 mm deficit over the approved 10 m² block produces the SPEC's 200 L nominal dose.
- Day 119 remains eligible; Day 120 and later produce no crop ETc-based recommendation.
- Every decision records cause, state, event time, model/config version, and lifecycle transition.

## Testing / validation

- Test crossing, remaining above threshold, re-arming below threshold, and a second crossing.
- Test crossing during rain/uncertainty followed by clear conditions with deficit both above and below threshold.
- Test zero/partial/full capacity, the 200 L nominal case, and the Day 119/120 boundary.
- Test replay determinism with different persisted trigger states; test reconciliation cancellation when the pending recommendation becomes ineligible or dose-invalid; test revalidation with the same ID and unchanged deadline when it remains eligible and dose-valid.

## Definition of Done

- Lifecycle rules are covered by deterministic state-machine tests.
- Recommendation output can be audited without treating an advisory as valve actuation.
- No operator or valve behavior is implemented here.
