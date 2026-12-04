# TICKET-022 — Reconcile late data with versioned historical results

- **Status:** Proposed
- **Milestone:** M5 — Reconciliation
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§7.5, 10–11, 15.2–15.3
- **Blocked by:** TICKET-004, TICKET-019, TICKET-020, TICKET-021

## Objective

Reconcile quarantined beyond-watermark data through controlled, versioned recomputation without mutating immutable raw telemetry or erasing prior warehouse results.

## Scope and boundaries

- Provide a daily/operator-triggered reconciliation path for eligible quarantined records.
- Recompute affected windows, daily ET₀, water-balance states, and dependent warehouse facts using TICKET-004 ordering.
- Preserve previous result versions and record cause, source records, run ID, and supersession relationship.
- Do not automatically replay unsafe valve actions or issue retrospective recommendations.

## Expected files

- `src/reconciliation/` selection, replay, and versioning logic
- `airflow/dags/` reconciliation task integration
- `tests/reconciliation/` version, replay, and side-effect tests
- `docs/reconciliation.md` operator review and recovery procedure

## Acceptance criteria

- Only explicitly eligible quarantined records enter reconciliation.
- Recalculated outputs carry a new version and link to superseded results; raw records remain unchanged.
- Delivery corrections trigger full affected-zone history replay from configured initial simulation state through the current endpoint, reconstructing water balance, soil-corrected deficit, and recommendation trigger state without using persisted runtime trigger state.
- Publish corrected delivery, dependent balance/soil results, and reconstructed trigger state atomically as one current bundle; retain prior versions and keep the prior bundle current if replay or publication fails.
- Revalidate each affected pending recommendation against the committed bundle's current deficit, safety state, and available storage capacity. Cancel ineligible or dose-invalid recommendations as `SUPERSEDED_BY_RECONCILIATION`; otherwise preserve the same recommendation ID and original decision deadline and record revalidation.
- Reconciliation is deterministic and idempotent for a fixed input set and policy version.
- No valve actuation or retroactive actionable recommendation is emitted by replay.
- Failed reconciliation leaves prior approved results available and surfaces failure status.

## Testing / validation

- Reconcile a late rainfall/soil/flow fixture and verify affected outputs and version links.
- Correct a delivery interval at 10:00 and verify full-history recomputation through the current endpoint, deterministic trigger-state reconstruction independent of persisted runtime state, immutable operational history, and atomic bundle promotion.
- Test both pending-recommendation outcomes: terminal cancellation with no later decision/actuation when ineligible or dose-invalid; same ID and original deadline with a revalidation record when still eligible and dose-valid.
- Retry the same reconciliation and verify idempotence.
- Inject a failure mid-run and confirm prior results remain queryable.
- Verify non-eligible/quarantined records are not silently accepted.

## Definition of Done

- Versioned reconciliation is integrated with daily operations and documented.
- Tests cover atomic visibility, repeatability, and side-effect prevention.
- Policy matches TICKET-004 and SPEC.
