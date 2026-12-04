# TICKET-003 — Verify FAO-56 calculation contract

- **Status:** Proposed; research/decision work
- **Milestone:** M0 — Decisions
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§4.2–4.3, 10; Open Decision 3
- **Blocked by:** None

## Objective

Resolve the exact FAO-56 hourly and daily ET₀ formulas and the conversions from available station telemetry before implementation.

## Scope and boundaries

- Consult authoritative FAO-56 material and identify applicable hourly and daily Penman–Monteith methods.
- Specify radiation integration, saturation/actual vapor pressure, net radiation, pressure from 500 m elevation, wind-height treatment, time boundaries, and missing-input behavior.
- Produce small hand-checkable test vectors with units and source citations.
- For each hourly and daily method, include numeric input vectors, expected ET₀ results, calculation steps, and an explicitly justified numerical tolerance. Obtain team approval for the vectors and tolerances; do not assume an unstated tolerance.
- Do not substitute ET₀ for ETc; crop Kc remains governed by SPEC.

## Expected files

- `SPEC.md` (approved formula/input decisions)
- `docs/et0-method.md` (sources, equations, units, and test vectors)

## Acceptance criteria

- Hourly provisional and daily finalized ET₀ methods are defined independently.
- Every required input is mapped to normalized telemetry or an explicitly approved assumption.
- Formula constants, unit conversions, coverage handling, and invalid-input outcomes are reproducible.
- Valid calculation vectors include numeric expected ET₀ results and acceptable tolerances. Incomplete-coverage and invalid-input vectors specify their expected status/reason and verify that no plausible numeric fallback is emitted.
- Authoritative references are cited; unresolved agronomic assumptions remain labeled.

## Testing / validation

- Independently verify equation transcription, units, and reference test values.
- A second reviewer checks that hourly accumulation is not copied as the daily final value.

## Definition of Done

- The team approves the calculation contract and test vectors.
- SPEC and `docs/et0-method.md` record the approved vectors and tolerances before TICKET-015 starts; TICKET-015 is not independently testable until they are complete.
- No production ET₀ code is written.
