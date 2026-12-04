# TICKET-005 — Verify lecturer rubric against SPEC

- **Status:** Proposed; requirements-validation work
- **Milestone:** M0 — Decisions
- **Primary Owner:** Akbar Bintang Kusuma
- **Related requirements:** SPEC §§2, 17–18; Open Decision 5
- **Blocked by:** Access to the official assignment specification/rubric

## Objective

Check the approved SPEC against the complete official lecturer assignment materials and identify any additional mandatory grading requirements.

## Scope and boundaries

- Obtain or confirm the official assignment statement and rubric.
- Create a requirement-to-SPEC compliance matrix and list missing/contradictory items.
- Propose SPEC amendments for team approval.
- Do not infer lecturer requirements or implement additions.

## Expected files

- `docs/assignment-compliance.md`
- `SPEC.md` only for team-approved changes

## Acceptance criteria

- Every official rubric line is mapped to a SPEC section or marked as a gap.
- Any discrepancy is explicitly presented to the team.
- Scope changes are approved before implementation tickets are treated as complete.

## Testing / validation

- Second team member reviews the compliance matrix against the original rubric.
- Verify no rubric row is omitted or represented by an untestable proxy.

## Definition of Done

- Official materials are available and reviewed, or the access blocker is explicitly recorded.
- Team approves any required SPEC delta.
- No code is written.
