# TICKET-003 — Verify FAO-56 calculation contract

- **Status:** Decision recorded for implementation under project-owner authorization (2026-12-05)
- **Milestone:** M0 — Decisions
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§4.2–4.3, 10; Open Decision 3
- **Blocked by:** None

## Objective

Record the FAO-56 hourly and daily ET₀ formulas and conversions from available station telemetry before production implementation.

## Scope and boundaries

- Use FAO-56 Penman–Monteith Eq. 53 for hourly provisional ET₀ and Eq. 6 for daily finalized ET₀, as specified in `docs/et0-method.md`.
- Specify radiation integration, saturation/actual vapor pressure, net radiation, pressure from 500 m elevation, wind-height treatment, time boundaries, and missing-input behavior.
- Produce small hand-checkable test vectors with units and source citations.
- For each method, include numeric input vectors, expected ET₀ results, calculation steps, and explicit tolerances that account for published intermediate rounding.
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
- Tests establish that hourly accumulation is not copied as the daily final value.

## Definition of Done

- Project owner authorized the calculation contract and vectors for implementation on 2026-12-05; unit tests must reproduce them.
- SPEC and `docs/et0-method.md` record the approved vectors and tolerances before TICKET-015 starts; TICKET-015 is not independently testable until they are complete.
- No production ET₀ code is written.
