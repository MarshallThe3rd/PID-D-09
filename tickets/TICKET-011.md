# TICKET-011 — Implement dirty-data injection and validation

- **Status:** Proposed
- **Milestone:** M2 — Data quality
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§7.3–7.5, 17.5
- **Blocked by:** TICKET-001, TICKET-009, TICKET-010

## Objective

Add deterministic data-quality injections and field-wise validation/normalization while preserving valid fields and quarantining malformed messages appropriately.

## Scope and boundaries

- Implement the five approved injection categories at 1.0% of each category's own eligible denominator: missing/null, duplicate, physically invalid, late/out-of-order, inconsistent representations.
- Keep malformed required metadata/message IDs as whole-message quarantine; handle invalid measurements field-wise when metadata remains valid.
- Apply rainfall normal/hard bounds and approved unit/representation checks.
- Do not implement the Spark watermark or Mongo persistence; see TICKET-013.

## Expected files

- `src/data_quality/` deterministic injection and validation components
- `tests/data_quality/` category, denominator, normalization, and quarantine tests
- `docs/data-quality.md` reason codes and eligible denominators

## Acceptance criteria

- Every injection category is deterministic under seed 42 and independently uses its eligible denominator.
- Duplicates preserve the original `message_id`; retries are distinguishable from new logical events only according to TICKET-001.
- Invalid fields do not discard otherwise valid measurements/metadata.
- Invalid required metadata quarantines the complete message with a reason.
- Above-normal but below-hard rainfall is warned; above-hard rainfall is quarantined.

## Testing / validation

- Use small fixtures with known eligible denominators to verify exact injection counts.
- Test all five categories, mixed valid/invalid fields, and malformed envelopes.
- Verify seeded repeated runs produce the same injected cases and reason codes.

## Definition of Done

- DQ behavior and reason codes match SPEC and approved schema.
- Unit tests cover category boundaries and field-wise handling.
- Streaming watermark behavior remains in TICKET-013.
