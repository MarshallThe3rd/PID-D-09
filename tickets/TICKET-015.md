# TICKET-015 — Implement provisional and final ET₀ calculations

- **Status:** Proposed
- **Milestone:** M3 — ET calculations
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§4.2–4.3, 10
- **Blocked by:** TICKET-009, TICKET-013

## Objective

Calculate qualifying hourly provisional ET₀ and independently finalized daily ET₀ using the approved FAO-56 contract.

## Scope and boundaries

- Implement the FAO-56 hourly and daily Penman–Monteith methods and conversions defined in TICKET-003 / `docs/et0-method.md`, including coverage and invalid-input behavior.
- Store provisional and final values distinctly, including input coverage, formula/version, and event-time period.
- Calculate ETc only where its Kc lookup is approved; do not implement soil-water state transitions.

## Expected files

- `src/et/` FAO-56 input normalization and calculation modules
- `tests/et/` approved reference vectors and coverage boundaries
- `sql/realtime/` ET₀ outputs; `docs/et0-method.md`

## Acceptance criteria

- Results match TICKET-003's independently reviewed reference vectors within its approved numerical tolerance.
- Hourly provisional sums include only qualifying completed hourly values.
- Daily final ET₀ is separately calculated and never silently substituted by the provisional sum.
- Required-input coverage is checked per input at the SPEC threshold; invalid/missing inputs do not yield a plausible zero.
- Every result records units, local day/event-time interval, method version, and coverage.

## Testing / validation

- Run reference vectors for hourly and daily methods and verify all unit conversions.
- Test just-below/at/above coverage, invalid inputs, timezone/day boundaries, and missing hours.
- Confirm repeat execution over identical inputs is deterministic.

## Definition of Done

- Approved FAO-56 formulas, fixtures, and tests are reviewed.
- Both provisional and final outputs are distinguishable to downstream consumers.
- Any newly discovered ambiguity is resolved against the cited FAO-56 method or recorded as an explicit assumption before code changes.
