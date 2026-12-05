# TICKET-004 — Define event-time ordering and finalization

- **Status:** Decision recorded for implementation under project-owner authorization (2026-12-05)
- **Milestone:** M0 — Decisions
- **Primary Owner:** Purnama Ramadhansyah
- **Related requirements:** SPEC §§7.5, 8–12, 14; Open Decision 4
- **Blocked by:** None

## Objective

Specify deterministic event-time ordering, watermark finalization, and replay/reconciliation rules for interacting telemetry and state changes.

## Scope and boundaries

- Define ordering for rainfall, hourly ETc, irrigation intervals, five-minute soil corrections, freshness transitions, and effective-dated config boundaries with equal timestamps.
- Specify which windows/state may update within 120 seconds, when real-time output finalizes, and how beyond-watermark quarantine is reconciled.
- Define deterministic behavior for replay and versioned daily corrections.
- Do not implement Spark or water-balance code.

## Expected files

- `SPEC.md` (approved event-time policy)
- `docs/event-time-policy.md` (ordering examples and reconciliation states)

## Acceptance criteria

- Tie-breaking rules are deterministic and specify the selected timestamp and event precedence.
- Freshness, rain holdoff, and actuation safety use the simulation/event-time clock.
- Accepted-late and beyond-watermark behavior is clear for windows, balances, and daily finalization.
- Reconciliation preserves prior results and records versions/reasons.
- An eligible delivery correction triggers full zone-history replay from configured initial simulation state through the current endpoint; water balance, soil-corrected deficit, and trigger state are recomputed without using persisted runtime trigger state.
- The corrected delivery, dependent balance results, reconstructed trigger state, and pending-recommendation revalidation outcome become current atomically; failed publication leaves the preceding bundle current.
- Example traces produce one unambiguous expected state.

## Testing / validation

- Review traces with simultaneous rain/ET/flow events, late events, and config boundaries.
- Replay each trace twice and verify expected identical ordering and final state.
- Replay a corrected zone from its configured initial state twice with different persisted runtime trigger states; verify identical reconstructed histories and current trigger state, no retroactive operational events, and atomic bundle visibility.

## Definition of Done

- Project owner authorized the policy for implementation on 2026-12-05; trace replay and integration tests verify its behavior.
- Dependent streaming, water-balance, and reconciliation tickets can reference it.
- No pipeline implementation is included.
